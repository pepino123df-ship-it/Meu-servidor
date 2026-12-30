# Operação Aurora — Godot 4

Jogo 3D de ação e exploração em terceira pessoa. A versão atual usa personagens montados por geometria procedural no próprio Godot: Ravi é um operador espacial adulto com traje pressurizado, capacete, visor, placas de proteção, mochila técnica e botas; NEXUS é uma unidade robótica pesada com placas metálicas, sensores luminosos, núcleo de energia e membros articulados.

## Abrir o projeto
1. Instale Godot 4.x.
2. No Project Manager, importe especificamente esta pasta `godot/OperacaoAurora`.
3. Abra o projeto e execute com F5.

## Controles
- WASD: movimentar Ravi.
- Mouse: controlar a câmera no PC.
- Espaço: esquiva.
- Clique esquerdo: pulso EMP; desativa temporariamente NEXUS quando está próximo.
- E: interagir com o repetidor quando estiver perto.
- Esc: liberar o cursor.
- R: reiniciar depois de perder toda a integridade.
- Celular: use os botões na tela para movimentar, esquivar, usar EMP e interagir; arraste o lado direito para controlar a câmera.

## Objetivo
Atravesse o Distrito Aurora, evite a Sentinela NEXUS ou use o pulso EMP para ganhar tempo. Alcance o repetidor azul e pressione E para concluir a missão.

## O que está incluído
- Personagens 3D procedurais com silhuetas adultas e mecânicas, materiais metálicos e detalhes de equipamento.
- Animação procedural de braços, pernas e corpo durante o movimento.
- NEXUS com patrulha, detecção, perseguição e efeito visual de EMP.
- Telas de missão concluída e falha, com opção de reiniciar ou sair.
- Cenário urbano sci-fi com prédios, janelas luminosas, avenida, postes e barreiras.
- Iluminação, atmosfera e interface tática redesenhadas.
- Controles para PC e celular, HUD de missão, integridade, derrota e reinício.

## Estado e limitações
Esta é uma versão de desenvolvimento. Os personagens são construídos por código com malhas primitivas refinadas; não são modelos humanos hiper-realistas nem possuem animação esquelética capturada. O projeto ainda precisa de validação dentro do Godot 4, além de áudio, menus, salvamento, fases adicionais e testes de exportação para Android. Foi adicionado um workflow do GitHub Actions para importar o projeto e executar a cena em modo headless a cada alteração. A validação ainda precisa concluir com sucesso no GitHub; não foi possível executar o Godot localmente neste ambiente.
