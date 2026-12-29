"""Ferramentas de planejamento para projetos Godot 2D e 3D."""

def planejar_projeto_godot(nome_jogo: str, genero: str, descricao: str, dimensao: str = "3D", plataformas: list[str] | None = None) -> dict:
    """Cria um plano estruturado de projeto para implementar no Godot."""
    if dimensao.upper() not in ("2D", "3D"):
        return {"erro": "A dimensao deve ser 2D ou 3D."}
    return {
        "motor": "Godot",
        "nome_jogo": nome_jogo,
        "genero": genero,
        "dimensao": dimensao.upper(),
        "descricao": descricao,
        "plataformas": plataformas or ["Android"],
        "estrutura_sugerida": [
            "project.godot",
            "scenes/",
            "scripts/",
            "assets/",
            "ui/"
        ],
        "cenas_iniciais": ["Main", "Player", "World", "UI"],
        "orientacoes": [
            "Definir resolucao e orientacao para a plataforma-alvo.",
            "Separar cenas, scripts e recursos.",
            "Testar desempenho no dispositivo-alvo."
        ],
        "status": "planejado",
        "limite": "Este resultado e um plano; nao cria ainda um projeto Godot nativo."
    }


def planejar_cena_godot(nome_cena: str, objetivo: str, nos: list[str], dimensao: str = "3D") -> dict:
    """Planeja a arvore de nos de uma cena Godot."""
    tipo = dimensao.upper()
    if tipo not in ("2D", "3D"):
        return {"erro": "A dimensao deve ser 2D ou 3D."}
    raiz = "Node2D" if tipo == "2D" else "Node3D"
    return {
        "motor": "Godot",
        "cena": nome_cena,
        "dimensao": tipo,
        "objetivo": objetivo,
        "arvore_de_nos": [{"nome": nome_cena, "tipo": raiz, "filhos": nos}],
        "status": "planejado",
        "limite": "A arvore e uma especificacao; nao foi gravada em um arquivo .tscn."
    }
