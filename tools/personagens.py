def criar_personagem(nome: str, genero: str, papel: str) -> dict:
    return {
        "nome": nome,
        "genero": genero,
        "papel": papel,
        "descricao": f"{nome} é um personagem do gênero {genero}, com o papel de {papel}."
    }
