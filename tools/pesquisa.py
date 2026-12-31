"""Pesquisa pública na web usando DuckDuckGo, sem chave de API."""
from urllib.parse import urlparse

from ddgs import DDGS


def pesquisar_web(consulta: str, max_resultados: int = 5) -> dict:
    if not isinstance(consulta, str) or not consulta.strip():
        return {"erro": "Informe uma consulta de pesquisa."}
    consulta = consulta.strip()
    if len(consulta) > 400:
        return {"erro": "A consulta deve ter no máximo 400 caracteres."}
    if isinstance(max_resultados, bool) or not isinstance(max_resultados, int) or not 1 <= max_resultados <= 10:
        return {"erro": "max_resultados deve estar entre 1 e 10."}

    try:
        # Brave costuma produzir resultados mais estáveis para consultas técnicas
        # do que a seleção automática de backend; continua sendo pesquisa pública.
        itens = DDGS().text(
            consulta,
            region="br-pt",
            safesearch="moderate",
            max_results=max_resultados,
            backend="brave",
        )
        resultados = []
        vistos = set()
        for item in itens or []:
            titulo = str(item.get("title") or "").strip()
            url = str(item.get("href") or "").strip()
            resumo = str(item.get("body") or "").strip()
            parsed = urlparse(url)
            if not titulo or parsed.scheme not in {"http", "https"} or not parsed.netloc:
                continue
            if url in vistos:
                continue
            vistos.add(url)
            resultados.append({"titulo": titulo, "url": url, "resumo": resumo})
            if len(resultados) >= max_resultados:
                break

        return {
            "consulta": consulta,
            "total": len(resultados),
            "resultados": resultados,
            "aviso": (
                "Resultados de pesquisa podem ser imprecisos. Confira a página, "
                "a autoria e a data antes de usar as informações."
            ),
        }
    except Exception:
        # Não expõe detalhes internos, URLs de requisição ou dados do provedor.
        return {"erro": "A pesquisa externa falhou. Tente novamente mais tarde."}
