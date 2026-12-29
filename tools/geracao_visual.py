"""Geração de imagens com Gemini e modelos 3D com Meshy API v2."""
import base64
import json
import os
import re
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

MESHY_BASE = "https://api.meshy.ai/openapi/v2"
IMAGE_MODEL = os.getenv("GEMINI_IMAGE_MODEL", "gemini-3.1-flash-image")
MESHY_MODEL = os.getenv("MESHY_3D_MODEL", "meshy-7.5")
MESHY_TEXTURE_MODEL = os.getenv("MESHY_TEXTURE_MODEL", "meshy-7")


def status_geracao_visual() -> dict:
    return {
        "gemini_imagens": {
            "configurada": bool(os.getenv("GEMINI_API_KEY")),
            "modelo": IMAGE_MODEL,
        },
        "meshy_modelos_3d": {
            "configurada": bool(os.getenv("MESHY_API_KEY")),
            "modelo": MESHY_MODEL,
            "variavel_necessaria": "MESHY_API_KEY",
        },
    }


def gerar_imagem(prompt: str) -> dict:
    """Gera uma imagem PNG e devolve os bytes em base64 para o cliente MCP."""
    prompt = (prompt or "").strip()
    if not prompt or len(prompt) > 4000:
        return {"sucesso": False, "erro": "Informe um prompt de 1 a 4000 caracteres."}
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        return {"sucesso": False, "erro": "GEMINI_API_KEY não está configurada."}
    try:
        from google import genai
        from google.genai import types

        client = genai.Client(api_key=api_key)
        try:
            response = client.models.generate_content(
                model=IMAGE_MODEL,
                contents=prompt,
                config=types.GenerateContentConfig(response_modalities=["IMAGE"]),
            )
            for candidate in (response.candidates or []):
                for part in (candidate.content.parts or []):
                    inline = getattr(part, "inline_data", None)
                    if inline and inline.data:
                        data = inline.data
                        if isinstance(data, str):
                            data = base64.b64decode(data)
                        if len(data) > 8_000_000:
                            return {"sucesso": False, "erro": "Imagem excede o limite de 8 MB."}
                        mime = getattr(inline, "mime_type", None) or "image/png"
                        return {
                            "sucesso": True,
                            "provedor": "Google Gemini",
                            "modelo": IMAGE_MODEL,
                            "mime_type": mime,
                            "imagem_base64": base64.b64encode(data).decode("ascii"),
                            "instrucao": "O cliente pode decodificar imagem_base64 e salvar como arquivo.",
                        }
            return {"sucesso": False, "erro": "O modelo não retornou dados de imagem."}
        finally:
            client.close()
    except Exception as exc:
        return {"sucesso": False, "erro": f"Falha na geração de imagem: {type(exc).__name__}: {exc}"}


def _meshy_request(path: str, method: str = "GET", payload: dict | None = None) -> dict:
    key = os.getenv("MESHY_API_KEY")
    if not key:
        raise RuntimeError("MESHY_API_KEY não está configurada no servidor.")
    body = json.dumps(payload).encode("utf-8") if payload is not None else None
    request = Request(
        MESHY_BASE + path,
        data=body,
        method=method,
        headers={
            "Authorization": "Bearer " + key,
            "Accept": "application/json",
            "Content-Type": "application/json",
        },
    )
    try:
        with urlopen(request, timeout=45) as response:
            raw = response.read(2_000_001)
        if len(raw) > 2_000_000:
            raise ValueError("Resposta da Meshy excedeu 2 MB.")
        return json.loads(raw.decode("utf-8"))
    except HTTPError as exc:
        detail = exc.read(4000).decode("utf-8", "replace")
        raise RuntimeError(f"Meshy HTTP {exc.code}: {detail}") from exc
    except URLError as exc:
        raise RuntimeError(f"Falha de conexão com Meshy: {exc.reason}") from exc


def gerar_modelo_3d(prompt: str, texturizado: bool = True, formato: str = "glb") -> dict:
    """Inicia uma tarefa assíncrona Text-to-3D na Meshy; não bloqueia esperando o modelo."""
    prompt = (prompt or "").strip()
    formato = (formato or "glb").lower()
    if not prompt or len(prompt) > 800:
        return {"sucesso": False, "erro": "Informe um prompt de 1 a 800 caracteres."}
    if formato not in {"glb", "obj", "fbx", "stl", "usdz", "3mf"}:
        return {"sucesso": False, "erro": "Formato deve ser glb, obj, fbx, stl, usdz ou 3mf."}
    payload = {
        "prompt": prompt,
        "ai_model": MESHY_MODEL,
        "should_texture": bool(texturizado),
        "target_formats": [formato],
    }
    if texturizado:
        payload["texture_model"] = MESHY_TEXTURE_MODEL
    try:
        task = _meshy_request("/text-to-3d", "POST", payload)
        task_id = task.get("id") or task.get("result")
        if not task_id:
            return {"sucesso": False, "erro": "Meshy não retornou o ID da tarefa.", "resposta": task}
        return {
            "sucesso": True,
            "provedor": "Meshy",
            "task_id": task_id,
            "status": task.get("status", "PENDING"),
            "modelo": MESHY_MODEL,
            "formato": formato,
            "proxima_etapa": "Chame consultar_tarefa_modelo_3d com este task_id para obter status e link do arquivo.",
            "aviso": "A geração é assíncrona e pode consumir créditos da conta Meshy.",
        }
    except Exception as exc:
        return {"sucesso": False, "erro": str(exc)}


def consultar_tarefa_modelo_3d(task_id: str) -> dict:
    """Consulta o status e URLs de saída de uma tarefa Meshy."""
    task_id = (task_id or "").strip()
    if not re.fullmatch(r"[A-Za-z0-9_-]{8,100}", task_id):
        return {"sucesso": False, "erro": "task_id inválido."}
    try:
        task = _meshy_request("/tasks/" + task_id)
        return {
            "sucesso": True,
            "provedor": "Meshy",
            "task_id": task_id,
            "status": task.get("status"),
            "progresso": task.get("progress"),
            "erro_tarefa": task.get("task_error"),
            "saida": task.get("output"),
            "expira_em": task.get("expires_at"),
            "aviso": "Baixe os arquivos antes do prazo de expiração informado pela Meshy.",
        }
    except Exception as exc:
        return {"sucesso": False, "erro": str(exc)}
