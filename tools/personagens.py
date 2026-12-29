def criar_personagem(
    nome: str,
    genero: str,
    papel: str,
    personalidade: str = "Não definida",
    historia: str = "Ainda não definida",
    habilidades: list[str] | None = None,
    objetivo: str = "Não definido",
    defeito: str = "Não definido",
    relacoes: list[str] | None = None
) -> dict:
    """Cria uma ficha detalhada de personagem para qualquer gênero de jogo."""

    nome = nome.strip()
    genero = genero.strip()
    papel = papel.strip()

    if not nome or not genero or not papel:
        return {
            "erro": "Nome, gênero do jogo e papel do personagem são obrigatórios."
        }

    habilidades = habilidades or []
    relacoes = relacoes or []

    return {
        "nome": nome,
        "genero_do_jogo": genero,
        "papel": papel,
        "personalidade": personalidade,
        "historia": historia,
        "habilidades": habilidades,
        "objetivo": objetivo,
        "defeito": defeito,
        "relacoes": relacoes,
        "ficha_completa": True
    }
