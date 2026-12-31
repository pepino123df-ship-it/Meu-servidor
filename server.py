import os
import asyncio
import json
import base64
import hmac
import uvicorn
from pathlib import Path
from starlette.responses import FileResponse, JSONResponse
from starlette.routing import Route, WebSocketRoute
from starlette.websockets import WebSocketDisconnect
from mcp.server.fastmcp import FastMCP
from mcp.server.transport_security import TransportSecuritySettings

from tools.personagens import criar_personagem as _personagem
from tools.inimigos import criar_inimigo as _inimigo
from tools.combate import criar_sistema_combate as _combate
from tools.missoes import criar_missao as _missao
from tools.eventos import criar_evento as _evento
from tools.dialogos import criar_dialogo as _dialogo
from tools.mundos import criar_mundo as _mundo
from tools.balanceamento import analisar_balanceamento as _balanceamento
from tools.agentes import listar_agentes as _listar_agentes, coordenar_tarefa as _coordenar_tarefa
from tools.orquestrador import executar_agente as _executar_agente, executar_agente_com_provedor as _executar_agente_com_provedor
from tools.pesquisa import pesquisar_web as _pesquisar_web
from tools.memoria import salvar_memoria as _salvar_memoria, consultar_memoria as _consultar_memoria
from tools.unity import gerar_script_unity as _gerar_script_unity, planejar_cena_unity as _planejar_cena_unity
from tools.gdevelop import gerar_projeto_gdevelop as _gerar_projeto_gdevelop, planejar_projeto_gdevelop as _planejar_projeto_gdevelop, planejar_eventos_gdevelop as _planejar_eventos_gdevelop
from tools.godot import planejar_projeto_godot as _planejar_projeto_godot, planejar_cena_godot as _planejar_cena_godot
from tools.gemini import consultar_gemini as _consultar_gemini, status_gemini as _status_gemini, analisar_tela as _analisar_tela, gerar_arquivos_godot as _gerar_arquivos_godot
from tools.polyhaven import pesquisar_assets_polyhaven as _pesquisar_assets_polyhaven, obter_arquivos_asset_polyhaven as _obter_arquivos_asset_polyhaven
from tools.geracao_visual import gerar_imagem as _gerar_imagem, gerar_modelo_3d as _gerar_modelo_3d, consultar_tarefa_modelo_3d as _consultar_tarefa_modelo_3d, status_geracao_visual as _status_geracao_visual
from tools.imagens_referencia import pesquisar_imagens_referencia as _pesquisar_imagens_referencia
from tools.avaliacao_jogos import submeter_jogo_ao_conselho as _submeter_jogo_ao_conselho
from tools.provedores_ia import status_provedores_ia as _status_provedores_ia
from tools.consultar_ia_gratuita import consultar_ia_gratuita as _consultar_ia_gratuita
from tools.teste_openrouter import testar_openrouter as _testar_openrouter
from tools.teste_provedores_ia import testar_provedores_ia as _testar_provedores_ia
from tools.arquivos_jogo import enviar_pasta_para_jogo as _enviar_pasta_para_jogo, baixar_pasta_do_jogo as _baixar_pasta_do_jogo
from tools.builds import iniciar_build as _iniciar_build, listar_builds as _listar_builds, consultar_build as _consultar_build, listar_artifacts_build as _listar_artifacts_build, baixar_artifact_build as _baixar_artifact_build, cancelar_build as _cancelar_build
from tools.cenas_godot import criar_cena_3d_godot as _criar_cena_3d_godot
from tools.testes_jogo import executar_testes_jogo as _executar_testes_jogo, consultar_testes_jogo as _consultar_testes_jogo

security = TransportSecuritySettings(allowed_hosts=["meu-servidor-4.onrender.com", "meu-servidor-4.onrender.com:*"])
mcp = FastMCP("MCP Universal de Jogos", stateless_http=True, json_response=True, transport_security=security)


@mcp.tool()
def enviar_pasta_para_jogo(repositorio: str, pasta_destino: str, arquivos: list[dict], branch: str = "main") -> dict:
    """Envia uma pasta de recursos para o projeto no GitHub. Arquivos usam caminho_relativo e conteudo_base64."""
    return _enviar_pasta_para_jogo(repositorio, pasta_destino, arquivos, branch)


@mcp.tool()
def baixar_pasta_do_jogo(repositorio: str, pasta: str, branch: str = "main") -> dict:
    """Baixa somente a pasta solicitada do projeto GitHub em um ZIP base64."""
    return _baixar_pasta_do_jogo(repositorio, pasta, branch)


@mcp.tool()
def status_provedores_ia() -> dict:
    """Verifica configuracao dos provedores alternativos sem expor chaves."""
    return _status_provedores_ia()


@mcp.tool()
def consultar_ia_gratuita(provedor: str, prompt: str, contexto: str = "") -> dict:
    """Consulta rotas gratuitas fixas de OpenRouter, Z.AI, Kilo ou Vaaya; nunca usa fallback pago."""
    return _consultar_ia_gratuita(provedor, prompt, contexto)


@mcp.tool()
def testar_openrouter() -> dict:
    """Testa conexão e autenticação do OpenRouter via GET /models, sem gerar conteúdo."""
    return _testar_openrouter()


@mcp.tool()
def testar_provedores_ia() -> dict:
    """Testa em lote os provedores configurados usando apenas endpoints GET de catálogo; não gera conteúdo."""
    return _testar_provedores_ia()



@mcp.tool()
def status_gemini() -> dict:
    """Verifica se a integração Gemini está configurada sem expor a chave."""
    return _status_gemini()


@mcp.tool()
def consultar_gemini(prompt: str, contexto: str = "", modelo: str = "") -> dict:
    """Consulta o Google Gemini para raciocínio, planejamento e geração de texto ou código."""
    return _consultar_gemini(prompt, contexto, modelo)


@mcp.tool()
def listar_agentes() -> dict:
    """Lista os agentes especialistas registrados no MCP."""
    return _listar_agentes()


@mcp.tool()
def coordenar_tarefa(tarefa: str) -> dict:
    """Encaminha uma tarefa aos agentes especialistas e retorna um plano."""
    return _coordenar_tarefa(tarefa)


@mcp.tool()
def executar_agente(agente_id: str, entrada: dict) -> dict:
    """Executa uma tarefa estruturada usando a ferramenta do agente escolhido."""
    ferramentas = {
        "listar_agentes": _listar_agentes,
        "coordenar_tarefa": _coordenar_tarefa,
        "criar_personagem": _personagem,
        "criar_inimigo": _inimigo,
        "criar_sistema_combate": _combate,
        "criar_missao": _missao,
        "criar_evento": _evento,
        "criar_dialogo": _dialogo,
        "criar_mundo": _mundo,
        "analisar_balanceamento": _balanceamento,
        "pesquisar_web": _pesquisar_web,
        "gerar_script_unity": _gerar_script_unity,
        "planejar_cena_unity": _planejar_cena_unity,
        "gerar_projeto_gdevelop": _gerar_projeto_gdevelop,
        "planejar_projeto_gdevelop": _planejar_projeto_gdevelop,
        "planejar_eventos_gdevelop": _planejar_eventos_gdevelop,
        "planejar_projeto_godot": _planejar_projeto_godot,
        "planejar_cena_godot": _planejar_cena_godot,
        "gerar_projeto_godot": _gerar_arquivos_godot,
        "consultar_gemini": _consultar_gemini,
        "pesquisar_assets_polyhaven": _pesquisar_assets_polyhaven,
        "gerar_imagem": _gerar_imagem,
        "pesquisar_imagens_referencia": _pesquisar_imagens_referencia,
        "gerar_modelo_3d": _gerar_modelo_3d,
        "consultar_tarefa_modelo_3d": _consultar_tarefa_modelo_3d,
    }
    return _executar_agente(agente_id, entrada, ferramentas)


@mcp.tool()
def executar_agente_com_provedor(agente_id: str, provedor: str, entrada: dict) -> dict:
    """Executa um agente com Gemini, OpenRouter Free, Z.AI, Kilo ou Vaaya explicitamente escolhido; sem fallback."""
    ferramentas = {
        "listar_agentes": _listar_agentes,
        "coordenar_tarefa": _coordenar_tarefa,
        "criar_personagem": _personagem,
        "criar_inimigo": _inimigo,
        "criar_sistema_combate": _combate,
        "criar_missao": _missao,
        "criar_evento": _evento,
        "criar_dialogo": _dialogo,
        "criar_mundo": _mundo,
        "analisar_balanceamento": _balanceamento,
        "pesquisar_web": _pesquisar_web,
        "gerar_script_unity": _gerar_script_unity,
        "planejar_cena_unity": _planejar_cena_unity,
        "gerar_projeto_gdevelop": _gerar_projeto_gdevelop,
        "planejar_projeto_gdevelop": _planejar_projeto_gdevelop,
        "planejar_eventos_gdevelop": _planejar_eventos_gdevelop,
        "planejar_projeto_godot": _planejar_projeto_godot,
        "planejar_cena_godot": _planejar_cena_godot,
        "gerar_projeto_godot": _gerar_arquivos_godot,
        "consultar_gemini": _consultar_gemini,
        "pesquisar_assets_polyhaven": _pesquisar_assets_polyhaven,
        "gerar_imagem": _gerar_imagem,
        "pesquisar_imagens_referencia": _pesquisar_imagens_referencia,
        "gerar_modelo_3d": _gerar_modelo_3d,
        "consultar_tarefa_modelo_3d": _consultar_tarefa_modelo_3d,
    }
    return _executar_agente_com_provedor(agente_id, provedor, entrada, ferramentas)


@mcp.tool()
def submeter_jogo_ao_conselho(nome: str, descricao: str, genero: str, aspectos: dict) -> dict:
    """Submete um jogo ao Tribunal, ao veto do Coordenador-chefe e, se aprovado, ao Galinha."""
    return _submeter_jogo_ao_conselho(nome, descricao, genero, aspectos)


@mcp.tool()
def pesquisar_assets_polyhaven(consulta: str, tipo: str = "all", limite: int = 10) -> dict:
    """Pesquisa modelos 3D, texturas e HDRIs na biblioteca pública Poly Haven."""
    return _pesquisar_assets_polyhaven(consulta, tipo, limite)


@mcp.tool()
def obter_arquivos_asset_polyhaven(asset_id: str) -> dict:
    """Retorna formatos, resoluções e links de download de um asset Poly Haven."""
    return _obter_arquivos_asset_polyhaven(asset_id)


@mcp.tool()
def pesquisar_web(consulta: str, max_resultados: int = 5) -> dict:
    """Pesquisa paginas publicas na web."""
    return _pesquisar_web(consulta, max_resultados)


@mcp.tool()
def salvar_memoria(projeto: str, agente: str, conteudo: str) -> dict:
    """Salva informacao compartilhada vinculada a projeto e agente."""
    return _salvar_memoria(projeto, agente, conteudo)


@mcp.tool()
def consultar_memoria(projeto: str, limite: int = 20) -> dict:
    """Consulta informacoes salvas de um projeto."""
    return _consultar_memoria(projeto, limite)


@mcp.tool()
def gerar_script_unity(nome_classe: str, descricao: str, incluir_update: bool = True) -> dict:
    """Gera uma estrutura inicial de script C# para Unity."""
    return _gerar_script_unity(nome_classe, descricao, incluir_update)


@mcp.tool()
def planejar_cena_unity(nome_cena: str, objetivo: str, objetos: list[str]) -> dict:
    """Planeja a hierarquia de uma cena Unity."""
    return _planejar_cena_unity(nome_cena, objetivo, objetos)


@mcp.tool()
def gerar_projeto_gdevelop(nome_jogo: str, descricao: str, orientacao: str = "landscape", largura: int = 1280, altura: int = 720) -> dict:
    """Gera o JSON nativo de um projeto GDevelop com uma cena inicial vazia."""
    return _gerar_projeto_gdevelop(nome_jogo, descricao, orientacao, largura, altura)


@mcp.tool()
def planejar_projeto_gdevelop(nome_jogo: str, genero: str, descricao: str, plataformas: list[str] | None = None) -> dict:
    """Cria um plano estruturado de projeto para implementar no GDevelop."""
    return _planejar_projeto_gdevelop(nome_jogo, genero, descricao, plataformas)


@mcp.tool()
def planejar_eventos_gdevelop(cena: str, mecanica: str, condicoes: list[str], acoes: list[str]) -> dict:
    """Organiza a logica de uma mecanica em condicoes e acoes para GDevelop."""
    return _planejar_eventos_gdevelop(cena, mecanica, condicoes, acoes)


@mcp.tool()
def planejar_projeto_godot(nome_jogo: str, genero: str, descricao: str, dimensao: str = "3D", plataformas: list[str] | None = None) -> dict:
    """Cria um plano estruturado de projeto para implementar no Godot."""
    return _planejar_projeto_godot(nome_jogo, genero, descricao, dimensao, plataformas)

@mcp.tool()
def gerar_projeto_godot(nome_jogo: str, genero: str, descricao: str, dimensao: str = "3D", plataforma: str = "Android") -> dict:
    """Gera arquivos-fonte completos de um prototipo Godot usando Gemini."""
    return _gerar_arquivos_godot(nome_jogo, genero, descricao, dimensao, plataforma)


@mcp.tool()
def planejar_cena_godot(nome_cena: str, objetivo: str, nos: list[str], dimensao: str = "3D") -> dict:
    """Planeja a arvore de nos de uma cena Godot."""
    return _planejar_cena_godot(nome_cena, objetivo, nos, dimensao)


@mcp.tool()
def criar_personagem(nome: str, genero: str, papel: str, personalidade: str = "Nao definida", historia: str = "Ainda nao definida", habilidades: list[str] | None = None, objetivo: str = "Nao definido", defeito: str = "Nao definido", relacoes: list[str] | None = None) -> dict:
    """Cria uma ficha detalhada de personagem para qualquer genero de jogo."""
    return _personagem(nome, genero, papel, personalidade, historia, habilidades, objetivo, defeito, relacoes)


@mcp.tool()
def criar_inimigo(nome: str, genero_jogo: str, tipo: str, nivel: int = 1, vida: float = 100, ataque: float = 10, defesa: float = 5, velocidade: float = 5, habilidades: list[str] | None = None, comportamento: str = "Ataca quando percebe o jogador", fraqueza: str = "Nao definida", recompensa: str = "Nao definida") -> dict:
    """Cria uma ficha completa de inimigo para jogos."""
    return _inimigo(nome, genero_jogo, tipo, nivel, vida, ataque, defesa, velocidade, habilidades, comportamento, fraqueza, recompensa)


@mcp.tool()
def criar_sistema_combate(genero_jogo: str, sistema: str, personagem: str, inimigo: str, habilidades: list[str] | None = None, regra_dano: str = "Dano causado = ataque do atacante menos defesa do alvo, com minimo de 1.", regra_defesa: str = "A defesa reduz o dano recebido.", condicao_vitoria: str = "Derrotar o inimigo ou cumprir o objetivo da batalha.", condicao_derrota: str = "A vida do personagem chegar a zero ou falhar no objetivo.") -> dict:
    """Configura combate por turnos, em tempo real ou hibrido."""
    return _combate(genero_jogo, sistema, personagem, inimigo, habilidades, regra_dano, regra_defesa, condicao_vitoria, condicao_derrota)


@mcp.tool()
def criar_missao(titulo: str, objetivo: str, dificuldade: str, recompensa: str, descricao: str = "Nao definida", tipo_missao: str = "Principal", local: str = "Nao definido", etapas: list[str] | None = None, objetivos_secundarios: list[str] | None = None, escolhas: list[str] | None = None, consequencias: list[str] | None = None, recompensas_especiais: list[str] | None = None, pre_requisitos: list[str] | None = None, nivel_recomendado: int = 1, duracao_estimada: str = "Nao definida", npc_relacionado: str = "Nao definido") -> dict:
    """Cria missoes detalhadas com etapas, escolhas e consequencias."""
    return _missao(titulo, objetivo, dificuldade, recompensa, descricao, tipo_missao, local, etapas, objetivos_secundarios, escolhas, consequencias, recompensas_especiais, pre_requisitos, nivel_recomendado, duracao_estimada, npc_relacionado)


@mcp.tool()
def criar_evento(titulo: str, descricao: str, tipo: str, impacto: str) -> dict:
    """Cria acontecimentos e eventos para jogos."""
    return _evento(titulo, descricao, tipo, impacto)


@mcp.tool()
def criar_dialogo(personagem: str, mensagem: str, emocao: str, contexto: str) -> dict:
    """Cria dialogos de personagens."""
    return _dialogo(personagem, mensagem, emocao, contexto)


@mcp.tool()
def criar_mundo(nome: str, genero: str, ambiente: str, descricao: str) -> dict:
    """Cria mundos e cenarios para jogos."""
    return _mundo(nome, genero, ambiente, descricao)


@mcp.tool()
def analisar_balanceamento(atributos: dict[str, float]) -> dict:
    """Analisa atributos numericos de elementos de jogos."""
    return _balanceamento(atributos)




@mcp.tool()
def pesquisar_imagens_referencia(consulta: str, categoria: str = "all", limite: int = 12) -> dict:
    """Pesquisa imagens de referencia gratuitas e informa licencas no Wikimedia Commons."""
    return _pesquisar_imagens_referencia(consulta, categoria, limite)


@mcp.tool()
def status_geracao_visual() -> dict:
    """Verifica se os provedores de geração de imagens e modelos 3D estão configurados."""
    return _status_geracao_visual()


@mcp.tool()
def gerar_imagem(prompt: str) -> dict:
    """Gera uma imagem PNG usando Gemini e retorna os dados em base64."""
    return _gerar_imagem(prompt)


@mcp.tool()
def gerar_modelo_3d(prompt: str, texturizado: bool = True, formato: str = "glb") -> dict:
    """Inicia geração assíncrona de um modelo 3D pela Meshy e retorna o ID da tarefa."""
    return _gerar_modelo_3d(prompt, texturizado, formato)


@mcp.tool()
def consultar_tarefa_modelo_3d(task_id: str) -> dict:
    """Consulta status, progresso e links de saída de uma tarefa Meshy."""
    return _consultar_tarefa_modelo_3d(task_id)


@mcp.tool()
def iniciar_build(repositorio: str, workflow_file: str = ".github/workflows/build-operacao-aurora.yml", branch: str = "main") -> dict:
    """Inicia uma compilação pelo GitHub Actions."""
    return _iniciar_build(repositorio, workflow_file, branch)


@mcp.tool()
def listar_builds(repositorio: str, workflow_file: str = ".github/workflows/build-operacao-aurora.yml", branch: str = "", limite: int = 10) -> dict:
    """Lista compilações recentes e seus estados."""
    return _listar_builds(repositorio, workflow_file, branch, limite)


@mcp.tool()
def consultar_build(repositorio: str, run_id: int) -> dict:
    """Consulta andamento, resultado e etapas de uma compilação."""
    return _consultar_build(repositorio, run_id)


@mcp.tool()
def listar_artifacts_build(repositorio: str, run_id: int) -> dict:
    """Lista os arquivos gerados por uma compilação."""
    return _listar_artifacts_build(repositorio, run_id)


@mcp.tool()
def baixar_artifact_build(repositorio: str, artifact_id: int) -> dict:
    """Baixa um artefato de compilação em ZIP base64."""
    return _baixar_artifact_build(repositorio, artifact_id)


@mcp.tool()
def cancelar_build(repositorio: str, run_id: int) -> dict:
    """Solicita o cancelamento de uma compilação em andamento."""
    return _cancelar_build(repositorio, run_id)


@mcp.tool()
def executar_testes_jogo(repositorio: str, projeto_path: str, branch: str = "main") -> dict:
    """Executa testes automáticos de importação e runtime headless de um projeto Godot no GitHub Actions."""
    return _executar_testes_jogo(repositorio, projeto_path, branch)


@mcp.tool()
def consultar_testes_jogo(repositorio: str, run_id: int) -> dict:
    """Consulta o resultado, as etapas e os logs disponíveis dos testes automáticos Godot."""
    return _consultar_testes_jogo(repositorio, run_id)


@mcp.tool()
def criar_cena_3d_godot(repositorio: str, projeto_path: str, nome_cena: str, descricao: str, objetos: list[dict], branch: str = "main") -> dict:
    """Gera uma cena 3D Godot 4 com malhas primitivas, câmera e iluminação e grava o .tscn no GitHub."""
    return _criar_cena_3d_godot(repositorio, projeto_path, nome_cena, descricao, objetos, branch)


async def transmitir_tela(websocket):
    """Recebe quadros contínuos via WebSocket e analisa lotes temporários."""
    token = os.getenv("SCREEN_SHARE_TOKEN", "")
    supplied = websocket.headers.get("authorization", "")
    supplied = supplied[7:] if supplied.lower().startswith("bearer ") else ""
    if not token or not supplied or not hmac.compare_digest(supplied, token):
        await websocket.close(code=4401)
        return
    await websocket.accept()
    frames = []
    try:
        while True:
            message = await websocket.receive_json()
            if message.get("type") != "frame":
                continue
            if message.get("mime_type") != "image/jpeg":
                await websocket.send_json({"type": "error", "message": "Formato inválido."})
                continue
            encoded = message.get("data", "")
            if not isinstance(encoded, str) or len(encoded) > 1600000:
                await websocket.send_json({"type": "error", "message": "Quadro muito grande."})
                continue
            try:
                data = base64.b64decode(encoded, validate=True)
            except Exception:
                await websocket.send_json({"type": "error", "message": "Quadro inválido."})
                continue
            if not data.startswith(bytes.fromhex("ffd8ff")) or len(data) > 1200000:
                await websocket.send_json({"type": "error", "message": "JPEG inválido ou acima do limite."})
                continue
            frames.append({"mime_type": "image/jpeg", "data": data})
            if len(frames) >= 5:
                batch = frames
                frames = []
                result = await asyncio.to_thread(_analisar_tela, batch)
                batch.clear()
                await websocket.send_json({"type": "analysis", "result": result})
    except WebSocketDisconnect:
        pass
    finally:
        frames.clear()


async def analisar_quadros_tela(request):
    """Recebe até 10 quadros temporários autenticados; não salva imagens."""
    token = os.getenv("SCREEN_SHARE_TOKEN", "")
    if not token:
        return JSONResponse({"sucesso": False, "erro": "Compartilhamento ainda não configurado no servidor."}, status_code=503)
    auth = request.headers.get("authorization", "")
    supplied = auth[7:] if auth.lower().startswith("bearer ") else ""
    if not supplied or not hmac.compare_digest(supplied, token):
        return JSONResponse({"sucesso": False, "erro": "Não autorizado."}, status_code=401)
    try:
        length = int(request.headers.get("content-length", "0"))
        if length <= 0 or length > 10000000:
            return JSONResponse({"sucesso": False, "erro": "Tamanho do envio inválido (máximo 10 MB)."}, status_code=413)
        raw = await request.body()
        if len(raw) > 10000000:
            return JSONResponse({"sucesso": False, "erro": "Envio excede 10 MB."}, status_code=413)
        payload = json.loads(raw)
        items = payload.get("frames")
        if not isinstance(items, list) or not 1 <= len(items) <= 10:
            return JSONResponse({"sucesso": False, "erro": "Envie de 1 a 10 quadros."}, status_code=400)
        frames = []
        total = 0
        for item in items:
            mime = item.get("mime_type")
            encoded = item.get("data")
            if mime not in ("image/jpeg", "image/png") or not isinstance(encoded, str):
                return JSONResponse({"sucesso": False, "erro": "Formato de quadro inválido."}, status_code=400)
            data = base64.b64decode(encoded, validate=True)
            total += len(data)
            if not data or len(data) > 1500000 or total > 8000000:
                return JSONResponse({"sucesso": False, "erro": "Quadros excedem o limite permitido."}, status_code=413)
            if mime == "image/jpeg" and not data.startswith(bytes.fromhex("ffd8ff")):
                return JSONResponse({"sucesso": False, "erro": "Imagem JPEG inválida."}, status_code=400)
            if mime == "image/png" and not data.startswith(bytes.fromhex("89504e470d0a1a0a")):
                return JSONResponse({"sucesso": False, "erro": "Imagem PNG inválida."}, status_code=400)
            frames.append({"mime_type": mime, "data": data})
        result = _analisar_tela(frames)
        return JSONResponse(result, status_code=200 if result.get("sucesso") else 502)
    except (ValueError, json.JSONDecodeError):
        return JSONResponse({"sucesso": False, "erro": "JSON ou imagem inválida."}, status_code=400)
    finally:
        if "frames" in locals():
            frames.clear()


async def pagina_portal(request):
    arquivo = Path(__file__).parent / "web" / "index.html"
    return FileResponse(arquivo, media_type="text/html")


async def pagina_jogo(request):
    arquivo = Path(__file__).parent / "web" / "jogo.html"
    return FileResponse(arquivo, media_type="text/html")


if __name__ == "__main__":
    app = mcp.streamable_http_app()
    app.routes.append(Route("/", pagina_portal, methods=["GET"]))
    app.routes.append(Route("/jogar", pagina_jogo, methods=["GET"]))
    app.routes.append(Route("/screen/analyze", analisar_quadros_tela, methods=["POST"]))
    app.routes.append(WebSocketRoute("/screen/stream", transmitir_tela))
    uvicorn.run(app, host="0.0.0.0", port=int(os.environ.get("PORT", 10000)))
