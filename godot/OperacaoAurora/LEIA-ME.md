# Operação Aurora — jogo base Godot 4

Protótipo jogável 3D de ação em terceira pessoa. Os personagens e o repetidor usam malhas 3D geométricas e materiais criados por código. Ainda não foram importados modelos 3D artísticos externos.

## Abrir
1. Instale Godot 4.x.
2. No Project Manager, importe esta pasta.
3. Abra o projeto e execute a cena principal com F6/F5 (F5).

## Controles
- WASD: movimentar Ravi.
- Mouse: controlar a câmera no PC.
- Celular: botões na tela para movimentação, esquiva, EMP e interação; arraste o lado direito da tela para girar a câmera.
- Espaço: esquiva.
- Clique esquerdo: pulso EMP; desativa temporariamente a Sentinela quando ela está próxima.
- E: desativar o repetidor quando estiver perto.
- Esc: liberar o cursor.
- R: reiniciar depois de Ravi perder toda a integridade.

## Objetivo da missão
Atravesse o Distrito Aurora, evite a Sentinela NEXUS ou use o pulso EMP para ganhar tempo e aproxime-se do repetidor azul. Pressione E para desativá-lo e concluir a missão.

## Sistemas incluídos
- Cenário urbano procedural com prédios, janelas luminosas, avenida, postes e barreiras.
- Ravi com câmera em terceira pessoa, movimentação, esquiva e integridade.
- Sentinela NEXUS com patrulha, detecção, perseguição e contato que reduz a integridade.
- Pulso EMP com recarga e desativação temporária da Sentinela.
- Objetivo de missão, HUD, estado de derrota e reinício.

## Limitações conhecidas
Esta é uma primeira base de jogo, não uma versão final. A arte é procedural e estilizada; ainda faltam animações completas, áudio, variedade de inimigos, níveis adicionais, menus, salvamento, modelos 3D artísticos externos e animações; testes de exportação para Android. O projeto ainda precisa ser aberto e executado no Godot 4 para validação de runtime.
