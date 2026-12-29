"""Catalogo inicial de agentes especializados para o MCP de jogos."""

AGENTES = [
    {"id": "coordenador", "nome": "Coordenador", "area": "Distribuicao e planejamento", "descricao": "Analisa o pedido e encaminha cada parte para o agente especialista adequado.", "ferramentas": ["coordenar_tarefa", "listar_agentes"]},
    {"id": "pesquisa", "nome": "Pesquisa", "area": "Referencias e investigacao", "descricao": "Organiza perguntas de pesquisa e referencias necessarias.", "ferramentas": ["pesquisar_web"]},
    {"id": "personagens", "nome": "Personagens", "area": "Personagens e relacoes", "descricao": "Planeja fichas, personalidades, objetivos, historias e relacoes.", "ferramentas": ["criar_personagem"]},
    {"id": "inimigos", "nome": "Inimigos", "area": "Criaturas e adversarios", "descricao": "Planeja inimigos, atributos, comportamentos e fraquezas.", "ferramentas": ["criar_inimigo"]},
    {"id": "combate", "nome": "Combate", "area": "Regras e batalhas", "descricao": "Planeja sistemas de combate, dano, defesa e condicoes de vitoria.", "ferramentas": ["criar_sistema_combate"]},
    {"id": "missoes", "nome": "Missoes", "area": "Objetivos e progressao", "descricao": "Planeja missoes, etapas, escolhas e consequencias.", "ferramentas": ["criar_missao"]},
    {"id": "narrativa", "nome": "Narrativa", "area": "Historia, dialogos e eventos", "descricao": "Desenvolve acontecimentos, dialogos e estrutura narrativa.", "ferramentas": ["criar_evento", "criar_dialogo"]},
    {"id": "mundos", "nome": "Mundos", "area": "Cenarios e ambientacao", "descricao": "Planeja mundos, regioes, ambientes e descricoes.", "ferramentas": ["criar_mundo"]},
    {"id": "unity", "nome": "Unity", "area": "Estruturacao de projetos Unity e scripts C#", "descricao": "Prepara scripts C# iniciais e hierarquias de cenas para implementacao no Unity Editor.", "ferramentas": ["gerar_script_unity", "planejar_cena_unity"]},
    {"id": "gdevelop", "nome": "Criador Mobile (GDevelop)", "area": "Planejamento de jogos 2D e mobile", "descricao": "Planeja projetos, cenas, objetos e logica de eventos para implementar no GDevelop.", "ferramentas": ["gerar_projeto_gdevelop", "planejar_projeto_gdevelop", "planejar_eventos_gdevelop"]},
    {"id": "godot", "nome": "Criador 3D (Godot)", "area": "Planejamento de jogos 2D e 3D", "descricao": "Planeja projetos Godot, dimensoes, plataformas e arvores de nos de cenas.", "ferramentas": ["planejar_projeto_godot", "planejar_cena_godot"]},
    {"id": "balanceamento", "nome": "Analise e balanceamento", "area": "Consistencia e equilibrio", "descricao": "Analisa atributos numericos e aponta possiveis desequilibrios.", "ferramentas": ["analisar_balanceamento"]}
]

REGRAS = [
    (("personagem", "heroi", "protagonista", "npc"), "personagens"),
    (("inimigo", "monstro", "criatura", "chefe", "boss"), "inimigos"),
    (("combate", "batalha", "luta", "dano", "defesa"), "combate"),
    (("missao", "objetivo", "recompensa", "quest"), "missoes"),
    (("dialogo", "fala", "conversa", "historia", "roteiro"), "narrativa"),
    (("evento", "acontecimento"), "narrativa"),
    (("mundo", "mapa", "cenario", "ambiente", "regiao"), "mundos"),
    (("unity", "unity editor", "c#", "csharp", "gameobject"), "unity"),
    (("gdevelop", "jogo mobile", "jogo para celular", "jogo android", "jogo 2d"), "gdevelop"),
    (("godot", "jogo 3d", "projeto 3d", "godot 3d"), "godot"),
    (("balanceamento", "equilibrio", "atributos", "estatisticas"), "balanceamento"),
    (("pesquisa", "referencia", "inspiracao", "investigar"), "pesquisa"),
]

def listar_agentes() -> dict:
    """Retorna o catalogo de agentes especializados disponiveis."""
    return {
        "total": len(AGENTES),
        "agentes": AGENTES,
        "observacao": "O catalogo define especialidades e ferramentas. Os agentes executam funcoes deterministicas; autonomia por IA exige integracao adicional de modelo."
    }


def coordenar_tarefa(tarefa: str) -> dict:
    """Identifica agentes adequados e sugere ferramentas para uma tarefa."""
    if not isinstance(tarefa, str) or not tarefa.strip():
        return {"erro": "Informe uma tarefa para o coordenador."}
    texto = tarefa.casefold()
    ids = []
    for palavras, agente_id in REGRAS:
        if any(palavra in texto for palavra in palavras) and agente_id not in ids:
            ids.append(agente_id)
    if not ids:
        ids = ["coordenador"]
    selecionados = [agente for agente in AGENTES if agente["id"] in ids]
    ferramentas = []
    for agente in selecionados:
        for ferramenta in agente["ferramentas"]:
            if ferramenta not in ferramentas:
                ferramentas.append(ferramenta)
    return {
        "tarefa": tarefa.strip(),
        "agentes_designados": selecionados,
        "ferramentas_recomendadas": ferramentas,
        "plano": [f"{agente['nome']}: {agente['descricao']}" for agente in selecionados],
        "status": "planejado",
        "observacao": "O coordenador sugere o encaminhamento; a execucao de cada ferramenta deve ser solicitada."
    }
