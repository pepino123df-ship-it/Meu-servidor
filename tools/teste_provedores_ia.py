"""Testador universal de conectividade para provedores configurados.

Usa somente requisições GET de catálogo; não chama endpoints de geração
(chat/completions), não consome tokens de inferência e nunca retorna chaves.
Provedores sem endpoint de catálogo conhecido são marcados como não testáveis.
"""
import ipaddress
import os
import socket
from urllib.error import HTTPError, URLError
from urllib.parse import urlparse
from urllib.request import Request, urlopen

PROVEDORES = {
    "openrouter": ("OPENROUTER_API_KEY", "OPENROUTER_BASE_URL", "https://openrouter.ai/api/v1", "/models", "bearer"),
    "cloudflare": ("CLOUDFLARE_API_TOKEN", "CLOUDFLARE_BASE_URL", "", None, "cloudflare"),
    "nvidia": ("NVIDIA_API_KEY", "NVIDIA_BASE_URL", "https://integrate.api.nvidia.com/v1", "/models", "bearer"),
    "cohere": ("COHERE_API_KEY", "COHERE_BASE_URL", "https://api.cohere.com/v2", "/models", "bearer"),
    "zai": ("ZAI_API_KEY", "ZAI_BASE_URL", "https://api.z.ai/api/paas/v4", "/models", "bearer"),
    "sambanova": ("SAMBANOVA_API_KEY", "SAMBANOVA_BASE_URL", "https://api.sambanova.ai/v1", "/models", "bearer"),
    "kilo": ("KILO_API_KEY", "KILO_BASE_URL", "", "/models", "bearer"),
    "ovhcloud": ("OVHCLOUD_API_KEY", "OVHCLOUD_BASE_URL", "", "/models", "bearer"),
    "vaaya": ("VAAYA_API_KEY", "VAAYA_BASE_URL", "", None, "unknown"),
}


def _url_publica_segura(url):
    parsed = urlparse(url)
    if parsed.scheme != "https" or not parsed.hostname or parsed.username or parsed.password:
        return False
    try:
        addresses = socket.getaddrinfo(parsed.hostname, parsed.port or 443, type=socket.SOCK_STREAM)
        return bool(addresses) and all(not ipaddress.ip_address(item[4][0]).is_private
                                       and not ipaddress.ip_address(item[4][0]).is_loopback
                                       and not ipaddress.ip_address(item[4][0]).is_link_local
                                       and not ipaddress.ip_address(item[4][0]).is_reserved
                                       for item in addresses)
    except (OSError, ValueError):
        return False


def testar_provedores_ia() -> dict:
    resultados = []
    for nome, (key_env, url_env, padrao, rota, auth_tipo) in PROVEDORES.items():
        chave = os.getenv(key_env, "").strip()
        base = (os.getenv(url_env, "").strip() or padrao).rstrip("/")
        if nome == "cloudflare":
            conta = os.getenv("CLOUDFLARE_ACCOUNT_ID", "").strip()
            if not chave or not conta:
                resultados.append({"provedor": nome, "status": "nao_configurado",
                    "mensagem": "Token ou Account ID ausente; nenhum pedido foi enviado."})
            else:
                resultados.append({"provedor": nome, "status": "nao_testado",
                    "mensagem": "O catálogo Cloudflare exige fluxo específico; teste automático desativado para evitar chamada incorreta."})
            continue
        if not chave:
            resultados.append({"provedor": nome, "status": "nao_configurado",
                "mensagem": "Chave API ausente; nenhum pedido foi enviado."})
            continue
        if not base or not rota or auth_tipo == "unknown":
            resultados.append({"provedor": nome, "status": "endpoint_pendente",
                "mensagem": "Endpoint de catálogo ainda não confirmado; nenhum pedido foi enviado."})
            continue
        endpoint = base if base.endswith(rota) else base + rota
        if not _url_publica_segura(endpoint):
            resultados.append({"provedor": nome, "status": "url_invalida",
                "mensagem": "URL HTTPS pública inválida ou não verificável; pedido bloqueado."})
            continue
        headers = {"Accept": "application/json", "User-Agent": "Meu-servidor-provider-check/1.0"}
        if auth_tipo == "bearer":
            headers["Authorization"] = "Bearer " + chave
        request = Request(endpoint, headers=headers, method="GET")
        try:
            with urlopen(request, timeout=10) as response:
                resultados.append({"provedor": nome,
                    "status": "conectado" if response.status == 200 else "resposta_inesperada",
                    "http_status": response.status, "teste": "GET catálogo",
                    "gerou_conteudo": False,
                    "mensagem": "Catálogo acessível; nenhuma inferência foi executada."})
        except HTTPError as exc:
            resultados.append({"provedor": nome, "status": "falha_http",
                "http_status": exc.code, "gerou_conteudo": False,
                "mensagem": "O provedor recusou a requisição de catálogo; confira autenticação, endpoint ou limite."})
        except (URLError, TimeoutError, OSError):
            resultados.append({"provedor": nome, "status": "falha_conexao",
                "gerou_conteudo": False, "mensagem": "Não foi possível alcançar o endpoint dentro do tempo limite."})
    return {"resultados": resultados, "total": len(resultados),
        "observacao": "Testes GET de catálogo apenas. Não valida saldo, cota gratuita nem execução de modelos; provedores sem endpoint confirmado são ignorados."}
