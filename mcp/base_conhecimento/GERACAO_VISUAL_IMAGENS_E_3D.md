# Geração visual no MCP

O servidor oferece ferramentas para geração de imagens e modelos 3D.

## Provedores e credenciais

- Imagens: Google Gemini, usando a variável já existente `GEMINI_API_KEY`.
- Modelos 3D: Meshy API v2, usando `MESHY_API_KEY`.
- A chave Meshy é opcional para iniciar o servidor, mas obrigatória para gerar modelos 3D.
- Nunca coloque chaves no GitHub, em prompts ou em arquivos versionados.

Configure `MESHY_API_KEY` nas variáveis de ambiente do serviço de hospedagem e faça um novo deploy. O status pode ser consultado pela ferramenta `status_geracao_visual`.

## Ferramentas MCP

### `gerar_imagem(prompt)`

Gera uma imagem com o Gemini. A resposta inclui `mime_type` e `imagem_base64`; o cliente MCP pode decodificar o conteúdo e salvar como PNG ou no formato informado.

Modelo padrão: `gemini-3.1-flash-image`. Pode ser alterado pela variável `GEMINI_IMAGE_MODEL`.

### `gerar_modelo_3d(prompt, texturizado=true, formato="glb")`

Cria uma tarefa assíncrona Text-to-3D na Meshy. Formatos aceitos: GLB, OBJ, FBX, STL, USDZ e 3MF. A ferramenta retorna `task_id`; a geração não termina na mesma chamada.

Modelo padrão: `meshy-7.5`, alterável por `MESHY_3D_MODEL`. O modelo de textura padrão é `meshy-7`, alterável por `MESHY_TEXTURE_MODEL`.

### `consultar_tarefa_modelo_3d(task_id)`

Consulta o status, progresso e links de saída. Baixe os arquivos antes da expiração indicada pela Meshy.

### `status_geracao_visual()`

Informa se as credenciais estão configuradas, sem revelar seus valores.

## Agentes

- `geracao_imagens`: encaminha pedidos para gerar imagens.
- `modelagem_3d_ia`: inicia geração 3D. Para obter o arquivo depois, use `consultar_tarefa_modelo_3d` com o `task_id` retornado.

## Custos e limites

A geração de imagens está sujeita aos limites e preços do projeto Google usado pela chave Gemini. A geração 3D pode consumir créditos Meshy. Verifique o painel e os preços dos provedores antes de executar lotes.

## Verificação após deploy

1. Execute `status_geracao_visual`.
2. Confirme `gemini_imagens.configurada=true`.
3. Configure `MESHY_API_KEY` e confirme `meshy_modelos_3d.configurada=true`.
4. Teste primeiro uma imagem simples.
5. Teste um modelo 3D simples e consulte o `task_id` até o status final.

O repositório contém a integração, mas a execução real depende das credenciais e do deploy do servidor.
