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
        "modelo_gratuito_fixo": "openrouter/free",
        "formato": "OpenAI-compatible; Free Models Router seleciona apenas modelos gratuitos; sem fallback pago",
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
        "modelo_gratuito_fixo": "GLM-4.7-Flash",
        "formato": "OpenAI-compatible; GLM-4.7-Flash gratuito",
    },
    "kilo": {
        "nome": "Kilo Gateway",
        "chave": "KILO_API_KEY",
        "modelo": "KILO_MODEL",
        "base_url": "KILO_BASE_URL",
        "padrao_url": "https://ai-gateway.kilo.ai/api/v1",
        "modelo_gratuito_fixo": "kilo-auto/free",
        "formato": "OpenAI-compatible; Auto Free sem creditos; pode encaminhar dados a provedores terceiros",
    },
    "vaaya": {
        "nome": "Vaaya",
        "chave": "VAAYA_API_KEY",
        "modelo": "VAAYA_MODEL",
        "base_url": "VAAYA_BASE_URL",
        "padrao_url": "https://vaaya.ai/api/llm/v1",
        "modelo_gratuito_fixo": "vaaya/free",
        "formato": "OpenAI-compatible; franquia gratuita diaria sujeita aos termos da conta",
    },
}


def status_provedores_ia() -> dict:
    """Mostra quais provedores têm as variáveis necessárias configuradas."""
    itens = []
    for identificador, cfg in PROVEDORES.items():
        extras = cfg.get("extras", [])
        chave_ok = bool(os.getenv(cfg["chave"], "").strip())
        extras_ok = all(bool(os.getenv(nome, "").strip()) for nome in extras)
        modelo_configurado = os.getenv(cfg["modelo"], "").strip()
        modelo_ok = bool(modelo_configurado or cfg.get("modelo_gratuito_fixo"))
        url = os.getenv(cfg["base_url"], "").strip() or cfg["padrao_url"]
        itens.append({
            "id": identificador,
            "nome": cfg["nome"],
            "chave_configurada": chave_ok,
            "modelo_configurado": modelo_ok,
            "modelo": modelo_configurado or cfg.get("modelo_gratuito_fixo", ""),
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
