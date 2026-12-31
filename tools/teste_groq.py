"""Teste mínimo de conectividade com a API Groq."""
import json
import os
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


def testar_groq() -> dict:
    """Faz uma chamada curta à Groq sem expor a chave de API."""
    api_key = os.getenv("GROQ_API_KEY", "").strip()
    modelo = os.getenv("GROQ_MODEL", "").strip()
    base_url = os.getenv("GROQ_BASE_URL", "https://api.groq.com/openai/v1").strip().rstrip("/")

    if not api_key:
        return {"sucesso": False, "erro": "GROQ_API_KEY não está configurada."}
    if not modelo:
        return {"sucesso": False, "erro": "GROQ_MODEL não está configurado."}
    if not base_url.startswith("https://"):
        return {"sucesso": False, "erro": "A URL da API deve usar HTTPS."}

    payload = {
        "model": modelo,
        "messages": [{"role": "user", "content": "Responda somente: Groq OK"}],
        "max_tokens": 24,
        "temperature": 0,
    }
    request = Request(
        base_url + "/chat/completions",
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Authorization": "Bearer " + api_key,
            "Content-Type": "application/json",
        },
        method="POST",
    )
    try:
        with urlopen(request, timeout=20) as response:
            result = json.loads(response.read(100000).decode("utf-8"))
        choices = result.get("choices") or []
        message = choices[0].get("message", {}) if choices else {}
        answer = message.get("content", "")
        if isinstance(answer, list):
            answer = " ".join(
                item.get("text", "") for item in answer if isinstance(item, dict)
            )
        return {
            "sucesso": bool(answer),
            "provedor": "Groq",
            "modelo": modelo,
            "resposta": str(answer)[:500],
            "mensagem": "A API Groq respondeu." if answer else "A API respondeu sem conteúdo de texto.",
        }
    except HTTPError as exc:
        # Não retorna corpo bruto, cabeçalhos ou qualquer dado de autenticação.
        return {
            "sucesso": False,
            "provedor": "Groq",
            "codigo_http": exc.code,
            "erro": "A Groq recusou a solicitação. Verifique modelo, chave e limites da conta.",
        }
    except (TimeoutError, URLError):
        return {
            "sucesso": False,
            "provedor": "Groq",
            "erro": "Não foi possível conectar à Groq dentro do tempo limite.",
        }
    except (ValueError, KeyError, TypeError):
        return {
            "sucesso": False,
            "provedor": "Groq",
            "erro": "A resposta da Groq veio em formato inesperado.",
        }
