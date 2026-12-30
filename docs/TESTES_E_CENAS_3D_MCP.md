# Testes automáticos e construtor de cenas 3D Godot

## Testador automático

Workflow: `.github/workflows/testar-projeto-godot.yml`

Ferramentas MCP:
- `executar_testes_jogo(repositorio, projeto_path, branch)`: dispara a validação no GitHub Actions.
- `consultar_testes_jogo(repositorio, run_id)`: consulta status, resultado, jobs, etapas e artefatos.

O workflow instala Godot 4.3, verifica se o caminho contém `project.godot`, importa os recursos em modo headless e executa a cena principal por 120 frames. Os logs são guardados como artefato por 14 dias, inclusive quando uma etapa falha.

Exemplo:
- repositório: `pepino123df-ship-it/Meu-servidor`
- projeto: `godot/OperacaoAurora`

O resultado `success` confirma que essas verificações automatizadas passaram; não substitui testes manuais de jogabilidade, controles, áudio ou desempenho em dispositivos reais.

## Construtor de cenas 3D

Ferramenta MCP:
- `criar_cena_3d_godot(repositorio, projeto_path, nome_cena, descricao, objetos, branch)`

Gera e grava um arquivo `.tscn` na pasta `scenes/` do projeto.

Tipos de objeto:
- `box`, `sphere`, `capsule`, `cylinder`, `plane`
- `luz_direcional`, `luz_omni`, `camera`

Cada objeto pode receber `nome`, `posicao`, `rotacao`, `escala`, `cor`, `pai`. Malhas também aceitam `tamanho`; esfera, cápsula e cilindro aceitam `raio`; cápsula e cilindro aceitam `altura`. Câmeras aceitam `fov`; luzes aceitam `energia`, e luz omni aceita `alcance`.

Posições são vetores XYZ; rotações são em radianos; cores são componentes RGB/RGBA entre 0 e 1. O construtor aceita até 80 objetos e cria câmera e luz direcional padrão quando não forem fornecidas.

Exemplo de lista `objetos`:
```json
[
  {"nome":"Chao","tipo":"plane","posicao":[0,0,0],"tamanho":[30,1,30],"cor":[0.18,0.22,0.28]},
  {"nome":"BlocoCentral","tipo":"box","posicao":[0,1,0],"tamanho":[2,2,2],"cor":[0.2,0.6,0.9]},
  {"nome":"Luz","tipo":"luz_direcional","rotacao":[-0.8,-0.5,0],"energia":1.2}
]
```

A cena é gravada diretamente no GitHub. Rode `executar_testes_jogo` depois de criá-la para verificar a importação. O construtor cria nós e malhas primitivas; não gera sozinho modelos artísticos, animações, scripts de gameplay ou colisões complexas.
