"""Integração pública com a API Poly Haven para assets de jogos."""
import json
import re
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

BASE_URL = "https://api.polyhaven.com"
USER_AGENT = "MCPUniversalDeJogos/1.0 (https://github.com/pepino123df-ship-it/Meu-servidor; game asset search)"


def _get_json(path: str, params: dict | None = None):
    url = BASE_URL + path
    if params:
        url += "?" + urlencode(params)
    request = Request(url, headers={"User-Agent": USER_AGENT, "Accept": "application/json"})
    with urlopen(request, timeout=20) as response:
        raw = response.read(8_000_001)
    if len(raw) > 8_000_000:
        raise ValueError("Resposta da Poly Haven excedeu o limite de 8 MB.")
    return json.loads(raw.decode("utf-8"))


def pesquisar_assets_polyhaven(consulta: str, tipo: str = "all", limite: int = 10) -> dict:
    """Pesquisa modelos 3D, texturas e HDRIs públicos da Poly Haven."""
    consulta = (consulta or "").strip()
    tipo = (tipo or "all").strip().lower()
    if not consulta:
        return {"sucesso": False, "erro": "Informe o que deseja encontrar."}
    if len(consulta) > 100:
        return {"sucesso": False, "erro": "A pesquisa deve ter no máximo 100 caracteres."}
    if tipo not in ("all", "models", "textures", "hdris"):
        return {"sucesso": False, "erro": "tipo deve ser all, models, textures ou hdris."}
    try:
        payload = _get_json("/v2/search", {"q": consulta, "type": tipo, "limit": max(1, min(int(limite), 20))})
        data = payload.get("data", []) if isinstance(payload, dict) else payload
        if isinstance(data, dict):
            items = data.get("results", data.get("assets", []))
        else:
            items = data
        if not isinstance(items, list):
            return {"sucesso": False, "erro": "Formato de resposta inesperado da Poly Haven.", "resposta": payload}
        resultados = []
        for item in items[:20]:
            if not isinstance(item, dict):
                continue
            asset_id = item.get("id") or item.get("asset_id") or item.get("slug")
            if not asset_id:
                continue
            resultados.append({
                "id": asset_id,
                "nome": item.get("name") or item.get("title") or asset_id,
                "tipo": item.get("type"),
                "categoria": item.get("category"),
                "descricao": item.get("description"),
                "tags": item.get("tags", []),
                "miniatura": item.get("thumbnail_url") or item.get("thumbnail"),
                "pagina": "https://polyhaven.com/a/" + str(asset_id),
            })
        return {
            "sucesso": True,
            "provedor": "Poly Haven",
            "consulta": consulta,
            "tipo": tipo,
            "total_retornado": len(resultados),
            "resultados": resultados,
            "credito": "Powered by Poly Haven — https://polyhaven.com",
            "licenca_assets": "CC0",
        }
    except (HTTPError, URLError, TimeoutError, ValueError, json.JSONDecodeError) as exc:
        return {"sucesso": False, "provedor": "Poly Haven", "erro": f"Falha na pesquisa: {type(exc).__name__}: {exc}"}


def obter_arquivos_asset_polyhaven(asset_id: str) -> dict:
    """Obtém formatos, resoluções e links oficiais de download de um asset."""
    asset_id = (asset_id or "").strip()
    if not re.fullmatch(r"[A-Za-z0-9_-]{1,100}", asset_id):
        return {"sucesso": False, "erro": "ID de asset inválido."}
    try:
        payload = _get_json("/files/" + asset_id)
        return {
            "sucesso": True,
            "provedor": "Poly Haven",
            "asset_id": asset_id,
            "arquivos": payload,
            "pagina": "https://polyhaven.com/a/" + asset_id,
            "credito": "Powered by Poly Haven — https://polyhaven.com",
            "licenca_assets": "CC0",
        }
    except (HTTPError, URLError, TimeoutError, ValueError, json.JSONDecodeError) as exc:
        return {"sucesso": False, "provedor": "Poly Haven", "erro": f"Falha ao obter arquivos: {type(exc).__name__}: {exc}"}
