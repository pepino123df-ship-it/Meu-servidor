"""Integração com a Gemini API (Google Gen AI SDK)."""
import os


DEFAULT_MODEL = "gemini-3.5-flash-lite"  # Modelo fixo; nao aceitar override por ambiente ou chamada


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

    if not isinstance(prompt, str) or not isinstance(contexto, str):
        return {"sucesso": False, "erro": "Prompt e contexto devem ser textos."}
    prompt = prompt.strip()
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
                model=DEFAULT_MODEL,
                contents="\\n\\n".join(partes),
            )
            texto = resposta.text or ""
            if not texto:
                return {"sucesso": False, "erro": "O Gemini não retornou texto nesta resposta."}
            return {
                "sucesso": True,
                "provedor": "Google Gemini",
                "modelo": DEFAULT_MODEL,
                "resposta": texto,
            }
        finally:
            client.close()
    except Exception as exc:
        return {
            "sucesso": False,
            "erro": f"Falha ao consultar a Gemini API: {type(exc).__name__}: {exc}",
        }


def gerar_arquivos_godot(nome_jogo: str, genero: str, descricao: str, dimensao: str = "3D", plataforma: str = "Android") -> dict:
    """Gera arquivos-fonte de um prototipo Godot usando Gemini, sem gravar no disco."""
    import json
    import re

    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        return {"sucesso": False, "erro": "Gemini API não configurada."}

    nome_jogo = (nome_jogo or "").strip()
    genero = (genero or "").strip()
    descricao = (descricao or "").strip()
    dimensao = (dimensao or "3D").upper()
    plataforma = (plataforma or "Android").strip()

    if not nome_jogo or not genero or not descricao:
        return {"sucesso": False, "erro": "Informe nome_jogo, genero e descricao."}
    if dimensao not in ("2D", "3D"):
        return {"sucesso": False, "erro": "dimensao deve ser 2D ou 3D."}
    if len(nome_jogo) > 80 or len(genero) > 120 or len(descricao) > 5000:
        return {"sucesso": False, "erro": "Um dos campos ultrapassou o limite permitido."}

    prompt = f"""
Crie um prototipo inicial jogavel em Godot 4.3 ou superior.
Retorne SOMENTE JSON valido no formato:
{{
  "arquivos": [
    {{"caminho":"project.godot","conteudo":"..."}},
    {{"caminho":"scenes/main.tscn","conteudo":"..."}},
    {{"caminho":"scripts/main.gd","conteudo":"..."}},
    {{"caminho":"LEIA-ME.txt","conteudo":"..."}}
  ],
  "instrucoes": ["..."]
}}
Projeto: {nome_jogo}
Genero: {genero}
Dimensao: {dimensao}
Plataforma principal: {plataforma}
Descricao: {descricao}

Regras obrigatorias:
- Gere de 3 a 10 arquivos completos, sem reticencias ou trechos omitidos.
- Inclua project.godot e uma cena principal .tscn que abra sem recursos externos.
- Inclua scripts GDScript completos, compatíveis com Godot 4.
- Use apenas caminhos relativos dentro do projeto; sem caminhos absolutos, ../, URLs ou arquivos binarios.
- Para Android, priorize controles touch e interface adaptável.
- Não dependa de imagens, sons ou fontes que não estejam entre os arquivos gerados.
- Não invente funcionalidades complexas que não possam ser implementadas no prototipo inicial.
- O jogo deve iniciar na cena principal configurada em project.godot.
- Use JSON válido, escapando quebras de linha dentro dos conteúdos.
"""

    try:
        from google import genai
        from google.genai import types

        client = genai.Client(api_key=api_key)
        try:
            response = client.models.generate_content(
                model=DEFAULT_MODEL,
                contents=prompt,
                config=types.GenerateContentConfig(
                    response_mime_type="application/json",
                    temperature=0.25,
                ),
            )
            raw = response.text or ""
            data = json.loads(raw)
            files = data.get("arquivos", [])
            if not isinstance(files, list) or not 3 <= len(files) <= 10:
                return {"sucesso": False, "erro": "Gemini retornou quantidade inválida de arquivos."}

            safe_files = {}
            total = 0
            for item in files:
                if not isinstance(item, dict):
                    return {"sucesso": False, "erro": "Formato de arquivo inválido."}
                path = item.get("caminho")
                content = item.get("conteudo")
                if not isinstance(path, str) or not isinstance(content, str):
                    return {"sucesso": False, "erro": "Cada arquivo precisa de caminho e conteúdo em texto."}
                path = path.strip().replace("\\", "/")
                if path.startswith("/") or ".." in path.split("/") or not re.fullmatch(r"[A-Za-z0-9_./ -]+", path):
                    return {"sucesso": False, "erro": f"Caminho de arquivo não permitido: {path}"}
                if not path.lower().endswith((".godot", ".tscn", ".gd", ".txt", ".tres", ".gdshader")):
                    return {"sucesso": False, "erro": f"Extensão não permitida: {path}"}
                if path in safe_files:
                    return {"sucesso": False, "erro": f"Arquivo duplicado: {path}"}
                total += len(content.encode("utf-8"))
                if len(content) > 60000 or total > 180000:
                    return {"sucesso": False, "erro": "Arquivos gerados excedem o limite de tamanho."}
                safe_files[path] = content

            if "project.godot" not in safe_files or not any(p.endswith(".tscn") for p in safe_files):
                return {"sucesso": False, "erro": "O projeto precisa conter project.godot e ao menos uma cena .tscn."}
            return {
                "sucesso": True,
                "motor": "Godot 4",
                "modelo": DEFAULT_MODEL,
                "nome_jogo": nome_jogo,
                "arquivos": safe_files,
                "instrucoes": data.get("instrucoes", []),
                "aviso": "Arquivos gerados, ainda não gravados no GitHub nem testados pelo editor Godot.",
            }
        finally:
            client.close()
    except json.JSONDecodeError:
        return {"sucesso": False, "erro": "Gemini não retornou JSON válido. Tente novamente."}
    except Exception as exc:
        return {"sucesso": False, "erro": f"Falha ao gerar projeto: {type(exc).__name__}: {exc}"}
