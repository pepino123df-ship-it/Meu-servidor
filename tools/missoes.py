def criar_missao(
    titulo: str,
    objetivo: str,
    dificuldade: str,
    recompensa: str
) -> dict:
    return {
        "titulo": titulo,
        "objetivo": objetivo,
        "dificuldade": dificuldade,
        "recompensa": recompensa
    }
