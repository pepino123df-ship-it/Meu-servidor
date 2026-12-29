import os
import uvicorn
from mcp.server.fastmcp import FastMCP
from mcp.server.transport_security import TransportSecuritySettings

from tools.personagens import criar_personagem as _personagem
from tools.inimigos import criar_inimigo as _inimigo
from tools.combate import criar_sistema_combate as _combate
from tools.missoes import criar_missao as _missao
from tools.eventos import criar_evento as _evento
from tools.dialogos import criar_dialogo as _dialogo
from tools.mundos import criar_mundo as _mundo
from tools.balanceamento import analisar_balanceamento as _balanceamento
from tools.agentes import listar_agentes as _listar_agentes, coordenar_tarefa as _coordenar_tarefa
from tools.orquestrador import executar_agente as _executar_agente
from tools.pesquisa import pesquisar_web as _pesquisar_web
from tools.memoria import salvar_memoria as _salvar_memoria, consultar_memoria as _consultar_memoria
from tools.unity import gerar_script_unity as _gerar_script_unity, planejar_cena_unity as _planejar_cena_unity

security = TransportSecuritySettings(
    allowed_hosts=[
        "meu-servidor-4.onrender.com",
        "meu-servidor-4.onrender.com:*"
    ]
)

mcp = FastMCP(
    "MCP Universal de Jogos",
    stateless_http=True,
    json_response=True,
    transport_security=security
)

@mcp.tool()
def listar_agentes() -> dict:
    """Lista os agentes especialistas registrados no MCP."""
    return _listar_agentes()


@mcp.tool()
def coordenar_tarefa(tarefa: str) -> dict:
    """Encaminha uma tarefa aos agentes especialistas e retorna um plano de execução."""
    return _coordenar_tarefa(tarefa)


@mcp.tool()
def executar_agente(agente_id: str, entrada: dict) -> dict:
    """Executa uma tarefa estruturada usando a ferramenta do agente escolhido."""
    ferramentas = {
        "criar_personagem": _personagem,
        "criar_inimigo": _inimigo,
        "criar_sistema_combate": _combate,
        "criar_missao": _missao,
        "criar_evento": _evento,
        "criar_dialogo": _dialogo,
        "criar_mundo": _mundo,
        "analisar_balanceamento": _balanceamento,
        "pesquisar_web": _pesquisar_web,
        "gerar_script_unity": _gerar_script_unity,
        "planejar_cena_unity": _planejar_cena_unity,
    }
    return _executar_agente(agente_id, entrada, ferramentas)


@mcp.tool()
def pesquisar_web(consulta: str, max_resultados: int = 5) -> dict:
    """Pesquisa páginas públicas na web e retorna títulos, links e resumos."""
    return _pesquisar_web(consulta, max_resultados)


@mcp.tool()
def salvar_memoria(projeto: str, agente: str, conteudo: str) -> dict:
    """Salva uma informação compartilhada vinculada a um projeto e agente."""
    return _salvar_memoria(projeto, agente, conteudo)


@mcp.tool()
def consultar_memoria(projeto: str, limite: int = 20) -> dict:
    """Consulta informações salvas na memória compartilhada de um projeto."""
    return _consultar_memoria(projeto, limite)


@mcp.tool()
def gerar_script_unity(nome_classe: str, descricao: str, incluir_update: bool = True) -> dict:
    """Gera uma estrutura inicial de script C# para Unity."""
    return _gerar_script_unity(nome_classe, descricao, incluir_update)


@mcp.tool()
def planejar_cena_unity(nome_cena: str, objetivo: str, objetos: list[str]) -> dict:
    """Planeja a hierarquia de uma cena Unity sem alterar o Editor."""
    return _planejar_cena_unity(nome_cena, objetivo, objetos)


@mcp.tool()
def criar_personagem(
    nome: str,
    genero: str,
    papel: str,
    personalidade: str = "Não definida",
    historia: str = "Ainda não definida",
    habilidades: list[str] | None = None,
    objetivo: str = "Não definido",
    defeito: str = "Não definido",
    relacoes: list[str] | None = None
) -> dict:
    """Cria uma ficha detalhada de personagem para qualquer gênero de jogo."""
    return _personagem(
        nome, genero, papel, personalidade, historia,
        habilidades, objetivo, defeito, relacoes
    )


@mcp.tool()
def criar_inimigo(
    nome: str,
    genero_jogo: str,
    tipo: str,
    nivel: int = 1,
    vida: float = 100,
    ataque: float = 10,
    defesa: float = 5,
    velocidade: float = 5,
    habilidades: list[str] | None = None,
    comportamento: str = "Ataca quando percebe o jogador",
    fraqueza: str = "Não definida",
    recompensa: str = "Não definida"
) -> dict:
    """Cria uma ficha completa de inimigo para jogos."""
    return _inimigo(
        nome, genero_jogo, tipo, nivel, vida, ataque, defesa,
        velocidade, habilidades, comportamento, fraqueza, recompensa
    )


@mcp.tool()
def criar_sistema_combate(
    genero_jogo: str,
    sistema: str,
    personagem: str,
    inimigo: str,
    habilidades: list[str] | None = None,
    regra_dano: str = "Dano causado = ataque do atacante menos defesa do alvo, com mínimo de 1.",
    regra_defesa: str = "A defesa reduz o dano recebido.",
    condicao_vitoria: str = "Derrotar o inimigo ou cumprir o objetivo da batalha.",
    condicao_derrota: str = "A vida do personagem chegar a zero ou falhar no objetivo."
) -> dict:
    """Configura combate por turnos, em tempo real ou híbrido."""
    return _combate(
        genero_jogo, sistema, personagem, inimigo, habilidades,
        regra_dano, regra_defesa, condicao_vitoria, condicao_derrota
    )

@mcp.tool()
def criar_missao(
    titulo: str,
    objetivo: str,
    dificuldade: str,
    recompensa: str,
    descricao: str = "Não definida",
    tipo_missao: str = "Principal",
    local: str = "Não definido",
    etapas: list[str] | None = None,
    objetivos_secundarios: list[str] | None = None,
    escolhas: list[str] | None = None,
    consequencias: list[str] | None = None,
    recompensas_especiais: list[str] | None = None,
    pre_requisitos: list[str] | None = None,
    nivel_recomendado: int = 1,
    duracao_estimada: str = "Não definida",
    npc_relacionado: str = "Não definido"
) -> dict:
    """Cria missões detalhadas com etapas, escolhas e consequências."""
    return _missao(
        titulo, objetivo, dificuldade, recompensa, descricao, tipo_missao,
        local, etapas, objetivos_secundarios, escolhas, consequencias,
        recompensas_especiais, pre_requisitos, nivel_recomendado,
        duracao_estimada, npc_relacionado
    )

@mcp.tool()
def criar_evento(titulo: str, descricao: str, tipo: str, impacto: str) -> dict:
    """Cria acontecimentos e eventos para jogos."""
    return _evento(titulo, descricao, tipo, impacto)

@mcp.tool()
def criar_dialogo(personagem: str, mensagem: str, emocao: str, contexto: str) -> dict:
    """Cria diálogos de personagens."""
    return _dialogo(personagem, mensagem, emocao, contexto)

@mcp.tool()
def criar_mundo(nome: str, genero: str, ambiente: str, descricao: str) -> dict:
    """Cria mundos e cenários para jogos."""
    return _mundo(nome, genero, ambiente, descricao)

@mcp.tool()
def analisar_balanceamento(atributos: dict[str, float]) -> dict:
    """Analisa atributos numéricos de elementos de jogos."""
    return _balanceamento(atributos)

if __name__ == "__main__":
    app = mcp.streamable_http_app()

    uvicorn.run(
        app,
        host="0.0.0.0",
        port=int(os.environ.get("PORT", 10000))
    )
