"""Configuracao segura dos provedores alternativos de IA.

Este modulo apenas verifica variaveis de ambiente. Nunca imprime nem retorna
chaves. Modelos nao recebem valores padrao para evitar selecao involuntaria
de modelos com cobranca. URLs padrao sao apenas enderecos documentados.
"""
import os

PROVEDORES = {
    "openrouter": {
        "nome": "OpenRouter",
        "chave": "OPENROUTER_API_KEY",
        "modelo": "OPENROUTER_MODEL",
        "base_url": "OPENROUTER_BASE_URL",
        "padrao_url": "https://openrouter.ai/api/v1",
        "formato": "OpenAI-compatible",
    },
    "cloudflare": {
        "nome": "Cloudflare Workers AI",
        "chave": "CLOUDFLARE_API_TOKEN",
        "modelo": "CLOUDFLARE_MODEL",
        "base_url": "CLOUDFLARE_BASE_URL",
        "padrao_url": "https://api.cloudflare.com/client/v4",
        "extras": ["CLOUDFLARE_ACCOUNT_ID"],
        "formato": "Cloudflare AI REST; catalogo por Account ID",
    },
    "nvidia": {
        "nome": "NVIDIA NIM",
        "chave": "NVIDIA_API_KEY",
        "modelo": "NVIDIA_MODEL",
        "base_url": "NVIDIA_BASE_URL",
        "padrao_url": "https://integrate.api.nvidia.com/v1",
        "formato": "OpenAI-compatible",
    },
    "cohere": {
        "nome": "Cohere",
        "chave": "COHERE_API_KEY",
        "modelo": "COHERE_MODEL",
        "base_url": "COHERE_BASE_URL",
        "padrao_url": "https://api.cohere.com/v2",
        "formato": "Cohere Chat API v2; catalogo em /v1/models",
    },
    "zai": {
        "nome": "Z.AI",
        "chave": "ZAI_API_KEY",
        "modelo": "ZAI_MODEL",
        "base_url": "ZAI_BASE_URL",
        "padrao_url": "https://api.z.ai/api/paas/v4",
        "formato": "OpenAI-compatible",
    },
    "sambanova": {
        "nome": "SambaNova",
        "chave": "SAMBANOVA_API_KEY",
        "modelo": "SAMBANOVA_MODEL",
        "base_url": "SAMBANOVA_BASE_URL",
        "padrao_url": "https://api.sambanova.ai/v1",
        "formato": "OpenAI-compatible",
    },
    "kilo": {
        "nome": "Kilo Gateway",
        "chave": "KILO_API_KEY",
        "modelo": "KILO_MODEL",
        "base_url": "KILO_BASE_URL",
        "padrao_url": "https://ai-gateway.kilo.ai/api/v1",
        "formato": "OpenAI-compatible; OpenAPI publico em /openapi.json",
    },
    "ovhcloud": {
        "nome": "OVHcloud AI Endpoints",
        "chave": "OVHCLOUD_API_KEY",
        "modelo": "OVHCLOUD_MODEL",
        "base_url": "OVHCLOUD_BASE_URL",
        "padrao_url": "https://oai.endpoints.kepler.ai.cloud.ovh.net/v1",
        "formato": "Endpoint de inferencia; pode exigir URL regional da conta",
    },
    "vaaya": {
        "nome": "Vaaya",
        "chave": "VAAYA_API_KEY",
        "modelo": "VAAYA_MODEL",
        "base_url": "VAAYA_BASE_URL",
        "padrao_url": "https://vaaya.ai/api/llm/v1",
        "formato": "OpenAI-compatible; chamadas de modelo sao cobradas por token",
    },
}


def status_provedores_ia() -> dict:
    """Mostra quais provedores têm as variáveis necessárias configuradas."""
    itens = []
    for identificador, cfg in PROVEDORES.items():
        extras = cfg.get("extras", [])
        chave_ok = bool(os.getenv(cfg["chave"], "").strip())
        extras_ok = all(bool(os.getenv(nome, "").strip()) for nome in extras)
        modelo_ok = bool(os.getenv(cfg["modelo"], "").strip())
        url = os.getenv(cfg["base_url"], "").strip() or cfg["padrao_url"]
        itens.append({
            "id": identificador,
            "nome": cfg["nome"],
            "chave_configurada": chave_ok,
            "modelo_configurado": modelo_ok,
            "url_configurada": bool(url),
            "campos_adicionais_configurados": extras_ok,
            "pronto_para_configuracao": chave_ok and modelo_ok and bool(url) and extras_ok,
            "variaveis_necessarias": [cfg["chave"], cfg["modelo"], cfg["base_url"]] + extras,
            "formato_api": cfg["formato"],
        })
    return {
        "provedores": itens,
        "total": len(itens),
        "observacao": (
            "Verifica apenas variaveis. URLs padrao nao configuram modelos nem "
            "habilitam inferencia. Nao testa saldo, cota gratuita ou validade completa "
            "das chaves; os agentes nao foram redirecionados."
        ),
    }
