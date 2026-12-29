"""Pesquisa de imagens de referencia gratuitas no Wikimedia Commons."""
import json
import re
from urllib.parse import urlencode
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError

API = "https://commons.wikimedia.org/w/api.php"


def pesquisar_imagens_referencia(consulta: str, categoria: str = "all", limite: int = 12) -> dict:
    """Pesquisa imagens no Wikimedia Commons e retorna miniaturas, origem e licenca."""
    consulta = (consulta or "").strip()
    if not consulta or len(consulta) > 240:
        return {"sucesso": False, "erro": "Informe uma busca de 1 a 240 caracteres."}
    if categoria not in {"all", "personagem", "cenario", "objeto", "concept_art", "textura"}:
        return {"sucesso": False, "erro": "Categoria invalida."}
    try:
        limite = max(1, min(int(limite), 30))
    except (TypeError, ValueError):
        limite = 12

    termos = {
        "personagem": "character design",
        "cenario": "environment landscape",
        "objeto": "game prop object",
        "concept_art": "concept art",
        "textura": "texture material",
    }
    termo = consulta if categoria == "all" else f"{consulta} {termos[categoria]}"
    params = {
        "action": "query",
        "format": "json",
        "generator": "search",
        "gsrsearch": f'filetype:bitmap {termo}',
        "gsrnamespace": 6,
        "gsrlimit": limite,
        "prop": "imageinfo",
        "iiprop": "url|extmetadata",
        "iiurlwidth": 640,
    }
    request = Request(
        API + "?" + urlencode(params),
        headers={"User-Agent": "MCPUniversalJogos/1.0 (visual-reference search; contact via repository)"}
    )
    try:
        with urlopen(request, timeout=25) as response:
            payload = json.loads(response.read(3_000_000).decode("utf-8"))
    except HTTPError as exc:
        return {"sucesso": False, "erro": f"Wikimedia Commons HTTP {exc.code}."}
    except (URLError, TimeoutError, ValueError) as exc:
        return {"sucesso": False, "erro": f"Falha na pesquisa: {type(exc).__name__}."}

    pages = (payload.get("query") or {}).get("pages") or {}
    resultados = []
    for page in pages.values():
        info_list = page.get("imageinfo") or []
        if not info_list:
            continue
        info = info_list[0]
        meta = info.get("extmetadata") or {}

        def plain(key):
            value = meta.get(key) or {}
            raw = value.get("value", "") if isinstance(value, dict) else ""
            return re.sub(r"<[^>]+>", "", str(raw)).strip()

        thumb = info.get("thumburl") or info.get("url")
        if not thumb:
            continue
        resultados.append({
            "titulo": page.get("title", "").removeprefix("File:"),
            "miniatura_url": thumb,
            "imagem_url": info.get("url"),
            "pagina_origem": info.get("descriptionurl"),
            "licenca": plain("LicenseShortName") or "Verificar na pagina de origem",
            "url_licenca": plain("LicenseUrl"),
            "autor": plain("Artist") or "Autor nao informado nos metadados",
            "atribuicao": plain("Attribution"),
            "uso": "Confira a licenca e os requisitos de atribuicao na pagina de origem antes de usar no jogo."
        })
    return {
        "sucesso": True,
        "provedor": "Wikimedia Commons",
        "consulta": termo,
        "total": len(resultados),
        "resultados": resultados,
        "observacao": "Imagens de referencia; cada arquivo tem licenca propria. Verifique a pagina de origem antes de redistribuir ou usar comercialmente."
    }
