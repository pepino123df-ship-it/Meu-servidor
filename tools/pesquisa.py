"""Pesquisa pública na web usando DuckDuckGo, sem chave de API."""
from ddgs import DDGS


def pesquisar_web(consulta: str, max_resultados: int = 5) -> dict:
    if not isinstance(consulta, str) or not consulta.strip():
        return {"erro": "Informe uma consulta de pesquisa."}
    if not isinstance(max_resultados, int) or not 1 <= max_resultados <= 10:
        return {"erro": "max_resultados deve estar entre 1 e 10."}
    try:
        resultados = list(DDGS().text(consulta.strip(), max_results=max_resultados))
        return {
            "consulta": consulta.strip(),
            "total": len(resultados),
            "resultados": [
                {"titulo": item.get("title", ""), "url": item.get("href", ""), "resumo": item.get("body", "")}
                for item in resultados
            ],
            "aviso": "Verifique as fontes e datas antes de usar as informações no jogo."
        }
    except Exception as exc:
        return {"erro": "A pesquisa externa falhou.", "detalhe": str(exc)}
