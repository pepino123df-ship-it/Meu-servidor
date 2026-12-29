def analisar_balanceamento(atributos: dict) -> dict:
    if not atributos:
        return {"erro": "Nenhum atributo informado."}

    valores = list(atributos.values())

    if not all(isinstance(v, (int, float)) for v in valores):
        return {"erro": "Todos os atributos devem ser numéricos."}

    maior = max(valores)
    menor = min(valores)
    media = sum(valores) / len(valores)

    return {
        "atributos": atributos,
        "maior_atributo": maior,
        "menor_atributo": menor,
        "media": round(media, 2),
        "diferenca": maior - menor
    }
