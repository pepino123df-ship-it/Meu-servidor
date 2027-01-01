"""Pesquisa de imagens de referência gratuitas no Wikimedia Commons."""
import json
import re
import time
import threading
import copy
from collections import OrderedDict
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
import unicodedata
from urllib.parse import urlencode
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError

API = "https://commons.wikimedia.org/w/api.php"

# Serializa chamadas no processo e mantém até dez requisições por minuto.
# O bloqueio não coordena instâncias diferentes do serviço.
_LIMITE_LOCK = threading.Lock()
_ULTIMA_CHAMADA = 0.0
_PROXIMA_CHAMADA_PERMITIDA = 0.0
_INTERVALO_MINIMO = 6.0
_CACHE_LOCK = threading.Lock()
_CACHE_RESULTADOS = OrderedDict()
_CACHE_MAX_ITENS = 256
_CACHE_TTL_COM_RESULTADOS = 300
_CACHE_TTL_VAZIO = 60


def _cache_obter(chave):
    agora = time.monotonic()
    with _CACHE_LOCK:
        item = _CACHE_RESULTADOS.get(chave)
        if item is None:
            return None
        expira, resultado = item
        if expira <= agora:
            del _CACHE_RESULTADOS[chave]
            return None
        _CACHE_RESULTADOS.move_to_end(chave)
        return copy.deepcopy(resultado)


def _cache_guardar(chave, resultado):
    ttl = _CACHE_TTL_COM_RESULTADOS if resultado.get("total", 0) else _CACHE_TTL_VAZIO
    with _CACHE_LOCK:
        _CACHE_RESULTADOS[chave] = (time.monotonic() + ttl, copy.deepcopy(resultado))
        _CACHE_RESULTADOS.move_to_end(chave)
        while len(_CACHE_RESULTADOS) > _CACHE_MAX_ITENS:
            _CACHE_RESULTADOS.popitem(last=False)


def _registrar_bloqueio(retry_after):
    """Aplica uma pausa global no processo após resposta 429/503."""
    global _PROXIMA_CHAMADA_PERMITIDA
    # Sem Retry-After, aguarda pelo menos cinco segundos antes de repetir.
    segundos = 5.0
    if retry_after:
        try:
            segundos = max(segundos, float(retry_after))
        except (TypeError, ValueError):
            try:
                data = parsedate_to_datetime(retry_after)
                if data.tzinfo is None:
                    data = data.replace(tzinfo=timezone.utc)
                segundos = max(segundos, (data - datetime.now(timezone.utc)).total_seconds())
            except (TypeError, ValueError, OverflowError):
                pass
    with _LIMITE_LOCK:
        _PROXIMA_CHAMADA_PERMITIDA = max(
            _PROXIMA_CHAMADA_PERMITIDA,
            time.monotonic() + max(0.0, segundos),
        )


def _urlopen_com_limite(request, timeout=25):
    global _ULTIMA_CHAMADA
    with _LIMITE_LOCK:
        agora = time.monotonic()
        espera_intervalo = _INTERVALO_MINIMO - (agora - _ULTIMA_CHAMADA)
        espera_bloqueio = _PROXIMA_CHAMADA_PERMITIDA - agora
        espera = max(espera_intervalo, espera_bloqueio)
        if espera > 0:
            time.sleep(espera)
        _ULTIMA_CHAMADA = time.monotonic()
        return urlopen(request, timeout=timeout)

# Tradução determinística de termos frequentes de arte e desenvolvimento de jogos.
# Não usa IA nem serviços externos de tradução.
TRADUCOES = {
    "de": "",
    "da": "",
    "do": "",
    "das": "",
    "dos": "",
    "e": "",
    "castelo": "castle",
    "castelos": "castles",
    "medieval": "medieval",
    "arquitetura": "architecture",
    "arquitetonico": "architectural",
    "arquitetonica": "architectural",
    "cenario": "environment",
    "cenarios": "environments",
    "paisagem": "landscape",
    "paisagens": "landscapes",
    "floresta": "forest",
    "florestas": "forests",
    "montanha": "mountain",
    "montanhas": "mountains",
    "cidade": "city",
    "cidades": "cities",
    "aldeia": "village",
    "vila": "village",
    "vilas": "villages",
    "aldeias": "villages",
    "masmorra": "dungeon",
    "masmorras": "dungeons",
    "personagem": "character",
    "personagens": "characters",
    "criatura": "creature",
    "criaturas": "creatures",
    "arma": "weapon",
    "armas": "weapons",
    "espada": "sword",
    "espadas": "swords",
    "armadura": "armor",
    "armaduras": "armor",
    "textura": "texture",
    "texturas": "textures",
    "pedra": "stone",
    "madeira": "wood",
    "concept": "concept",
    "arte": "art",
    "referencia": "reference",
    "referencias": "references",
    "visual": "visual",
    "visuais": "visual",
    "interior": "interior",
    "interiores": "interiors",
    "exterior": "exterior",
    "exteriores": "exteriors",
    "fantasia": "fantasy",
    "futurista": "futuristic",
    "futuristas": "futuristic",
    "espaco": "space",
    "espacial": "space",
    "espaciais": "space",
}


def _chave_traducao(termo: str) -> str:
    normalizado = unicodedata.normalize("NFKD", termo)
    return "".join(c for c in normalizado if not unicodedata.combining(c)).lower()


def _consulta_alternativa(consulta: str) -> str:
    """Traduz palavras conhecidas e mantém intactos nomes e termos desconhecidos."""
    return re.sub(
        r"\w+",
        lambda match: TRADUCOES.get(_chave_traducao(match.group(0)), match.group(0)),
        consulta,
        flags=re.UNICODE,
    )


# Alternativas determinísticas para expressões comuns que falham na tradução literal.
ALTERNATIVAS_CONSULTA = {
    # Consultas específicas primeiro: evitar termos genéricos como "forest" ou
    # "woodland", que retornam arquivos visualmente distantes do tema.
    "personagens de fantasia": [
        "fantasy character concept art",
        "fantasy character design",
        "fantasy characters",
    ],
    "personagem de fantasia": [
        "fantasy character concept art",
        "fantasy character design",
        "fantasy character",
    ],
    "floresta medieval": [
        "medieval forest environment",
        "medieval woodland landscape",
        "fantasy forest environment",
    ],
    "cenário de vila medieval": [
        "medieval village environment",
        "medieval village concept art",
        "medieval settlement landscape",
    ],
    "cenario de vila medieval": [
        "medieval village environment",
        "medieval village concept art",
        "medieval settlement landscape",
    ],
    "vila medieval": [
        "medieval village environment",
        "medieval settlement",
        "medieval town landscape",
    ],
}


def pesquisar_imagens_referencia(consulta: str, categoria: str = "all", limite: int = 12) -> dict:
    """Pesquisa arquivos no Wikimedia Commons, tentando termos em inglês se necessário."""
    if not isinstance(consulta, str):
        return {"sucesso": False, "erro": "Informe uma busca textual válida."}
    consulta = consulta.strip()
    if not consulta or len(consulta) > 240:
        return {"sucesso": False, "erro": "Informe uma busca de 1 a 240 caracteres."}
    if categoria not in {"all", "personagem", "cenario", "objeto", "concept_art", "textura"}:
        return {"sucesso": False, "erro": "Categoria invalida."}
    try:
        if isinstance(limite, bool):
            raise ValueError
        limite = max(1, min(int(limite), 30))
    except (TypeError, ValueError):
        limite = 12

    chave_cache = (consulta.casefold(), categoria, limite)
    resultado_cache = _cache_obter(chave_cache)
    if resultado_cache is not None:
        return resultado_cache

    termos = {
        "personagem": "character design",
        "cenario": "environment landscape",
        "objeto": "game prop object",
        "concept_art": "concept art",
        "textura": "texture material",
    }
    termo_original = consulta if categoria == "all" else f"{consulta} {termos[categoria]}"
    termo_traduzido = " ".join(_consulta_alternativa(consulta).split())
    if categoria != "all":
        termo_traduzido = f"{termo_traduzido} {termos[categoria]}".strip()
    # Prioriza expressões em inglês mais específicas; a busca literal em português
    # fica como último recurso para não aceitar cedo resultados pouco relacionados.
    consultas = []
    alternativas = ALTERNATIVAS_CONSULTA.get(_chave_traducao(consulta), [])
    for alternativa in [*alternativas, termo_traduzido, termo_original]:
        alternativa = " ".join(alternativa.split())
        if alternativa and alternativa.casefold() not in {item.casefold() for item in consultas}:
            consultas.append(alternativa)
    # Para consultas visuais específicas, tenta primeiro títulos exatos.
    # Se não houver imagens, faz uma segunda busca textual mais ampla.
    # Isso evita que títulos sem a frase completa produzam zero resultados.
    if len(consultas) > 1:
        if alternativas:
            expressao_titulo = " OR ".join(
                'intitle:"' + item.replace('"', '') + '"' for item in consultas
            )
            expressao_ampla = " OR ".join(
                '"' + item.replace('"', '') + '"' for item in consultas
            )
            consultas = [expressao_titulo, expressao_ampla]
        else:
            expressao = " OR ".join('"' + item.replace('"', '') + '"' for item in consultas)
            consultas = [expressao]

    payload = {}
    termo_usado = termo_original
    try:
        for termo in consultas:
            params = {
                "action": "query",
                "format": "json",
                "formatversion": 2,
                "generator": "search",
                "gsrsearch": termo,
                "gsrnamespace": 6,
                "gsrlimit": limite,
                "maxlag": 5,
                "prop": "imageinfo",
                "iiprop": "url|mime|extmetadata",
                "iiurlwidth": 640,
            }
            request = Request(
                API + "?" + urlencode(params),
                headers={
                    "User-Agent": "MCPUniversalJogos/1.2 (https://github.com/pepino123df-ship-it/Meu-servidor)",
                    "Accept": "application/json",
                },
            )
            # Wikimedia recomenda backoff exponencial para erros temporários
            # do CirrusSearch. Limita a duas repetições para evitar pressionar a API.
            for tentativa in range(3):
                try:
                    with _urlopen_com_limite(request, timeout=25) as response:
                        payload = json.loads(response.read(3_000_000).decode("utf-8"))
                except HTTPError as exc:
                    if exc.code not in {429, 503}:
                        raise
                    retry_after = exc.headers.get("Retry-After") if exc.headers else None
                    _registrar_bloqueio(retry_after)
                    if tentativa == 2:
                        raise
                    try:
                        espera = float(retry_after) if retry_after else 1.0
                    except (TypeError, ValueError):
                        try:
                            data = parsedate_to_datetime(retry_after)
                            if data.tzinfo is None:
                                data = data.replace(tzinfo=timezone.utc)
                            espera = max(0.0, (data - datetime.now(timezone.utc)).total_seconds())
                        except (TypeError, ValueError, OverflowError):
                            espera = 1.0
                    # Não repete automaticamente quando o servidor pede uma pausa longa.
                    if espera < 0 or espera > 10:
                        raise
                    continue

                api_error = payload.get("error")
                if not api_error:
                    break
                codigo = api_error.get("code", "desconhecido")
                info = api_error.get("info", "erro sem detalhes")
                if codigo == "cirrussearch-too-busy-error" and tentativa < 2:
                    # Backoff de 5s e 10s; o limitador global também aplica
                    # o intervalo mínimo antes de cada nova chamada.
                    _registrar_bloqueio(str(5 * (2 ** tentativa)))
                    continue
                return {
                    "sucesso": False,
                    "erro": f"Wikimedia Commons API {codigo}: {info}",
                }
            pages = (payload.get("query") or {}).get("pages") or []
            if isinstance(pages, dict):
                pages = list(pages.values())
            # Só encerra a busca quando houver arquivos identificados como imagem.
            # Resultados sem MIME confirmado não são tratados como imagens.
            if any(
                str((item.get("imageinfo") or [{}])[0].get("mime", "")).startswith("image/")
                for item in pages if item.get("imageinfo")
            ):
                termo_usado = termo
                break
    except HTTPError as exc:
        return {"sucesso": False, "erro": f"Wikimedia Commons HTTP {exc.code}."}
    except (URLError, TimeoutError, ValueError):
        return {"sucesso": False, "erro": "Falha ao consultar o Wikimedia Commons."}

    pages = (payload.get("query") or {}).get("pages") or []
    if isinstance(pages, dict):
        pages = list(pages.values())
    resultados = []
    for page in pages:
        info_list = page.get("imageinfo") or []
        if not info_list:
            continue
        info = info_list[0]
        mime = str(info.get("mime", "")).lower()
        if not mime.startswith("image/"):
            continue
        meta = info.get("extmetadata") or {}

        def plain(key):
            value = meta.get(key) or {}
            raw = value.get("value", "") if isinstance(value, dict) else ""
            return re.sub(r"<[^>]+>", "", str(raw)).strip()

        thumb = info.get("thumburl") or info.get("url")
        origem = info.get("descriptionurl")
        if not thumb or not origem:
            continue
        titulo = str(page.get("title", "")).removeprefix("File:")
        if any(item["titulo"].casefold() == titulo.casefold() for item in resultados):
            continue
        resultados.append({
            "titulo": titulo,
            "miniatura_url": thumb,
            "imagem_url": info.get("url"),
            "pagina_origem": origem,
            "licenca": plain("LicenseShortName") or "Verificar na pagina de origem",
            "url_licenca": plain("LicenseUrl"),
            "autor": plain("Artist") or "Autor nao informado nos metadados",
            "atribuicao": plain("Attribution"),
            "uso": "Confira a licenca e os requisitos de atribuicao na pagina de origem antes de usar no jogo.",
        })
    resultado = {
        "sucesso": True,
        "provedor": "Wikimedia Commons",
        "consulta": termo_usado,
        "consulta_original": termo_original,
        "total": len(resultados),
        "resultados": resultados,
        "observacao": (
            "Cada arquivo tem licença própria. Verifique a página de origem "
            "e os requisitos de atribuição antes de redistribuir ou usar comercialmente."
        ),
    }
    _cache_guardar(chave_cache, resultado)
    return resultado
