def criar_inimigo(
    nome: str,
    genero_jogo: str,
    tipo: str,
    nivel: int = 1,
    vida: float = 100,
    ataque: float = 10,
    defesa: float = 5,
    velocidade: float = 5,
    habilidades: list[str] | None = None,
    comportamento: str = "Ataca quando percebe o jogador",
    fraqueza: str = "Não definida",
    recompensa: str = "Não definida"
) -> dict:
    """Cria uma ficha configurável de inimigo para jogos."""

    nome = nome.strip()
    genero_jogo = genero_jogo.strip()
    tipo = tipo.strip()

    if not nome or not genero_jogo or not tipo:
        return {
            "erro": "Nome, gênero do jogo e tipo do inimigo são obrigatórios."
        }

    if nivel < 1:
        return {"erro": "O nível deve ser maior ou igual a 1."}

    atributos = {
        "vida": vida,
        "ataque": ataque,
        "defesa": defesa,
        "velocidade": velocidade
    }

    if any(valor < 0 for valor in atributos.values()):
        return {"erro": "Os atributos numéricos não podem ser negativos."}

    return {
        "nome": nome,
        "genero_do_jogo": genero_jogo,
        "tipo": tipo,
        "nivel": nivel,
        "atributos": atributos,
        "habilidades": habilidades or [],
        "comportamento": comportamento,
        "fraqueza": fraqueza,
        "recompensa": recompensa,
        "ficha_completa": True
    }
