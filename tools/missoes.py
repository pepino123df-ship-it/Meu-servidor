def criar_missao(
    titulo: str,
    objetivo: str,
    dificuldade: str,
    recompensa: str,
    descricao: str = "Não definida",
    tipo_missao: str = "Principal",
    local: str = "Não definido",
    etapas: list[str] | None = None,
    objetivos_secundarios: list[str] | None = None,
    escolhas: list[str] | None = None,
    consequencias: list[str] | None = None,
    recompensas_especiais: list[str] | None = None,
    pre_requisitos: list[str] | None = None,
    nivel_recomendado: int = 1,
    duracao_estimada: str = "Não definida",
    npc_relacionado: str = "Não definido"
) -> dict:
    """Cria uma missão detalhada com etapas, ramificações e recompensas."""

    titulo = titulo.strip()
    objetivo = objetivo.strip()
    dificuldade = dificuldade.strip()
    recompensa = recompensa.strip()

    if not titulo or not objetivo or not dificuldade or not recompensa:
        return {
            "erro": "Título, objetivo, dificuldade e recompensa são obrigatórios."
        }

    if nivel_recomendado < 1:
        return {"erro": "O nível recomendado deve ser maior ou igual a 1."}

    etapas = etapas or []
    objetivos_secundarios = objetivos_secundarios or []
    escolhas = escolhas or []
    consequencias = consequencias or []
    recompensas_especiais = recompensas_especiais or []
    pre_requisitos = pre_requisitos or []

    return {
        "titulo": titulo,
        "descricao": descricao,
        "tipo_missao": tipo_missao,
        "objetivo_principal": objetivo,
        "objetivos_secundarios": objetivos_secundarios,
        "dificuldade": dificuldade,
        "nivel_recomendado": nivel_recomendado,
        "local": local,
        "npc_relacionado": npc_relacionado,
        "pre_requisitos": pre_requisitos,
        "etapas": etapas,
        "escolhas_do_jogador": escolhas,
        "consequencias": consequencias,
        "recompensa_principal": recompensa,
        "recompensas_especiais": recompensas_especiais,
        "duracao_estimada": duracao_estimada,
        "missao_completa": True
    }
