# Expansao do MCP: pesquisa visual e especialistas Godot

Este documento define a especializacao desejada para os agentes de apoio a criacao de jogos. Ele complementa os agentes ja registrados; nao substitui nem remove nenhum agente existente.

## Grupo A — pesquisa visual (10 especialidades)

Todos os agentes deste grupo devem:
- pesquisar referencias visuais de diferentes fontes publicas;
- preferir assets com licenca clara e permissao de uso;
- registrar titulo, autor/criador, URL da pagina original, URL do arquivo quando permitido, licenca, atribuicao exigida, data de consulta e categoria;
- separar arquivos baixados de links de referencia;
- nao copiar screenshots, artes, personagens ou materiais protegidos de jogos comerciais sem autorizacao;
- sinalizar licenca desconhecida e nao recomendar uso em producao ate verificar os direitos;
- evitar duplicatas e nomes de arquivo ambiguos.

### V01 — Referencias de jogos 1D
Pesquisar jogos e experiencias com movimento em um unico eixo, interfaces lineares, mecanicas de faixa unica e representacoes minimalistas. Explicar quando a referencia e apenas conceitual, pois "1D" nao e uma categoria visual padronizada.

### V02 — Referencias de jogos 2D
Pesquisar pixel art, vetorial, desenho 2D, sprites, tilesets, plataformas, top-down, metroidvania e side-scroller.

### V03 — Referencias de jogos 3D
Pesquisar ambientes, modelos, materiais, iluminacao, camera, estilos low-poly, realistas e estilizados. Usar Poly Haven quando houver modelos, texturas ou HDRIs adequados e verificar a licenca de cada asset.

### V04 — Personagens
Pesquisar referencias autorizadas de protagonistas, NPCs, silhuetas, roupas, anatomia estilizada, paletas e folhas de modelo.

### V05 — Viloes e inimigos
Pesquisar referencias autorizadas de antagonistas, criaturas, monstros, chefes, silhuetas e variacoes de design. Registrar o contexto visual sem reproduzir arte protegida.

### V06 — Ambientes naturais
Pesquisar florestas, montanhas, cavernas, desertos, rios, oceanos, biomas, vegetacao e paisagens.

### V07 — Ambientes urbanos e interiores
Pesquisar cidades, ruas, casas, edificios, lojas, fabricas, ruinas e interiores.

### V08 — Objetos, props e itens
Pesquisar mobiliario, ferramentas, veiculos, colecionaveis, equipamentos ficticios e objetos de ambientacao.

### V09 — Interfaces e HUD
Pesquisar menus, inventarios, mapas, barras de estado, icones, tipografia, acessibilidade e layouts para telas pequenas.

### V10 — Estilos e generos
Pesquisar referencias por genero e direcao de arte: terror, aventura, RPG, fantasia, ficcao cientifica, simulacao, corrida, estrategia, puzzle e outros.

## Grupo B — especialistas Godot (3 agentes independentes)

### G01 — Godot: fundamentos
Produzir guias para iniciantes sobre instalacao, editor, projetos, cenas, nos, sinais, recursos, entrada, importacao e exportacao. Explicar cada etapa e indicar a versao do Godot usada.

### G02 — Godot: desenvolvimento 2D e 3D
Produzir instrucoes praticas sobre GDScript, personagens, camera, fisica, colisao, animacao, UI, audio, cenas, shaders basicos e controles para PC e Android. Incluir exemplos pequenos e testaveis.

### G03 — Godot: sistemas avancados e qualidade
Produzir guias sobre arquitetura, estados, recursos, navegacao, IA de NPCs, multiplayer, salvamento, desempenho, profiling, testes, depuracao e exportacao. Explicar riscos de compatibilidade entre versoes.


## Grupo C — especialista em modelagem 3D mobile

### N01 — Nomad Sculpt: escultura e preparação para jogos
Orientar escultura digital de personagens, criaturas, props e elementos de cenário no Nomad Sculpt. Cobrir bloqueio de formas, brushes, simetria, remesh, subdivisão, pintura, materiais, iluminação e exportação. Preparar o fluxo de validação no Blender e importação no Godot, incluindo topologia, UVs, texturas, escala, normais e rigging quando necessário. Adaptar instruções à versão e ao dispositivo, sem inventar nomes de ferramentas ou prometer compatibilidade não testada. Guia: `nomad_sculpt/GUIA_FLUXO_PARA_JOGOS.md`.

## Organizacao sugerida no repositorio

```text
mcp/
  base_conhecimento/
    AGENTES_VISUAIS_E_GODOT.md
    godot/
      01_fundamentos.md
      02_desenvolvimento_2d_3d.md
      03_avancado_testes.md
    imagens/
      1d/
      2d/
      3d/
      personagens/
      viloes_inimigos/
      ambientes_naturais/
      ambientes_urbanos/
      objetos_itens/
      interfaces_hud/
      estilos_generos/
    catalogos/
      assets.csv
      fontes_e_licencas.md
```

## Registro minimo de cada asset

Campos recomendados: `id`, `categoria`, `titulo`, `criador`, `pagina_origem`, `arquivo_ou_preview`, `licenca`, `atribuicao`, `uso_permitido`, `data_consulta`, `tags`.

Nao adicionar um arquivo binario ao repositorio antes de verificar os direitos de redistribuicao. Quando nao houver permissao para armazenar a imagem, guardar somente metadados e o link da fonte.

## Fluxo de trabalho

1. O coordenador recebe o pedido e escolhe os especialistas relevantes.
2. Os agentes visuais pesquisam, verificam licencas e catalogam referencias.
3. Os especialistas Godot consultam documentacao oficial da versao-alvo e escrevem guias reproduziveis.
4. O agente de qualidade verifica links, atribuicoes, duplicatas e compatibilidade.
5. Os resultados aprovados sao publicados no repositorio e ficam disponiveis para consulta das IAs.

## Limite de integracao atual

Este documento e a especificacao dos 13 papeis. A ferramenta MCP atualmente exposta permite listar, coordenar e executar os agentes existentes, pesquisar na web e consultar Poly Haven, mas nao expoe uma operacao de cadastro de novos agentes nem uma operacao de upload de arquivos binarios. Portanto, a criacao dos 13 registros executaveis e a coleta automatica de imagens exigem ampliar o servidor MCP com essas operacoes. Nao considerar os papeis como agentes ativos ate que aparecam na listagem do MCP.


## Progresso de implementação — 29/12/2026

Foram publicados no repositório os primeiros materiais de conhecimento:
- `godot/01_fundamentos.md`
- `godot/02_desenvolvimento_2d_3d.md`
- `godot/03_avancado_testes.md`
- `catalogos/fontes_e_licencas.md`
- `catalogos/assets.csv`

O agente `pesquisa_assets` executou uma primeira pesquisa de fontes e critérios de licença. O agente-chefe também foi consultado e recomendou envolver os especialistas Godot e Interfaces/HUD.

### Estado real das integrações
- O MCP continua listando 30 agentes. Os 13 papéis deste documento ainda não foram registrados como agentes executáveis.
- A ferramenta de execução existente não aceita criar registros novos; ela executa agentes já cadastrados.
- Há pesquisa Poly Haven e consulta web, mas não foi localizada uma ferramenta de busca geral de imagens com retorno de arquivos binários.
- A integração GitHub disponível permite criar/atualizar arquivos de texto; a ferramenta consultada não oferece upload de imagens binárias.
- Uma tentativa de gerar o manual completo via Gemini falhou temporariamente com erro 503. Os três guias publicados são uma base inicial, não documentação completa.

### Próximas tarefas técnicas
1. Implementar no servidor MCP operações administrativas para cadastrar/editar agentes sem apagar os atuais.
2. Implementar busca de imagens/assets com fonte, licença e metadados estruturados.
3. Implementar download controlado e upload binário ao GitHub, respeitando licença e limites de tamanho.
4. Criar validação automática de duplicatas, licenças, links e arquivos.
5. Só então ativar os 10 agentes visuais e os 3 especialistas Godot e confirmar o total pela ferramenta listar_agentes.

### Atualização — especialista Nomad Sculpt
- Criado o guia `nomad_sculpt/GUIA_FLUXO_PARA_JOGOS.md`.
- Adicionado o agente `nomad_sculpt` ao catálogo de agentes no código-fonte `tools/agentes.py`, com prompt especializado e regra de encaminhamento.
- O registro só aparecerá na ferramenta MCP ativa depois que a nova versão do servidor for implantada e validada. A confirmação deve ser feita com `listar_agentes`; não declarar o agente ativo antes disso.
