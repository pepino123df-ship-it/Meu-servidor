"""Testador de catálogo dos provedores, sem executar inferência.

Usa apenas GET em catálogos/documentação públicos ou endpoints de listagem.
Não chama chat/completions, não gera conteúdo e não escolhe modelos.
"""
import ipaddress
import json
import os
import socket
from urllib.error import HTTPError, URLError
from urllib.parse import urlparse
from urllib.request import Request, urlopen


PROVEDORES = {
    "openrouter": {
        "key": "OPENROUTER_API_KEY", "base": "OPENROUTER_BASE_URL",
        "default": "https://openrouter.ai/api/v1", "path": "/models", "auth": "bearer",
    },
    "cloudflare": {"kind": "cloudflare"},
    "nvidia": {
        "key": "NVIDIA_API_KEY", "base": "NVIDIA_BASE_URL",
        "default": "https://integrate.api.nvidia.com/v1", "path": "/models", "auth": "bearer",
    },
    "cohere": {
        "key": "COHERE_API_KEY", "base": "COHERE_BASE_URL",
        "default": "https://api.cohere.com/v2", "path": "/v1/models", "auth": "bearer",
        "origin_path": True,
    },
    "zai": {
        "key": "ZAI_API_KEY", "base": "ZAI_BASE_URL",
        "default": "https://api.z.ai/api/paas/v4", "path": "/models", "auth": "bearer",
    },
    "sambanova": {
        "key": "SAMBANOVA_API_KEY", "base": "SAMBANOVA_BASE_URL",
        "default": "https://api.sambanova.ai/v1", "path": "/models", "auth": "bearer",
    },
    "kilo": {
        "kind": "public", "url": "https://ai-gateway.kilo.ai/api/v1/openapi.json",
        "description": "Especificacao OpenAPI publica; nao valida a chave da conta.",
    },
    "ovhcloud": {
        "kind": "public", "url": "https://catalog.endpoints.ai.ovh.net/rest/v1/models_v2",
        "description": "Catalogo publico de modelos; nao valida a chave nem o endpoint regional da conta.",
    },
    "vaaya": {"kind": "no_catalog"},
}


def _url_publica_segura(url):
    parsed = urlparse(url)
    if parsed.scheme != "https" or not parsed.hostname or parsed.username or parsed.password:
        return False
    try:
        addresses = socket.getaddrinfo(parsed.hostname, parsed.port or 443, type=socket.SOCK_STREAM)
        return bool(addresses) and all(
            not ipaddress.ip_address(item[4][0]).is_private
            and not ipaddress.ip_address(item[4][0]).is_loopback
            and not ipaddress.ip_address(item[4][0]).is_link_local
            and not ipaddress.ip_address(item[4][0]).is_reserved
            for item in addresses
        )
    except (OSError, ValueError):
        return False


def _get_catalogo(url, chave=""):
    if not _url_publica_segura(url):
        return {"status": "url_invalida", "mensagem": "URL HTTPS publica invalida ou nao verificavel; pedido bloqueado."}
    headers = {"Accept": "application/json", "User-Agent": "Meu-servidor-provider-check/1.1"}
    if chave:
        headers["Authorization"] = "Bearer " + chave
    request = Request(url, headers=headers, method="GET")
    try:
        with urlopen(request, timeout=10) as response:
            body = response.read(1024 * 1024)
            if response.status != 200:
                return {"status": "resposta_inesperada", "http_status": response.status}
            try:
                payload = json.loads(body.decode("utf-8"))
            except (UnicodeDecodeError, json.JSONDecodeError):
                payload = None
            return {"status": "http_200", "http_status": response.status, "payload": payload}
    except HTTPError as exc:
        return {"status": "falha_http", "http_status": exc.code}
    except (URLError, TimeoutError, OSError):
        return {"status": "falha_conexao"}


def testar_provedores_ia() -> dict:
    resultados = []
    for nome, cfg in PROVEDORES.items():
        kind = cfg.get("kind", "authenticated")
        if kind == "no_catalog":
            resultados.append({
                "provedor": nome, "status": "nao_testado",
                "mensagem": "A documentacao consultada nao confirma um GET de catalogo de modelos; nenhuma chamada paga foi feita.",
            })
            continue

        if kind == "public":
            result = _get_catalogo(cfg["url"])
            if result["status"] == "http_200":
                status = "catalogo_publico_acessivel"
                mensagem = cfg["description"]
            else:
                status = result["status"]
                mensagem = "Nao foi possivel consultar o catalogo publico."
            resultados.append({
                "provedor": nome, "status": status,
                "http_status": result.get("http_status"),
                "teste": "GET publico de catalogo/documentacao",
                "gerou_conteudo": False, "mensagem": mensagem,
            })
            continue

        chave = os.getenv(cfg["key"], "").strip()
        if not chave:
            resultados.append({
                "provedor": nome, "status": "nao_configurado",
                "mensagem": "Chave API ausente; nenhum pedido foi enviado.",
            })
            continue

        if nome == "cloudflare":
            account_id = os.getenv("CLOUDFLARE_ACCOUNT_ID", "").strip()
            if not account_id:
                resultados.append({
                    "provedor": nome, "status": "nao_configurado",
                    "mensagem": "Account ID ausente; nenhum pedido foi enviado.",
                })
                continue
            base = os.getenv("CLOUDFLARE_BASE_URL", "").strip().rstrip("/")
            base = base or "https://api.cloudflare.com/client/v4"
            url = base + "/accounts/" + account_id + "/ai/models"
        else:
            base = os.getenv(cfg["base"], "").strip() or cfg["default"]
            parsed = urlparse(base)
            if cfg.get("origin_path"):
                base = parsed.scheme + "://" + parsed.netloc
            url = base.rstrip("/") + cfg["path"]

        result = _get_catalogo(url, chave)
        if result["status"] == "http_200":
            payload = result.get("payload")
            if nome == "cloudflare" and isinstance(payload, dict) and payload.get("success") is False:
                status = "falha_autenticacao_ou_permissao"
                mensagem = "Cloudflare respondeu, mas a API reportou falha; confira permissao Workers AI Read."
            else:
                status = "conectado"
                mensagem = "Endpoint de listagem respondeu; nenhuma inferencia foi executada."
        else:
            status = result["status"]
            mensagem = "Falha ao consultar listagem; confira chave, permissao e endpoint."
        resultados.append({
            "provedor": nome, "status": status,
            "http_status": result.get("http_status"),
            "teste": "GET catálogo",
            "gerou_conteudo": False, "mensagem": mensagem,
        })

    return {
        "resultados": resultados,
        "total": len(resultados),
        "observacao": (
            "Somente GET de catalogo/documentacao. Nao testa saldo ou cota. "
            "Os testes publicos de Kilo e OVHcloud nao validam credenciais da conta. "
            "Vaaya nao foi chamado porque nao foi confirmado um catalogo GET; "
            "chamadas de modelos Vaaya sao cobradas por token."
        ),
    }
