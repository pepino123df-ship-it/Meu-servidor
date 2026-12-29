"""Ferramentas para planejar e gerar projetos nativos do GDevelop."""
import json
import re
import uuid


def gerar_projeto_gdevelop(nome_jogo: str, descricao: str, orientacao: str = "landscape", largura: int = 1280, altura: int = 720) -> dict:
    """Gera o JSON nativo de um projeto GDevelop com uma cena inicial vazia."""
    if not isinstance(nome_jogo, str) or not nome_jogo.strip():
        return {"erro": "Informe um nome para o jogo."}
    if not isinstance(descricao, str) or not descricao.strip():
        return {"erro": "Informe uma descricao para o jogo."}
    if orientacao not in ("landscape", "portrait"):
        return {"erro": "orientacao deve ser landscape ou portrait."}
    if not isinstance(largura, int) or not isinstance(altura, int) or not (320 <= largura <= 1920 and 320 <= altura <= 1920):
        return {"erro": "Largura e altura devem ser numeros inteiros entre 320 e 1920."}

    nome = nome_jogo.strip()
    slug = re.sub(r"[^a-z0-9]+", "-", nome.casefold()).strip("-") or "meu-jogo"
    cena = "CenaInicial"
    projeto = {
        "firstLayout": cena,
        "gdVersion": {"build": 99, "major": 4, "minor": 0, "revision": 0},
        "properties": {
            "adaptGameResolutionAtRuntime": True,
            "folderProject": False,
            "orientation": orientacao,
            "packageName": "com.example." + slug.replace("-", ""),
            "pixelsRounding": False,
            "projectUuid": str(uuid.uuid4()),
            "scaleMode": "linear",
            "sizeOnStartupMode": "adaptWidth" if orientacao == "landscape" else "adaptHeight",
            "templateSlug": "",
            "useExternalSourceFiles": False,
            "version": "1.0.0",
            "name": nome,
            "description": descricao.strip(),
            "author": "",
            "windowWidth": largura,
            "windowHeight": altura,
            "latestCompilationDirectory": "",
            "maxFPS": 60,
            "minFPS": 20,
            "verticalSync": False,
            "platformSpecificAssets": {},
            "loadingScreen": {
                "backgroundColor": 0,
                "backgroundFadeInDuration": 0.2,
                "backgroundImageResourceName": "",
                "gdevelopLogoStyle": "light",
                "logoAndProgressFadeInDuration": 0.2,
                "logoAndProgressLogoFadeInDelay": 0.2,
                "minDuration": 1.5,
                "progressBarColor": 16777215,
                "progressBarHeight": 20,
                "progressBarMaxWidth": 200,
                "progressBarMinWidth": 40,
                "progressBarWidthPercent": 30,
                "showGDevelopSplash": True,
                "showProgressBar": True
            },
            "watermark": {"placement": "bottom-left", "showWatermark": True},
            "authorIds": [],
            "authorUsernames": [],
            "categories": [],
            "playableDevices": ["keyboard", "mobile"],
            "extensionProperties": [],
            "platforms": [{"name": "GDevelop JS platform"}],
            "currentPlatform": "GDevelop JS platform"
        },
        "resources": {"resources": [], "resourceFolders": []},
        "objects": [],
        "objectsGroups": [],
        "variables": [],
        "layouts": [{
            "b": 32,
            "disableInputWhenNotFocused": True,
            "mangledName": cena,
            "name": cena,
            "r": 16,
            "standardSortMethod": True,
            "stopSoundsOnStartup": True,
            "title": "",
            "v": 64,
            "uiSettings": {
                "grid": True,
                "gridType": "rectangular",
                "gridWidth": 32,
                "gridHeight": 32,
                "gridOffsetX": 0,
                "gridOffsetY": 0,
                "gridColor": 10401023,
                "gridAlpha": 0.8,
                "snap": True,
                "zoomFactor": 1,
                "windowMask": False
            },
            "objectsGroups": [],
            "variables": [],
            "instances": [],
            "objects": [],
            "events": [],
            "layers": [{
                "ambientLightColorB": 32,
                "ambientLightColorG": 32,
                "ambientLightColorR": 32,
                "followBaseLayerCamera": False,
                "isLightingLayer": False,
                "name": "",
                "visibility": True,
                "cameras": [{
                    "defaultSize": True,
                    "defaultViewport": True,
                    "height": 0,
                    "viewportBottom": 1,
                    "viewportLeft": 0,
                    "viewportRight": 1,
                    "viewportTop": 0,
                    "width": 0
                }],
                "effects": []
            }],
            "behaviorsSharedData": []
        }],
        "externalEvents": [],
        "eventsFunctionsExtensions": [],
        "externalLayouts": [],
        "externalSourceFiles": []
    }
    conteudo = json.dumps(projeto, ensure_ascii=False, indent=2)
    return {
        "motor": "GDevelop",
        "nome_jogo": nome,
        "arquivo": slug + ".json",
        "formato": "Projeto GDevelop em JSON nativo",
        "conteudo_json": conteudo,
        "cenas": [cena],
        "observacao": "Projeto-base com uma cena vazia e sem recursos externos. Abra o arquivo JSON no GDevelop e adicione objetos, eventos e artes para construir a jogabilidade."
    }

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
