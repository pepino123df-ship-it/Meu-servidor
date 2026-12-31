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
        # Extrai apenas campos de diagnóstico; nunca retorna corpo ou cabeçalhos brutos.
        detalhe = ""
        try:
            body = json.loads(exc.read(8192).decode("utf-8"))
            error = body.get("error", {}) if isinstance(body, dict) else {}
            if isinstance(error, dict):
                mensagem = error.get("message", "")
                codigo = error.get("code")
                tipo = error.get("type")
                partes = [str(v) for v in (mensagem, codigo, tipo) if v]
                detalhe = "; ".join(partes)[:600]
            if api_key:
                detalhe = detalhe.replace(api_key, "[oculto]")
        except (ValueError, UnicodeDecodeError, AttributeError):
            detalhe = ""
        return {
            "sucesso": False,
            "provedor": "Groq",
            "modelo": modelo,
            "codigo_http": exc.code,
            "erro": detalhe or "A Groq recusou a solicitação e não forneceu um detalhe legível.",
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

def consultar_modelos_groq() -> dict:
    """Consulta GET /models para diagnosticar autenticação e acesso à API Groq."""
    api_key = os.getenv("GROQ_API_KEY", "").strip()
    base_url = os.getenv("GROQ_BASE_URL", "https://api.groq.com/openai/v1").strip().rstrip("/")

    if not api_key:
        return {"sucesso": False, "erro": "GROQ_API_KEY não está configurada."}
    if not base_url.startswith("https://"):
        return {"sucesso": False, "erro": "A URL da API deve usar HTTPS."}

    request = Request(
        base_url + "/models",
        headers={"Authorization": "Bearer " + api_key, "Accept": "application/json"},
        method="GET",
    )
    try:
        with urlopen(request, timeout=20) as response:
            payload = json.loads(response.read(200000).decode("utf-8"))
        items = payload.get("data", []) if isinstance(payload, dict) else []
        modelos = [
            item.get("id") for item in items
            if isinstance(item, dict) and isinstance(item.get("id"), str)
        ]
        return {
            "sucesso": True,
            "provedor": "Groq",
            "codigo_http": 200,
            "quantidade_modelos": len(modelos),
            "modelos": modelos[:100],
            "mensagem": "A chave conseguiu consultar o catálogo de modelos.",
        }
    except HTTPError as exc:
        detalhe = ""
        try:
            body = json.loads(exc.read(8192).decode("utf-8"))
            error = body.get("error", {}) if isinstance(body, dict) else {}
            if isinstance(error, dict):
                partes = [
                    str(value) for value in (
                        error.get("message"), error.get("code"), error.get("type")
                    ) if value
                ]
                detalhe = "; ".join(partes)[:600]
            if api_key:
                detalhe = detalhe.replace(api_key, "[oculto]")
        except (ValueError, UnicodeDecodeError, AttributeError):
            detalhe = ""
        return {
            "sucesso": False,
            "provedor": "Groq",
            "codigo_http": exc.code,
            "erro": detalhe or "A Groq recusou a consulta e não forneceu detalhe legível.",
        }
    except (TimeoutError, URLError):
        return {
            "sucesso": False,
            "provedor": "Groq",
            "erro": "Não foi possível conectar à Groq dentro do tempo limite.",
        }
    except (ValueError, TypeError):
        return {
            "sucesso": False,
            "provedor": "Groq",
            "erro": "A resposta da Groq veio em formato inesperado.",
        }

