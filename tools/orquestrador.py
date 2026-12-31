"""Execucao controlada de tarefas pelos agentes especialistas do MCP."""
from typing import Any, Callable
from tools.agentes import AGENTES, PROMPTS_ESPECIALISTAS

# Ferramentas nativas permitidas para cada agente. A primeira e a rota padrao;
# o chamador pode selecionar outra ferramenta declarada no catalogo usando
# entrada["ferramenta"]. Agentes de IA mantem sua rota de modelo por padrao.
AGENTE_FERRAMENTAS_NATIVAS = {
    "coordenador": ("coordenar_tarefa", "listar_agentes"),
    "pesquisa": ("pesquisar_web",),
    "personagens": ("criar_personagem",),
    "inimigos": ("criar_inimigo",),
    "combate": ("criar_sistema_combate",),
    "missoes": ("criar_missao",),
    "narrativa": ("criar_evento", "criar_dialogo"),
    "mundos": ("criar_mundo",),
    "unity": ("gerar_script_unity", "planejar_cena_unity"),
    "gdevelop": ("gerar_projeto_gdevelop", "planejar_projeto_gdevelop", "planejar_eventos_gdevelop"),
    "godot": ("planejar_projeto_godot", "planejar_cena_godot", "gerar_projeto_godot"),
    "balanceamento": ("analisar_balanceamento",),
    # Pesquisa de assets tambem pode usar o modelo para comparacoes; quando
    # ferramenta=pesquisar_assets_polyhaven, executa a busca publica nativa.
    "pesquisa_assets": ("pesquisar_assets_polyhaven",),
    "geracao_imagens": ("gerar_imagem",),
    "referencias_visuais": ("pesquisar_imagens_referencia",),
    "modelagem_3d_ia": ("gerar_modelo_3d", "consultar_tarefa_modelo_3d"),
}

PROVEDORES_POR_AGENTE = ("gemini", "openrouter", "zai", "kilo", "vaaya")


def _executar_nativa(
    agente_id: str,
    entrada: dict[str, Any],
    ferramentas: dict[str, Callable[..., Any]],
    ferramenta_solicitada: Any = None,
) -> dict[str, Any]:
    permitidas = AGENTE_FERRAMENTAS_NATIVAS.get(agente_id, ())
    if not permitidas:
        return {"erro": "Agente sem ferramenta nativa configurada.", "agente": agente_id}

    escolhida = ferramenta_solicitada or permitidas[0]
    if not isinstance(escolhida, str) or escolhida not in permitidas:
        return {
            "erro": "Ferramenta nao permitida para este agente.",
            "agente": agente_id,
            "ferramentas_disponiveis": list(permitidas),
        }
    ferramenta = ferramentas.get(escolhida)
    if ferramenta is None:
        return {
            "erro": f"A ferramenta {escolhida} nao esta disponivel no servidor.",
            "agente": agente_id,
            "ferramenta_esperada": escolhida,
        }

    parametros = dict(entrada)
    parametros.pop("ferramenta", None)
    if escolhida == "listar_agentes":
        parametros = {}
    try:
        resultado = ferramenta(**parametros)
    except TypeError as exc:
        return {
            "erro": "Parametros invalidos para a ferramenta nativa do agente.",
            "detalhe": str(exc),
            "ferramenta_esperada": escolhida,
        }
    except Exception as exc:
        return {
            "erro": "A execucao da ferramenta nativa falhou.",
            "detalhe": str(exc),
            "ferramenta_executada": escolhida,
        }

    sucesso = resultado.get("sucesso", True) if isinstance(resultado, dict) else True
    return {
        "agente": agente_id,
        "tipo_execucao": "ferramenta_nativa",
        "ferramenta_executada": escolhida,
        "resultado": resultado,
        "status": "concluido" if sucesso else "falhou",
        "fallback_tentado": False,
    }


def executar_agente(
    agente_id: str,
    entrada: dict[str, Any],
    ferramentas: dict[str, Callable[..., Any]],
) -> dict[str, Any]:
    """Executa a ferramenta escolhida do agente ou seu especialista Gemini."""
    if not isinstance(entrada, dict):
        return {"erro": "A entrada deve ser um objeto com os parametros da ferramenta."}

    if agente_id not in PROMPTS_ESPECIALISTAS and agente_id not in AGENTE_FERRAMENTAS_NATIVAS:
        return {"erro": "Agente invalido.", "agentes_disponiveis": [a["id"] for a in AGENTES]}

    ferramenta_solicitada = entrada.get("ferramenta")
    if agente_id in AGENTE_FERRAMENTAS_NATIVAS and (
        agente_id not in PROMPTS_ESPECIALISTAS or ferramenta_solicitada is not None
    ):
        return _executar_nativa(agente_id, entrada, ferramentas, ferramenta_solicitada)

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
        )
    except Exception as exc:
        return {"erro": "A execucao do agente IA falhou.", "detalhe": str(exc)}
    sucesso = resultado.get("sucesso", True) if isinstance(resultado, dict) else True
    return {
        "agente": agente_id,
        "tipo_execucao": "especialista_ia",
        "provedor_escolhido": "gemini",
        "resultado": resultado,
        "status": "concluido" if sucesso else "falhou",
        "fallback_tentado": False,
    }


def executar_agente_com_provedor(
    agente_id: str,
    provedor: str,
    entrada: dict[str, Any],
    ferramentas: dict[str, Callable[..., Any]],
) -> dict[str, Any]:
    """Roteia para o provedor escolhido ou ferramenta nativa, sem fallback."""
    if provedor not in PROVEDORES_POR_AGENTE:
        return {
            "erro": "Provedor invalido. Escolha gemini, openrouter, zai, kilo ou vaaya.",
            "provedores_disponiveis": list(PROVEDORES_POR_AGENTE),
        }
    if not isinstance(entrada, dict):
        return {"erro": "A entrada deve ser um objeto com os parametros da tarefa."}
    if agente_id not in PROMPTS_ESPECIALISTAS and agente_id not in AGENTE_FERRAMENTAS_NATIVAS:
        return {"erro": "Agente invalido.", "agentes_disponiveis": [a["id"] for a in AGENTES]}

    ferramenta_solicitada = entrada.get("ferramenta")
    if agente_id in AGENTE_FERRAMENTAS_NATIVAS and (
        agente_id not in PROMPTS_ESPECIALISTAS or ferramenta_solicitada is not None
    ):
        resultado = _executar_nativa(agente_id, entrada, ferramentas, ferramenta_solicitada)
        if "erro" in resultado:
            resultado["provedor_escolhido"] = provedor
            resultado["provedor_aplicado"] = False
            return resultado
        resultado.update({
            "provedor_escolhido": provedor,
            "provedor_aplicado": False,
            "motivo": "Esta rota usa uma ferramenta nativa, sem chamada de modelo de IA.",
        })
        return resultado

    tarefa = entrada.get("tarefa") or entrada.get("prompt") or entrada.get("consulta")
    if not isinstance(tarefa, str) or not tarefa.strip():
        return {"erro": "Informe 'tarefa', 'prompt' ou 'consulta' para o agente."}

    contexto = PROMPTS_ESPECIALISTAS[agente_id]
    try:
        if provedor == "gemini":
            ferramenta = ferramentas.get("consultar_gemini")
            if ferramenta is None:
                return {"erro": "A integracao Gemini nao esta disponivel."}
            resultado = ferramenta(prompt=tarefa.strip(), contexto=contexto)
        else:
            ferramenta = ferramentas.get("consultar_ia_gratuita")
            if ferramenta is None:
                return {"erro": "A integracao de provedores gratuitos nao esta disponivel."}
            resultado = ferramenta(provedor=provedor, prompt=tarefa.strip(), contexto=contexto)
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
