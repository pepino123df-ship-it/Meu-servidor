"""Fluxo eliminatorio de avaliacao de jogos: Tribunal, Coordenador-chefe e Galinha.

As notas sao geradas por uma rubrica automatizada de completude e planejamento.
Os tres membros do Tribunal sao perfis avaliadores do sistema, nao pessoas reais.
"""

from typing import Any


JURADOS = [
    {
        "id": "jurado_jogabilidade",
        "nome": "Jurado de Jogabilidade",
        "criterios": ["mecanicas", "controles", "loop_principal", "progressao", "condicao_vitoria"],
        "foco": "Diversao planejada, clareza das mecanicas e progressao.",
    },
    {
        "id": "jurado_direcao",
        "nome": "Jurado de Direcao Criativa",
        "criterios": ["premissa", "mundo", "personagens", "missoes", "direcao_arte", "audio"],
        "foco": "Identidade, ambientacao, narrativa e apresentacao.",
    },
    {
        "id": "jurado_tecnico",
        "nome": "Jurado Tecnico",
        "criterios": ["engine", "plataformas", "camera", "plano_desempenho", "acessibilidade", "escopo"],
        "foco": "Viabilidade tecnica, desempenho, acessibilidade e tamanho do projeto.",
    },
]

CRITERIOS_COORDENADOR = [
    "mecanicas", "controles", "loop_principal", "progressao", "condicao_vitoria",
    "premissa", "mundo", "personagens", "missoes", "direcao_arte", "audio",
    "engine", "plataformas", "camera", "plano_desempenho", "acessibilidade", "escopo",
]


def _texto_util(valor: Any) -> str:
    if isinstance(valor, (list, tuple)):
        return " ".join(str(item).strip() for item in valor if item is not None).strip()
    if valor is None:
        return ""
    return str(valor).strip()


def _pontuar_criterios(aspectos: dict, criterios: list[str]) -> dict:
    detalhes = {}
    pontos = 0.0
    for criterio in criterios:
        texto = _texto_util(aspectos.get(criterio))
        if not texto:
            nota = 0.0
            estado = "ausente"
        elif len(texto) < 40:
            nota = 1.2
            estado = "mencionado, precisa de detalhes"
        else:
            nota = 2.0
            estado = "descrito"
        pontos += nota
        detalhes[criterio] = {"estado": estado, "pontos": nota}
    nota_final = round((pontos / (len(criterios) * 2)) * 10, 1) if criterios else 0.0
    return {"nota": nota_final, "detalhes": detalhes}


def submeter_jogo_ao_conselho(
    nome: str,
    descricao: str,
    genero: str,
    aspectos: dict,
) -> dict:
    """Executa Tribunal por maioria, veto do Coordenador e entrega pelo Galinha."""
    if not all(isinstance(v, str) and v.strip() for v in (nome, descricao, genero)):
        return {"sucesso": False, "erro": "Informe nome, descricao e genero do jogo."}
    if not isinstance(aspectos, dict):
        return {"sucesso": False, "erro": "aspectos deve ser um objeto com os detalhes do jogo."}

    tribunal = []
    votos_favoraveis = 0
    for jurado in JURADOS:
        avaliacao = _pontuar_criterios(aspectos, jurado["criterios"])
        aprovado = avaliacao["nota"] >= 6.0
        votos_favoraveis += int(aprovado)
        tribunal.append({
            "jurado": jurado["nome"],
            "foco": jurado["foco"],
            "nota": avaliacao["nota"],
            "voto": "favoravel" if aprovado else "contra",
            "criterios": avaliacao["detalhes"],
        })

    tribunal_aprovado = votos_favoraveis >= 2
    resultado_tribunal = {
        "votos_favoraveis": votos_favoraveis,
        "votos_contrarios": 3 - votos_favoraveis,
        "decisao": "aprovado" if tribunal_aprovado else "reprovado",
        "avaliacoes": tribunal,
    }

    if not tribunal_aprovado:
        return {
            "sucesso": True,
            "status": "reprovado_no_tribunal",
            "jogo": {"nome": nome, "genero": genero, "descricao": descricao},
            "tribunal": resultado_tribunal,
            "coordenador_chefe": {"status": "nao_avaliado", "motivo": "O Tribunal reprovou por maioria."},
            "galinha": {"status": "bloqueado", "motivo": "O jogo nao passou pelo Tribunal."},
            "entrega_autorizada": False,
        }

    avaliacao_coordenador = _pontuar_criterios(aspectos, CRITERIOS_COORDENADOR)
    nota_coordenador = avaliacao_coordenador["nota"]
    faltantes = [
        chave for chave, detalhe in avaliacao_coordenador["detalhes"].items()
        if detalhe["estado"] == "ausente"
    ]
    # O Coordenador tem veto proprio: exige nota >= 7 e os fundamentos essenciais.
    essenciais = ["mecanicas", "controles", "loop_principal", "engine", "plataformas", "escopo"]
    essenciais_ausentes = [chave for chave in essenciais if chave in faltantes]
    coordenador_aprovado = nota_coordenador >= 7.0 and not essenciais_ausentes

    parecer = {
        "nota": nota_coordenador,
        "decisao": "aprovado" if coordenador_aprovado else "reprovado",
        "criterios_analisados": avaliacao_coordenador["detalhes"],
        "itens_a_completar": faltantes,
        "motivo": (
            "Aprovado: nota minima atingida e fundamentos essenciais presentes."
            if coordenador_aprovado else
            "Vetado: nota abaixo de 7,0 ou falta de fundamentos essenciais do projeto."
        ),
    }

    if not coordenador_aprovado:
        return {
            "sucesso": True,
            "status": "vetado_pelo_coordenador",
            "jogo": {"nome": nome, "genero": genero, "descricao": descricao},
            "tribunal": resultado_tribunal,
            "coordenador_chefe": parecer,
            "galinha": {"status": "bloqueado", "motivo": "O Coordenador-chefe vetou o projeto."},
            "entrega_autorizada": False,
        }

    return {
        "sucesso": True,
        "status": "aprovado_para_apresentacao",
        "jogo": {"nome": nome, "genero": genero, "descricao": descricao, "aspectos": aspectos},
        "tribunal": resultado_tribunal,
        "coordenador_chefe": parecer,
        "galinha": {
            "status": "apresentacao_autorizada",
            "responsabilidade": "Apresentar o jogo, explicar seus aspectos e resumir os pareceres anteriores.",
            "resumo": (
                f"O jogo {nome} foi aprovado pelo Tribunal por "
                f"{votos_favoraveis} votos a {3 - votos_favoraveis} e recebeu nota "
                f"{nota_coordenador}/10 do Coordenador-chefe."
            ),
        },
        "entrega_autorizada": True,
        "observacao": (
            "Avaliacao automatizada por rubrica de completude. Os jurados sao perfis "
            "de avaliacao do MCP; nao representam pessoas reais nem substituem testes "
            "de jogabilidade com usuarios."
        ),
    }
