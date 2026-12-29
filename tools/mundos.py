def criar_mundo(
    nome: str,
    genero: str,
    ambiente: str,
    descricao: str
) -> dict:
    return {
        "nome": nome,
        "genero": genero,
        "ambiente": ambiente,
        "descricao": descricao
    }
