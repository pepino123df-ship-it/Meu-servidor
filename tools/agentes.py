"""Catálogo inicial de agentes especializados para o MCP de jogos."""

AGENTES = [
    {
        "id": "coordenador",
        "nome": "Coordenador",
        "area": "Distribuição e planejamento",
        "descricao": "Analisa o pedido e encaminha cada parte para o agente especialista adequado.",
        "ferramentas": ["coordenar_tarefa", "listar_agentes"]
    },
    {
        "id": "pesquisa",
        "nome": "Pesquisa",
        "area": "Referências e investigação",
        "descricao": "Organiza perguntas de pesquisa, referências necessárias e pontos a verificar.",
        "ferramentas": ["pesquisar_web"]
    },
    {
        "id": "personagens",
        "nome": "Personagens",
        "area": "Personagens e relações",
        "descricao": "Planeja fichas, personalidades, objetivos, histórias e relações.",
        "ferramentas": ["criar_personagem"]
    },
    {
        "id": "inimigos",
        "nome": "Inimigos",
        "area": "Criaturas e adversários",
        "descricao": "Planeja inimigos, atributos, comportamentos e fraquezas.",
        "ferramentas": ["criar_inimigo"]
    },
    {
        "id": "combate",
        "nome": "Combate",
        "area": "Regras e batalhas",
        "descricao": "Planeja sistemas de combate, dano, defesa e condições de vitória.",
        "ferramentas": ["criar_sistema_combate"]
    },
    {
        "id": "missoes",
        "nome": "Missões",
        "area": "Objetivos e progressão",
        "descricao": "Planeja missões, etapas, escolhas e consequências.",
        "ferramentas": ["criar_missao"]
    },
    {
        "id": "narrativa",
        "nome": "Narrativa",
        "area": "História, diálogos e eventos",
        "descricao": "Desenvolve acontecimentos, diálogos e estrutura narrativa.",
        "ferramentas": ["criar_evento", "criar_dialogo"]
    },
    {
        "id": "mundos",
        "nome": "Mundos",
        "area": "Cenários e ambientação",
        "descricao": "Planeja mundos, regiões, ambientes e descrições.",
        "ferramentas": ["criar_mundo"]
    },
    {
        "id": "unity",
        "nome": "Unity",
        "area": "Estruturação de projetos Unity e scripts C#",
        "descricao": "Prepara scripts C# iniciais e hierarquias de cenas para implementação no Unity Editor.",
        "ferramentas": ["gerar_script_unity", "planejar_cena_unity"]
    },
    {
        "id": "balanceamento",
        "nome": "Análise e balanceamento",
        "area": "Consistência e equilíbrio",
        "descricao": "Analisa atributos numéricos e aponta possíveis desequilíbrios.",
        "ferramentas": ["analisar_balanceamento"]
    }
]

REGRAS = [
    (("personagem", "heroi", "herói", "protagonista", "npc"), "personagens"),
    (("inimigo", "monstro", "criatura", "chefe", "boss"), "inimigos"),
    (("combate", "batalha", "luta", "dano", "defesa"), "combate"),
    (("missao", "missão", "objetivo", "recompensa", "quest"), "missoes"),
    (("dialogo", "diálogo", "fala", "conversa", "historia", "história", "roteiro"), "narrativa"),
    (("evento", "acontecimento"), "narrativa"),
    (("mundo", "mapa", "cenario", "cenário", "ambiente", "regiao", "região"), "mundos"),
    (("unity", "unity editor", "c#", "csharp", "gameobject"), "unity"),\n    (("balanceamento", "equilibrio", "equilíbrio", "atributos", "estatisticas", "estatísticas"), "balanceamento"),
    (("pesquisa", "referencia", "referência", "inspiracao", "inspiração", "investigar"), "pesquisa"),
]


def listar_agentes() -> dict:
    """Retorna o catálogo de agentes especializados disponíveis."""
    return {
        "total": len(AGENTES),
        "agentes": AGENTES,
        "observacao": (
            "Este catálogo define especialidades e ferramentas. A execução autônoma "
            "com raciocínio por IA, pesquisa externa e memória compartilhada exige "
            "pesquisa externa e memória compartilhada estão disponíveis por ferramentas próprias; raciocínio autônomo por IA ainda exige integração de modelo."
        )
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
        "plano": [
            f"{agente['nome']}: {agente['descricao']}"
            for agente in selecionados
        ],
        "status": "planejado",
        "observacao": (
            "O coordenador fez o encaminhamento inicial. Esta versão ainda não "
            "executa automaticamente as ferramentas nem consulta a internet."
        )
    }
