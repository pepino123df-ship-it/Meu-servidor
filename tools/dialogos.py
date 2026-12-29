def criar_dialogo(
    personagem: str,
    mensagem: str,
    emocao: str,
    contexto: str
) -> dict:
    return {
        "personagem": personagem,
        "mensagem": mensagem,
        "emocao": emocao,
        "contexto": contexto
    }
