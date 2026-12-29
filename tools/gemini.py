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


def analisar_tela(frames: list[dict]) -> dict:
    """Analisa quadros temporários da tela; não grava imagens em disco."""
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        return {"sucesso": False, "erro": "Gemini API não configurada."}
    if not frames or len(frames) > 10:
        return {"sucesso": False, "erro": "Envie de 1 a 10 quadros."}
    try:
        from google import genai
        from google.genai import types

        client = genai.Client(api_key=api_key)
        try:
            contents = [
                "Analise estes quadros da tela em ordem. Descreva apenas o que é visível e ajude com a tarefa indicada. "
                "Não tente inferir senhas, códigos, dados pessoais ou informações ocultas. "
                "Se houver conteúdo sensível, avise para o usuário pausar o compartilhamento."
            ]
            for frame in frames:
                contents.append(types.Part.from_bytes(
                    data=frame["data"], mime_type=frame["mime_type"]
                ))
            response = client.models.generate_content(
                model=DEFAULT_MODEL, contents=contents
            )
            return {
                "sucesso": bool(response.text),
                "provedor": "Google Gemini",
                "modelo": DEFAULT_MODEL,
                "analise": response.text or "Não foi possível interpretar os quadros."
            }
        finally:
            client.close()
    except Exception as exc:
        return {"sucesso": False, "erro": f"Falha na análise: {type(exc).__name__}: {exc}"}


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
