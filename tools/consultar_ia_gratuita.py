"""Consultas explicitas a modelos com rota gratuita e sem fallback pago.

Este modulo nao e usado automaticamente pelos agentes. Cada consulta precisa
ser solicitada pela ferramenta MCP. Os IDs e endpoints ficam fixos para impedir
que uma variavel de ambiente selecione acidentalmente um modelo pago.
"""
import json
import os
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


PROVEDORES_GRATUITOS = {
    "openrouter": {
        "nome": "OpenRouter",
        "chave": "OPENROUTER_API_KEY",
        "modelo": "openrouter/free",
        "url": "https://openrouter.ai/api/v1/chat/completions",
    },
    "zai": {
        "nome": "Z.AI",
        "chave": "ZAI_API_KEY",
        "modelo": "GLM-4.7-Flash",
        "url": "https://api.z.ai/api/paas/v4/chat/completions",
    },
    "kilo": {
        "nome": "Kilo Gateway",
        "chave": "KILO_API_KEY",
        "modelo": "kilo-auto/free",
        "url": "https://ai-gateway.kilo.ai/api/v1/chat/completions",
    },
    "vaaya": {
        "nome": "Vaaya",
        "chave": "VAAYA_API_KEY",
        "modelo": "vaaya/free",
        "url": "https://vaaya.ai/api/llm/v1/chat/completions",
    },
}


def consultar_ia_gratuita(provedor: str, prompt: str, contexto: str = "") -> dict:
    """Faz uma consulta pontual a uma rota explicitamente gratuita.

    Nao tenta outro modelo/provedor se houver erro ou limite atingido.
    Nao inclui Cohere: o modelo Trial anteriormente considerado tem preco
    publicado por token e nao e uma rota permanentemente gratuita.
    """
    if not isinstance(provedor, str) or provedor not in PROVEDORES_GRATUITOS:
        return {
            "sucesso": False,
            "erro": "Provedor indisponivel. Escolha openrouter, zai, kilo ou vaaya.",
        }
    if not isinstance(prompt, str) or not prompt.strip():
        return {"sucesso": False, "erro": "Informe um prompt valido."}
    if not isinstance(contexto, str):
        return {"sucesso": False, "erro": "O contexto deve ser um texto."}
    if len(prompt) > 8000 or len(contexto) > 8000:
        return {"sucesso": False, "erro": "Prompt e contexto devem ter no maximo 8.000 caracteres cada."}

    cfg = PROVEDORES_GRATUITOS[provedor]
    chave = os.getenv(cfg["chave"], "").strip()
    if not chave:
        return {
            "sucesso": False,
            "provedor": cfg["nome"],
            "erro": "Chave API ausente. Nenhuma solicitacao foi enviada.",
        }

    mensagens = []
    if contexto and contexto.strip():
        mensagens.append({"role": "system", "content": contexto.strip()})
    mensagens.append({"role": "user", "content": prompt.strip()})
    payload = {
        "model": cfg["modelo"],
        "messages": mensagens,
        "max_tokens": 1024,
        "stream": False,
    }
    request = Request(
        cfg["url"],
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Authorization": "Bearer " + chave,
            "Content-Type": "application/json",
            "Accept": "application/json",
        },
        method="POST",
    )

    try:
        with urlopen(request, timeout=30) as response:
            body = response.read(2 * 1024 * 1024)
            result = json.loads(body.decode("utf-8"))
    except HTTPError as exc:
        # Nunca tenta outro modelo: um limite gratuito atingido nao vira cobranca.
        return {
            "sucesso": False,
            "provedor": cfg["nome"],
            "http_status": exc.code,
            "erro": (
                "Limite gratuito ou acesso recusado. Nenhum fallback foi tentado."
                if exc.code in (402, 403, 429)
                else "O provedor recusou a solicitacao. Nenhum fallback foi tentado."
            ),
        }
    except (URLError, TimeoutError, OSError):
        return {
            "sucesso": False,
            "provedor": cfg["nome"],
            "erro": "Falha de conexao. Nenhum fallback foi tentado.",
        }
    except (UnicodeDecodeError, json.JSONDecodeError):
        return {
            "sucesso": False,
            "provedor": cfg["nome"],
            "erro": "Resposta invalida do provedor. Nenhum fallback foi tentado.",
        }

    try:
        texto = result["choices"][0]["message"]["content"]
    except (KeyError, IndexError, TypeError):
        return {
            "sucesso": False,
            "provedor": cfg["nome"],
            "erro": "Formato de resposta inesperado. Nenhum fallback foi tentado.",
        }

    if not isinstance(texto, str):
        return {
            "sucesso": False,
            "provedor": cfg["nome"],
            "erro": "O provedor retornou conteudo em formato nao textual.",
        }
    return {
        "sucesso": True,
        "provedor": cfg["nome"],
        "modelo": cfg["modelo"],
        "resposta": texto,
        "observacao": "Consulta explicita; sem fallback para modelos pagos.",
    }
