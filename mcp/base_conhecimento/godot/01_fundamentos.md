# Godot — fundamentos

Versão-alvo: Godot 4.x. Confirme a versão do projeto antes de aplicar instruções; menus e APIs podem mudar.

## Criar um projeto
1. Abra o Project Manager e selecione New Project.
2. Informe nome e pasta.
3. Escolha o renderer conforme plataforma e visual.
4. Crie e abra o projeto.

## Cenas e nós
- Uma cena é uma composição reutilizável de nós.
- Cada cena possui um nó raiz.
- Use Node2D/Control para estruturas 2D e interfaces.
- Use Node3D/CharacterBody3D/Camera3D para estruturas 3D.
- Salve cenas com extensão .tscn.

## GDScript inicial
```gdscript
extends Node

func _ready() -> void:
    print("Projeto iniciado")
```

## Sinais
Sinais permitem que um nó avise outros sobre eventos. Prefira conexões explícitas e nomes claros.

## Entrada
Configure ações em Project > Project Settings > Input Map. Use nomes semânticos como mover_esquerda, pular e interagir.

## Recursos e exportação
Importe imagens, sons, fontes e modelos para a pasta do projeto. Instale os templates de exportação da mesma versão do editor e teste a build na plataforma-alvo.

## Checklist
- [ ] Cena principal definida.
- [ ] Sem erros no painel Output/Debugger.
- [ ] Caminhos dos recursos válidos.
- [ ] Projeto reabre corretamente.
- [ ] Build testada no dispositivo-alvo.

Documentação oficial: https://docs.godotengine.org/en/stable/
