# Controle de builds pelo MCP

O MCP Universal de Jogos agora possui ferramentas para controlar compilações pelo GitHub Actions.

## Configuração no Render

No serviço `meu-servidor-4`, configure a variável `GITHUB_TOKEN` com um token do GitHub que tenha acesso ao repositório e as permissões:

- **Actions: Read and write** — iniciar, consultar, cancelar execuções e baixar artefatos.
- **Contents: Read and write** — necessário para as ferramentas existentes de envio de arquivos ao projeto.

Não compartilhe o token nas chamadas das ferramentas. Ele é lido somente da variável de ambiente do servidor.

## Ferramentas MCP

| Ferramenta | Função |
|---|---|
| `iniciar_build` | Dispara um workflow no branch informado. |
| `listar_builds` | Lista execuções recentes, status, resultado e links. |
| `consultar_build` | Consulta a execução, jobs e etapas para localizar falhas. |
| `listar_artifacts_build` | Lista os artefatos gerados por uma execução. |
| `baixar_artifact_build` | Baixa o artefato ZIP em Base64. Limite de 40 MB. |
| `cancelar_build` | Solicita o cancelamento de uma execução em andamento. |

## Exemplo: Operação Aurora

Repositório: `pepino123df-ship-it/Meu-servidor`

Workflow: `.github/workflows/build-operacao-aurora.yml`

1. Chame `iniciar_build` com o repositório e o workflow.
2. Chame `listar_builds` para encontrar a execução iniciada.
3. Use `consultar_build` com o ID da execução até o status ficar `completed`.
4. Se o resultado for `success`, chame `listar_artifacts_build`.
5. Use `baixar_artifact_build` com o ID do artefato. Decodifique o campo `conteudo_base64` para recuperar o ZIP.

A build atualmente configurada para Operação Aurora exporta **Linux x86_64**. Essas ferramentas controlam o GitHub Actions; elas não adicionam por si só suporte a Android ou Web. Os artefatos do workflow atual expiram após 14 dias.
