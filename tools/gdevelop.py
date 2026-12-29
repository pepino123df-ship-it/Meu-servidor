"""Ferramentas para planejar jogos destinados ao GDevelop no celular."""

def planejar_projeto_gdevelop(nome_jogo: str, genero: str, descricao: str, plataformas: list[str] | None = None) -> dict:
    """Cria um plano estruturado de projeto para implementar no GDevelop."""
    if not nome_jogo.strip() or not genero.strip() or not descricao.strip():
        return {"erro": "Informe nome_jogo, genero e descricao."}
    return {
        "motor": "GDevelop",
        "nome_jogo": nome_jogo.strip(),
        "genero": genero.strip(),
        "descricao": descricao.strip(),
        "plataformas": plataformas or ["Android"],
        "cenas_sugeridas": [
            {"nome": "Menu", "objetivo": "Apresentar o jogo e iniciar a partida."},
            {"nome": "Fase1", "objetivo": "Executar a jogabilidade principal."},
            {"nome": "GameOver", "objetivo": "Mostrar o resultado e permitir reiniciar."}
        ],
        "objetos_iniciais": ["Player", "Inimigo", "Cenario", "Botao"],
        "observacao": "Isto e um plano estruturado, nao um arquivo nativo .json do GDevelop. A montagem e exportacao ainda devem ser feitas no editor."
    }


def planejar_eventos_gdevelop(cena: str, mecanica: str, condicoes: list[str], acoes: list[str]) -> dict:
    """Organiza a logica de uma mecanica em condicoes e acoes para o editor de eventos."""
    if not cena.strip() or not mecanica.strip():
        return {"erro": "Informe cena e mecanica."}
    return {
        "motor": "GDevelop",
        "cena": cena.strip(),
        "mecanica": mecanica.strip(),
        "eventos": [{
            "condicoes": condicoes or ["Definir quando a mecanica deve acontecer"],
            "acoes": acoes or ["Definir o resultado esperado"]
        }],
        "observacao": "Logica organizada para reproduzir no editor visual de eventos do GDevelop; nao e um evento nativo importavel."
    }
