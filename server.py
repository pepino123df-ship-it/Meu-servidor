
import os
import uvicorn
from mcp.server.fastmcp import FastMCP
from mcp.server.transport_security import TransportSecuritySettings

security = TransportSecuritySettings(
    allowed_hosts=[
        "meu-servidor-4.onrender.com",
        "meu-servidor-4.onrender.com:*"
    ]
)

mcp = FastMCP(
    "Meu Primeiro MCP",
    stateless_http=True,
    json_response=True,
    transport_security=security
)

@mcp.tool()
def saudacao(nome: str) -> str:
    """Retorna uma saudação para o usuário."""
    return f"Olá, {nome}! Meu servidor MCP está funcionando."

if __name__ == "__main__":
    app = mcp.streamable_http_app()

    uvicorn.run(
        app,
        host="0.0.0.0",
        port=int(os.environ.get("PORT", 10000))
    )
