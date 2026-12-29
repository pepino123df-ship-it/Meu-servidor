def criar_evento(
    titulo: str,
    descricao: str,
    tipo: str,
    impacto: str
) -> dict:
    return {
        "titulo": titulo,
        "descricao": descricao,
        "tipo": tipo,
        "impacto": impacto
    }
