def criar_sistema_combate(
    genero_jogo: str,
    sistema: str,
    personagem: str,
    inimigo: str,
    habilidades: list[str] | None = None,
    regra_dano: str = "Dano causado = ataque do atacante menos defesa do alvo, com mínimo de 1.",
    regra_defesa: str = "A defesa reduz o dano recebido.",
    condicao_vitoria: str = "Derrotar o inimigo ou cumprir o objetivo da batalha.",
    condicao_derrota: str = "A vida do personagem chegar a zero ou falhar no objetivo."
) -> dict:
    """Configura um sistema de combate por turnos, em tempo real ou híbrido."""

    genero_jogo = genero_jogo.strip()
    sistema = sistema.strip().lower()
    personagem = personagem.strip()
    inimigo = inimigo.strip()

    sistemas_validos = {
        "turnos": "Por turnos",
        "tempo real": "Tempo real",
        "hibrido": "Híbrido",
        "híbrido": "Híbrido"
    }

    if not genero_jogo or not personagem or not inimigo:
        return {
            "erro": "Gênero do jogo, personagem e inimigo são obrigatórios."
        }

    if sistema not in sistemas_validos:
        return {
            "erro": "Sistema inválido. Escolha: turnos, tempo real ou híbrido."
        }

    return {
        "genero_do_jogo": genero_jogo,
        "sistema_de_combate": sistemas_validos[sistema],
        "personagem": personagem,
        "inimigo": inimigo,
        "habilidades_disponiveis": habilidades or [],
        "regra_de_dano": regra_dano,
        "regra_de_defesa": regra_defesa,
        "condicao_de_vitoria": condicao_vitoria,
        "condicao_de_derrota": condicao_derrota,
        "configuracao_completa": True
    }
