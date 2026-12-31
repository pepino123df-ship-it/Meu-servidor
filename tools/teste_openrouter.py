"""Teste de conectividade do OpenRouter sem gerar conteúdo ou consumir tokens."""
import json
import os
from urllib.error import HTTPError, URLError
from urllib.parse import urlparse
from urllib.request import Request, urlopen


def testar_openrouter() -> dict:
    """Consulta GET /models; não chama chat/completions nem gera cobrança por inferência."""
    api_key = os.getenv("OPENROUTER_API_KEY", "").strip()
    base_url = (os.getenv("OPENROUTER_BASE_URL", "").strip() or "https://openrouter.ai/api/v1").rstrip("/")

    if not api_key:
        return {"sucesso": False, "status": "nao_configurado", "mensagem": "OPENROUTER_API_KEY não está configurada."}

    parsed = urlparse(base_url)
    if parsed.scheme != "https" or parsed.hostname != "openrouter.ai":
        return {"sucesso": False, "status": "url_invalida", "mensagem": "A URL deve usar HTTPS no domínio oficial openrouter.ai."}

    endpoint = base_url if base_url.endswith("/models") else base_url + "/models"
    request = Request(
        endpoint,
        headers={
            "Authorization": f"Bearer {api_key}",
            "Accept": "application/json",
            "User-Agent": "Meu-servidor-openrouter-check/1.0",
        },
        method="GET",
    )

    try:
        with urlopen(request, timeout=12) as response:
            payload = json.loads(response.read(2_000_000).decode("utf-8"))
            modelos = payload.get("data", []) if isinstance(payload, dict) else []
            return {
                "sucesso": response.status == 200,
                "status": "conectado" if response.status == 200 else "resposta_inesperada",
                "http_status": response.status,
                "modelos_disponiveis": len(modelos) if isinstance(modelos, list) else None,
                "teste": "GET /models",
                "gerou_conteudo": False,
                "mensagem": "Conexão e autenticação aceitas. Nenhuma inferência foi executada.",
            }
    except HTTPError as exc:
        mensagens = {
            401: "A API recusou a autenticação. Confira a chave no painel do provedor.",
            403: "A API recusou o acesso para esta chave.",
            429: "Limite de requisições atingido. Tente novamente mais tarde.",
        }
        return {
            "sucesso": False,
            "status": "falha_http",
            "http_status": exc.code,
            "mensagem": mensagens.get(exc.code, f"O provedor respondeu HTTP {exc.code}."),
            "gerou_conteudo": False,
        }
    except (URLError, TimeoutError):
        return {"sucesso": False, "status": "falha_conexao", "mensagem": "Não foi possível alcançar o OpenRouter dentro do tempo limite.", "gerou_conteudo": False}
    except (ValueError, json.JSONDecodeError):
        return {"sucesso": False, "status": "resposta_invalida", "mensagem": "O provedor retornou uma resposta que não pôde ser interpretada.", "gerou_conteudo": False}
