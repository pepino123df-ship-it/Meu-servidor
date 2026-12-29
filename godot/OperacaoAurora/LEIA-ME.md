# Operação Aurora — jogo base Godot 4

Protótipo jogável 3D de ação em terceira pessoa. Ravi Costa e a Sentinela NEXUS usam modelos 3D procedurais articulados, construídos com malhas 3D e materiais no Godot. Os braços e as pernas recebem animação procedural durante o movimento. Não são modelos GLB externos nem animações esqueléticas.

## Abrir
1. Instale Godot 4.x.
2. No Project Manager, importe esta pasta.
3. Abra o projeto e execute a cena principal com F6/F5 (F5).

## Controles
- WASD: movimentar Ravi.
- Mouse: controlar a câmera no PC.
- Celular: direcional na tela, botões de esquiva, EMP e interação; arraste o lado direito da tela para olhar.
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
- Ravi com modelo 3D procedural estilizado, câmera em terceira pessoa, movimentação, esquiva e integridade.
- Sentinela NEXUS com modelo 3D procedural metálico, núcleo luminoso e membros articulados.
- Sentinela NEXUS com patrulha, detecção, perseguição e contato que reduz a integridade.
- Pulso EMP com recarga e desativação temporária da Sentinela.
- Objetivo de missão, HUD, estado de derrota e reinício.

## Limitações conhecidas
Esta é uma primeira base de jogo, não uma versão final. Os personagens são construídos com malhas e materiais do próprio Godot e recebem movimento procedural dos membros; não dependem de arquivos GLB externos. Ainda faltam animações esqueléticas, áudio, variedade de inimigos, níveis adicionais, menus, salvamento e testes de exportação para Android. O projeto precisa ser aberto e executado no Godot 4 para validação de runtime.
