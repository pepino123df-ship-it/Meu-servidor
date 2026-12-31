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
    "geracao_imagens": "gerar_imagem",
    "referencias_visuais": "pesquisar_imagens_referencia",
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

PROVEDORES_POR_AGENTE = ("gemini", "zai", "kilo", "vaaya")


def executar_agente_com_provedor(
    agente_id: str,
    provedor: str,
    entrada: dict[str, Any],
    ferramentas: dict[str, Callable[..., Any]],
) -> dict[str, Any]:
    """Roteia todos os agentes: IA usa o provedor escolhido; agentes operacionais preservam sua ferramenta nativa."""
    if provedor not in PROVEDORES_POR_AGENTE:
        return {
            "erro": "Provedor invalido. Escolha gemini, zai, kilo ou vaaya.",
            "provedores_disponiveis": list(PROVEDORES_POR_AGENTE),
        }
    if not isinstance(entrada, dict):
        return {"erro": "A entrada deve ser um objeto com os parametros da tarefa."}

    # Especialistas baseados em prompt usam exclusivamente o provedor escolhido.
    if agente_id in PROMPTS_ESPECIALISTAS:
        tarefa = entrada.get("tarefa") or entrada.get("prompt") or entrada.get("consulta")
        if not isinstance(tarefa, str) or not tarefa.strip():
            return {"erro": "Informe 'tarefa', 'prompt' ou 'consulta' para o agente."}

        contexto = PROMPTS_ESPECIALISTAS[agente_id]
        try:
            if provedor == "gemini":
                ferramenta = ferramentas.get("consultar_gemini")
                if ferramenta is None:
                    return {"erro": "A integracao Gemini nao esta disponivel."}
                resultado = ferramenta(
                    prompt=tarefa.strip(),
                    contexto=contexto,
                    modelo=entrada.get("modelo", ""),
                )
            else:
                ferramenta = ferramentas.get("consultar_ia_gratuita")
                if ferramenta is None:
                    return {"erro": "A integracao de provedores gratuitos nao esta disponivel."}
                resultado = ferramenta(
                    provedor=provedor,
                    prompt=tarefa.strip(),
                    contexto=contexto,
                )
        except Exception as exc:
            return {
                "erro": "A execucao do agente IA falhou.",
                "provedor_escolhido": provedor,
                "detalhe": str(exc),
                "fallback_tentado": False,
            }

        sucesso = resultado.get("sucesso", True) if isinstance(resultado, dict) else True
        return {
            "agente": agente_id,
            "tipo_execucao": "especialista_ia",
            "provedor_escolhido": provedor,
            "resultado": resultado,
            "status": "concluido" if sucesso else "falhou",
            "fallback_tentado": False,
        }

    # Agentes operacionais continuam usando suas ferramentas nativas.
    ferramenta_nome = AGENTE_FERRAMENTA.get(agente_id)
    if ferramenta_nome is None:
        return {
            "erro": "Agente sem rota de execucao. O coordenador-chefe apenas distribui tarefas.",
            "agentes_com_rota": sorted(set(PROMPTS_ESPECIALISTAS) | set(AGENTE_FERRAMENTA)),
        }
    ferramenta = ferramentas.get(ferramenta_nome)
    if ferramenta is None:
        return {
            "erro": f"A ferramenta nativa {ferramenta_nome} nao esta disponivel no servidor.",
            "agente": agente_id,
        }
    try:
        resultado = ferramenta(**entrada)
    except TypeError as exc:
        return {
            "erro": "Parametros invalidos para a ferramenta nativa do agente.",
            "detalhe": str(exc),
            "ferramenta_esperada": ferramenta_nome,
        }
    except Exception as exc:
        return {
            "erro": "A execucao da ferramenta nativa falhou.",
            "detalhe": str(exc),
            "ferramenta_executada": ferramenta_nome,
        }
    sucesso = resultado.get("sucesso", True) if isinstance(resultado, dict) else True
    return {
        "agente": agente_id,
        "tipo_execucao": "ferramenta_nativa",
        "ferramenta_executada": ferramenta_nome,
        "provedor_escolhido": provedor,
        "provedor_aplicado": False,
        "motivo": "Este agente executa uma ferramenta propria, sem chamada de modelo de IA.",
        "resultado": resultado,
        "status": "concluido" if sucesso else "falhou",
        "fallback_tentado": False,
    }

