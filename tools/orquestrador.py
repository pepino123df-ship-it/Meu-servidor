"""Execucao controlada de tarefas pelos agentes especialistas do MCP."""
from typing import Any, Callable

AGENTE_FERRAMENTA = {
    "personagens": "criar_personagem",
    "inimigos": "criar_inimigo",
    "combate": "criar_sistema_combate",
    "missoes": "criar_missao",
    "narrativa_evento": "criar_evento",
    "narrativa_dialogo": "criar_dialogo",
    "mundos": "criar_mundo",
    "balanceamento": "analisar_balanceamento",
    "pesquisa": "pesquisar_web",
    "unity": "planejar_cena_unity",
    "gdevelop": "planejar_projeto_gdevelop",
    "godot": "planejar_projeto_godot",
}


def executar_agente(agente_id: str, entrada: dict[str, Any], ferramentas: dict[str, Callable[..., Any]]) -> dict[str, Any]:
    """Executa uma ferramenta existente sob responsabilidade de um agente."""
    if not isinstance(entrada, dict):
        return {"erro": "A entrada deve ser um objeto com os parametros da ferramenta."}
    ferramenta_nome = AGENTE_FERRAMENTA.get(agente_id)
    if ferramenta_nome is None:
        return {"erro": "Agente invalido.", "agentes_com_execucao": sorted(AGENTE_FERRAMENTA)}
    ferramenta = ferramentas.get(ferramenta_nome)
    if ferramenta is None:
        return {"erro": f"A ferramenta {ferramenta_nome} nao esta disponivel no servidor."}
    try:
        resultado = ferramenta(**entrada)
    except TypeError as exc:
        return {"erro": "Parametros invalidos para o agente.", "detalhe": str(exc), "ferramenta_esperada": ferramenta_nome}
    except Exception as exc:
        return {"erro": "A execucao do agente falhou.", "detalhe": str(exc)}
    return {"agente": agente_id, "ferramenta_executada": ferramenta_nome, "resultado": resultado, "status": "concluido"}
