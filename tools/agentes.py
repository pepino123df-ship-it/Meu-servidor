"""Catalogo de 30 agentes especializados para o MCP de jogos."""

AGENTES = [
    {"id": "coordenador", "nome": "Coordenador-chefe", "area": "Distribuicao e planejamento", "descricao": "Analisa pedidos, distribui tarefas e consolida resultados.", "ferramentas": ["coordenar_tarefa", "listar_agentes"]},
    {"id": "pesquisa", "nome": "Pesquisa geral", "area": "Referencias e investigacao", "descricao": "Organiza pesquisas e verifica referencias.", "ferramentas": ["pesquisar_web"]},
    {"id": "personagens", "nome": "Personagens", "area": "Personagens e relacoes", "descricao": "Planeja fichas, personalidades, objetivos e relacoes.", "ferramentas": ["criar_personagem"]},
    {"id": "inimigos", "nome": "Inimigos", "area": "Criaturas e adversarios", "descricao": "Planeja inimigos, atributos e comportamentos.", "ferramentas": ["criar_inimigo"]},
    {"id": "combate", "nome": "Combate", "area": "Regras e batalhas", "descricao": "Planeja dano, defesa e condicoes de vitoria.", "ferramentas": ["criar_sistema_combate"]},
    {"id": "missoes", "nome": "Missoes", "area": "Objetivos e progressao", "descricao": "Cria missoes, etapas, escolhas e consequencias.", "ferramentas": ["criar_missao"]},
    {"id": "narrativa", "nome": "Narrativa", "area": "Historia e dialogos", "descricao": "Desenvolve historias, acontecimentos e dialogos.", "ferramentas": ["criar_evento", "criar_dialogo"]},
    {"id": "mundos", "nome": "Mundos", "area": "Cenarios e ambientacao", "descricao": "Planeja mundos, regioes e ambientes.", "ferramentas": ["criar_mundo"]},
    {"id": "unity", "nome": "Especialista Unity", "area": "Unity e C#", "descricao": "Prepara scripts e cenas para Unity.", "ferramentas": ["gerar_script_unity", "planejar_cena_unity"]},
    {"id": "gdevelop", "nome": "Especialista GDevelop", "area": "Jogos 2D e mobile", "descricao": "Planeja projetos, cenas e eventos GDevelop.", "ferramentas": ["gerar_projeto_gdevelop", "planejar_projeto_gdevelop", "planejar_eventos_gdevelop"]},
    {"id": "godot", "nome": "Especialista Godot", "area": "Godot 2D e 3D", "descricao": "Planeja projetos e cenas Godot.", "ferramentas": ["planejar_projeto_godot", "planejar_cena_godot", "gerar_projeto_godot"]},
    {"id": "balanceamento", "nome": "Balanceamento", "area": "Consistencia e equilibrio", "descricao": "Analisa atributos e equilibrio de jogo.", "ferramentas": ["analisar_balanceamento"]},
    {"id": "pesquisa_apis", "nome": "Pesquisa de APIs", "area": "APIs e integracoes", "descricao": "Compara APIs, documentacao, limites, custos e facilidade de integracao.", "ferramentas": ["consultar_gemini"]},
    {"id": "pesquisa_ia", "nome": "Pesquisa de IA", "area": "Modelos de inteligencia artificial", "descricao": "Compara modelos de IA, visao, audio, texto e geracao.", "ferramentas": ["consultar_gemini"]},
    {"id": "pesquisa_engines", "nome": "Pesquisa de engines", "area": "Motores de jogos", "descricao": "Investiga engines, plugins e compatibilidade de plataformas.", "ferramentas": ["consultar_gemini"]},
    {"id": "pesquisa_assets", "nome": "Pesquisa de assets", "area": "Modelos e recursos visuais", "descricao": "Encontra bibliotecas de modelos 2D/3D, texturas e licencas.", "ferramentas": ["consultar_gemini", "pesquisar_assets_polyhaven"]},
    {"id": "nomad_sculpt", "nome": "Especialista Nomad Sculpt", "area": "Escultura e modelagem 3D mobile", "descricao": "Ensina escultura digital, retopologia, UV, pintura, exportacao e preparacao de modelos para Blender e Godot.", "ferramentas": ["consultar_gemini"]},
    {"id": "geracao_imagens", "nome": "Geracao de imagens", "area": "Arte 2D e conceitos visuais", "descricao": "Gera imagens de personagens, cenarios e objetos quando o provedor estiver disponivel.", "ferramentas": ["gerar_imagem"]},\n    {"id": "referencias_visuais", "nome": "Pesquisa de referencias visuais", "area": "Biblioteca de imagens para jogos", "descricao": "Pesquisa imagens de referencia gratuitas de personagens, cenarios, objetos, estilos e concept art, informando licencas e atribuicao.", "ferramentas": ["pesquisar_imagens_referencia"]},
    {"id": "modelagem_3d_ia", "nome": "Geracao de modelos 3D", "area": "Modelos 3D para jogos", "descricao": "Gera modelos 3D texturizados e consulta o processamento e os arquivos de saida.", "ferramentas": ["gerar_modelo_3d", "consultar_tarefa_modelo_3d"]},
    {"id": "pesquisa_audio", "nome": "Pesquisa de audio", "area": "Som e musica", "descricao": "Investiga APIs, bibliotecas e formatos de audio para jogos.", "ferramentas": ["consultar_gemini"]},
    {"id": "programacao", "nome": "Programacao", "area": "Codigo e arquitetura", "descricao": "Analisa codigo, propoe implementacoes e explica solucoes.", "ferramentas": ["consultar_gemini"]},
    {"id": "arquitetura", "nome": "Arquitetura de jogos", "area": "Estrutura de projetos", "descricao": "Desenha sistemas, modulos e organizacao de projetos.", "ferramentas": ["consultar_gemini"]},
    {"id": "mapas", "nome": "Mapas e terrenos", "area": "Mapas e geografia de jogo", "descricao": "Planeja mapas, terrenos, biomas e navegacao.", "ferramentas": ["consultar_gemini"]},
    {"id": "fases", "nome": "Criacao de fases", "area": "Level design", "descricao": "Desenha fases, desafios, ritmo e progressao.", "ferramentas": ["consultar_gemini"]},
    {"id": "interfaces", "nome": "Interfaces e HUD", "area": "UX e interface", "descricao": "Planeja menus, HUD, inventarios e acessibilidade visual.", "ferramentas": ["consultar_gemini"]},
    {"id": "animacao", "nome": "Animacao", "area": "Animacao 2D e 3D", "descricao": "Planeja estados, transicoes, rigs e animacoes.", "ferramentas": ["consultar_gemini"]},
    {"id": "fisica", "nome": "Fisica de jogos", "area": "Movimento e simulacao", "descricao": "Planeja movimento, colisao, gravidade e interacoes fisicas.", "ferramentas": ["consultar_gemini"]},
    {"id": "multiplayer", "nome": "Multiplayer", "area": "Jogos online", "descricao": "Planeja salas, sincronizacao, latencia e arquitetura multiplayer.", "ferramentas": ["consultar_gemini"]},
    {"id": "salvamento", "nome": "Salvamento e dados", "area": "Persistencia de progresso", "descricao": "Planeja saves, checkpoints, perfis e sincronizacao de dados.", "ferramentas": ["consultar_gemini"]},
    {"id": "testes", "nome": "Testes e qualidade", "area": "QA e validacao", "descricao": "Cria planos de teste e identifica casos de erro.", "ferramentas": ["consultar_gemini"]},
    {"id": "desempenho", "nome": "Desempenho", "area": "Otimizacao", "descricao": "Analisa gargalos e sugere otimizacoes de CPU, GPU e memoria.", "ferramentas": ["consultar_gemini"]},
    {"id": "acessibilidade", "nome": "Acessibilidade", "area": "Acessibilidade em jogos", "descricao": "Avalia legibilidade, controles, legendas e opcoes inclusivas.", "ferramentas": ["consultar_gemini"]},
    {"id": "publicacao", "nome": "Publicacao", "area": "Preparacao e distribuicao", "descricao": "Planeja builds, requisitos e preparacao para lojas e Web.", "ferramentas": ["consultar_gemini"]},
]

PROMPTS_ESPECIALISTAS = {
    "pesquisa_apis": "Voce e especialista em pesquisa de APIs para desenvolvimento de jogos. Compare documentacao oficial, recursos, autenticacao, limites, custos e riscos. Nao invente dados; indique o que precisa ser verificado.",
    "pesquisa_ia": "Voce e pesquisador de modelos e APIs de inteligencia artificial para jogos. Compare capacidades, precos conhecidos, limites e privacidade; sinalize dados que podem mudar.",
    "pesquisa_engines": "Voce e especialista em engines e plugins de jogos. Compare compatibilidade, exportacao, requisitos e curva de aprendizado.",
    "pesquisa_assets": "Voce e pesquisador de bibliotecas de assets 2D/3D. Verifique formatos, licencas, atribuicao e uso comercial.",
    "nomad_sculpt": "Voce e especialista em Nomad Sculpt para criacao de modelos 3D em dispositivos moveis. Oriente passo a passo sobre interface, brushes, simetria, voxel remesh, multiresolucao, mascaras, polygroups, retopologia quando disponivel, UV, pintura, materiais, iluminacao, cameras e exportacao. Ao preparar modelos para jogos, considere escala, topologia, quantidade de poligonos, normais, UVs, texturas, rigging e formatos de intercambio com Blender e Godot. Diferencie recursos confirmados de recursos que dependem da versao do aplicativo; nao invente nomes de botoes. Pergunte a versao/plataforma quando isso mudar os passos. Priorize documentacao oficial e testes reproduziveis.",
    "pesquisa_audio": "Voce e especialista em APIs e bibliotecas de audio para jogos. Compare efeitos, voz, musica, licencas e limites.",
    "programacao": "Voce e engenheiro de software para jogos. Analise requisitos e proponha codigo seguro, claro e compativel.",
    "arquitetura": "Voce e arquiteto de software para jogos. Proponha modulos, fluxo de dados e estrutura que possa crescer.",
    "mapas": "Voce e designer de mapas e terrenos. Planeje biomas, navegacao, pontos de interesse e orientacao do jogador.",
    "fases": "Voce e level designer. Planeje objetivos, ritmo, desafios, checkpoints e progressao.",
    "interfaces": "Voce e designer de UX/UI para jogos. Planeje menus, HUD, feedback, controles e acessibilidade.",
    "animacao": "Voce e especialista em animacao de jogos. Planeje estados, transicoes, ciclos e requisitos tecnicos.",
    "fisica": "Voce e especialista em fisica de jogos. Explique movimento, colisao, gravidade e parametros de forma segura.",
    "multiplayer": "Voce e arquiteto multiplayer. Planeje salas, sincronizacao, autoridade do servidor e tratamento de latencia.",
    "salvamento": "Voce e especialista em persistencia de jogos. Planeje saves, checkpoints, versionamento e recuperacao de dados.",
    "testes": "Voce e engenheiro de qualidade de jogos. Monte casos de teste, criterios de aceite e verificacoes reproduziveis.",
    "desempenho": "Voce e especialista em desempenho de jogos. Identifique gargalos provaveis e proponha medicao e otimizacao.",
    "acessibilidade": "Voce e consultor de acessibilidade em jogos. Avalie controles, contraste, legendas, leitura e opcoes inclusivas.",
    "publicacao": "Voce e especialista em preparar jogos para distribuicao. Planeje builds, requisitos tecnicos, metadados e checklist de publicacao."
}

REGRAS = [
    (("personagem", "heroi", "protagonista", "npc"), "personagens"),
    (("inimigo", "monstro", "criatura", "chefe", "boss"), "inimigos"),
    (("combate", "batalha", "luta", "dano", "defesa"), "combate"),
    (("missao", "objetivo", "recompensa", "quest"), "missoes"),
    (("dialogo", "fala", "conversa", "historia", "roteiro"), "narrativa"),
    (("evento", "acontecimento"), "narrativa"),
    (("mundo", "cenario", "ambiente", "regiao"), "mundos"),
    (("unity", "unity editor", "c#", "csharp", "gameobject"), "unity"),
    (("gdevelop",), "gdevelop"),
    (("godot",), "godot"),
    (("balanceamento", "equilibrio", "atributos", "estatisticas"), "balanceamento"),
    (("api", "integracao"), "pesquisa_apis"),
    (("inteligencia artificial", "modelo de ia", "gemini", "openai"), "pesquisa_ia"),
    (("engine", "motor de jogo"), "pesquisa_engines"),
    (("nomad sculpt", "nomad", "escultura digital"), "nomad_sculpt"),
    (("referencia visual", "imagem de referencia", "referencias de imagem", "concept art", "concept-art"), "referencias_visuais"),\n    (("imagem", "imagens", "arte visual", "pixel art", "personagem visual", "cenario visual"), "geracao_imagens"),\n    (("asset", "modelo 3d", "textura"), "pesquisa_assets"),
    (("audio", "som", "musica", "efeito sonoro"), "pesquisa_audio"),
    (("codigo", "programar", "script", "bug"), "programacao"),
    (("arquitetura", "estrutura do projeto"), "arquitetura"),
    (("mapa", "terreno", "bioma"), "mapas"),
    (("fase", "level design", "fase do jogo"), "fases"),
    (("interface", "hud", "menu"), "interfaces"),
    (("animacao", "animar"), "animacao"),
    (("fisica", "colisao", "gravidade"), "fisica"),
    (("multiplayer", "online", "servidor de jogo"), "multiplayer"),
    (("salvar progresso", "save", "checkpoint"), "salvamento"),
    (("teste", "qualidade", "qa"), "testes"),
    (("desempenho", "otimizacao", "fps"), "desempenho"),
    (("acessibilidade", "legenda", "contraste"), "acessibilidade"),
    (("publicar", "publicacao", "exportar jogo", "build"), "publicacao"),
]

def listar_agentes() -> dict:
    """Retorna o catalogo de agentes especialistas disponiveis."""
    return {
        "total": len(AGENTES),
        "agentes": AGENTES,
        "observacao": "Agentes de texto, pesquisa e producao visual usam ferramentas dedicadas; provedores externos podem exigir chaves e creditos."
    }


def coordenar_tarefa(tarefa: str) -> dict:
    """Identifica agentes adequados e sugere ferramentas para uma tarefa."""
    if not isinstance(tarefa, str) or not tarefa.strip():
        return {"erro": "Informe uma tarefa para o coordenador."}
    texto = tarefa.casefold()
    ids = []
    for palavras, agente_id in REGRAS:
        if any(palavra in texto for palavra in palavras) and agente_id not in ids:
            ids.append(agente_id)
    if not ids:
        ids = ["coordenador"]
    selecionados = [agente for agente in AGENTES if agente["id"] in ids]
    ferramentas = []
    for agente in selecionados:
        for ferramenta in agente["ferramentas"]:
            if ferramenta not in ferramentas:
                ferramentas.append(ferramenta)
    return {
        "tarefa": tarefa.strip(),
        "agentes_designados": selecionados,
        "ferramentas_recomendadas": ferramentas,
        "plano": [f"{agente['nome']}: {agente['descricao']}" for agente in selecionados],
        "status": "planejado",
        "observacao": "O coordenador sugere o encaminhamento; a execucao de cada ferramenta deve ser solicitada."
    }
