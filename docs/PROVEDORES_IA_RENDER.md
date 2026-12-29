# Provedores alternativos de IA no Render

O servidor agora reconhece as variaveis abaixo e disponibiliza a ferramenta MCP
`status_provedores_ia`, que verifica se a configuracao esta preenchida sem
mostrar valores secretos.

## Variaveis por provedor

Configure apenas os provedores que pretende testar. Nao coloque chaves neste
repositorio nem em arquivos versionados.

| Provedor | Variaveis no Render |
|---|---|
| Groq | `GROQ_API_KEY`, `GROQ_MODEL`; opcional `GROQ_BASE_URL` |
| OpenRouter | `OPENROUTER_API_KEY`, `OPENROUTER_MODEL`; opcional `OPENROUTER_BASE_URL` |
| Cloudflare Workers AI | `CLOUDFLARE_API_TOKEN`, `CLOUDFLARE_ACCOUNT_ID`, `CLOUDFLARE_MODEL`; opcional `CLOUDFLARE_BASE_URL` |
| NVIDIA NIM | `NVIDIA_API_KEY`, `NVIDIA_MODEL`; opcional `NVIDIA_BASE_URL` |
| Cohere | `COHERE_API_KEY`, `COHERE_MODEL`; opcional `COHERE_BASE_URL` |
| Z.AI | `ZAI_API_KEY`, `ZAI_MODEL`; opcional `ZAI_BASE_URL` |
| SambaNova | `SAMBANOVA_API_KEY`, `SAMBANOVA_MODEL`; opcional `SAMBANOVA_BASE_URL` |
| Kilo Gateway | `KILO_API_KEY`, `KILO_MODEL`, `KILO_BASE_URL` |
| OVHcloud AI Endpoints | `OVHCLOUD_API_KEY`, `OVHCLOUD_MODEL`, `OVHCLOUD_BASE_URL` |
| Vaaya | `VAAYA_API_KEY`, `VAAYA_MODEL`, `VAAYA_BASE_URL` |

## URLs padrão

- Groq: `https://api.groq.com/openai/v1`
- OpenRouter: `https://openrouter.ai/api/v1`
- NVIDIA NIM: `https://integrate.api.nvidia.com/v1`
- Z.AI: `https://api.z.ai/api/paas/v4`
- SambaNova: `https://api.sambanova.ai/v1`
- Cohere: `https://api.cohere.com/v2`

Cloudflare, Kilo, OVHcloud e Vaaya devem usar a URL de endpoint indicada na
conta/documentacao do provedor. Para qualquer provedor, pode-se definir a
variavel `*_BASE_URL` para substituir a URL padrão.

## Importante: estado desta entrega

Esta alteração adiciona o cadastro das variaveis e a ferramenta de diagnostico
`status_provedores_ia`. Ela **nao** valida chaves com os provedores, nao mede
cotas/saldo e ainda **nao redireciona a execucao dos agentes** para essas APIs.
Os formatos de chamada e nomes dos modelos precisam ser confirmados por conta
e provedor antes de ativar o roteamento. Nenhuma chave deve ser enviada pelo chat
ou adicionada ao GitHub.
