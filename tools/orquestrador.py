"""Execucao controlada de tarefas pelos agentes especialistas do MCP."""
from typing import Any, Callable
from tools.agentes import PROMPTS_ESPECIALISTAS

AGENTE_FERRAMENTA = {
    "personagens": "criar_personagem",
    "inimigos": "criar_inimigo",
    "combate": "criar_sistema_combate",
    "missoes": "criar_missao",
    "narrativa": "criar_evento",
    "mundos": "criar_mundo",
    "balanceamento": "analisar_balanceamento",
    "pesquisa": "pesquisar_web",
    "unity": "planejar_cena_unity",
    "gdevelop": "planejar_projeto_gdevelop",
    "godot": "planejar_projeto_godot",
    "geracao_imagens": "gerar_imagem",\n    "referencias_visuais": "pesquisar_imagens_referencia",
    "modelagem_3d_ia": "gerar_modelo_3d",
}

def executar_agente(agente_id: str, entrada: dict[str, Any], ferramentas: dict[str, Callable[..., Any]]) -> dict[str, Any]:
    """Executa uma ferramenta existente ou um especialista orientado pelo Gemini."""
    if not isinstance(entrada, dict):
        return {"erro": "A entrada deve ser um objeto com os parametros da ferramenta."}

    if agente_id in PROMPTS_ESPECIALISTAS:
        ferramenta = ferramentas.get("consultar_gemini")
        if ferramenta is None:
            return {"erro": "A integracao Gemini nao esta disponivel."}
        tarefa = entrada.get("tarefa") or entrada.get("prompt") or entrada.get("consulta")
        if not isinstance(tarefa, str) or not tarefa.strip():
            return {"erro": "Informe 'tarefa', 'prompt' ou 'consulta' para o agente."}
        try:
            resultado = ferramenta(
                prompt=tarefa.strip(),
                contexto=PROMPTS_ESPECIALISTAS[agente_id],
                modelo=entrada.get("modelo", "")
            )
        except Exception as exc:
            return {"erro": "A execucao do agente IA falhou.", "detalhe": str(exc)}
        return {"agente": agente_id, "ferramenta_executada": "consultar_gemini", "resultado": resultado, "status": "concluido"}

    ferramenta_nome = AGENTE_FERRAMENTA.get(agente_id)
    if ferramenta_nome is None:
        return {"erro": "Agente invalido.", "agentes_com_execucao": sorted(list(AGENTE_FERRAMENTA) + list(PROMPTS_ESPECIALISTAS))}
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
