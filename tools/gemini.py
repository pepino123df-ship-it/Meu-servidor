"""Integração com a Gemini API (Google Gen AI SDK)."""
import os


DEFAULT_MODEL = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")


def status_gemini() -> dict:
    """Informa se a chave da Gemini API está configurada, sem revelar seu valor."""
    return {
        "provedor": "Google Gemini",
        "configurada": bool(os.getenv("GEMINI_API_KEY")),
        "modelo_padrao": DEFAULT_MODEL,
        "variavel_necessaria": "GEMINI_API_KEY",
    }


def consultar_gemini(prompt: str, contexto: str = "", modelo: str = "") -> dict:
    """Envia um pedido de texto ao Gemini e retorna a resposta."""
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        return {
            "sucesso": False,
            "erro": "Gemini API ainda não configurada.",
            "instrucao": "Adicione GEMINI_API_KEY nas variáveis de ambiente do serviço Render e faça um novo deploy.",
        }

    prompt = (prompt or "").strip()
    if not prompt:
        return {"sucesso": False, "erro": "O prompt não pode ficar vazio."}
    if len(prompt) > 30000 or len(contexto) > 30000:
        return {"sucesso": False, "erro": "Prompt ou contexto muito longo. Limite cada campo a 30.000 caracteres."}

    try:
        from google import genai

        client = genai.Client(api_key=api_key)
        try:
            partes = []
            if contexto.strip():
                partes.append("CONTEXTO:\\n" + contexto.strip())
            partes.append("PEDIDO:\\n" + prompt)
            resposta = client.models.generate_content(
                model=(modelo or DEFAULT_MODEL),
                contents="\\n\\n".join(partes),
            )
            texto = resposta.text or ""
            if not texto:
                return {"sucesso": False, "erro": "O Gemini não retornou texto nesta resposta."}
            return {
                "sucesso": True,
                "provedor": "Google Gemini",
                "modelo": modelo or DEFAULT_MODEL,
                "resposta": texto,
            }
        finally:
            client.close()
    except Exception as exc:
        return {
            "sucesso": False,
            "erro": f"Falha ao consultar a Gemini API: {type(exc).__name__}: {exc}",
        }
