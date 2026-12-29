"""Memória compartilhada simples; caminho configurável por variável de ambiente."""
import os
import sqlite3
from datetime import datetime, timezone

DB_PATH = os.environ.get("MCP_MEMORY_DB", "/tmp/mcp_memoria.sqlite3")


def _conectar():
    conn = sqlite3.connect(DB_PATH, timeout=10)
    conn.execute("""CREATE TABLE IF NOT EXISTS memorias (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        projeto TEXT NOT NULL,
        agente TEXT NOT NULL,
        conteudo TEXT NOT NULL,
        criado_em TEXT NOT NULL
    )""")
    return conn


def salvar_memoria(projeto: str, agente: str, conteudo: str) -> dict:
    if not all(isinstance(v, str) and v.strip() for v in (projeto, agente, conteudo)):
        return {"erro": "Projeto, agente e conteúdo são obrigatórios."}
    with _conectar() as conn:
        cur = conn.execute(
            "INSERT INTO memorias (projeto, agente, conteudo, criado_em) VALUES (?, ?, ?, ?)",
            (projeto.strip(), agente.strip(), conteudo.strip(), datetime.now(timezone.utc).isoformat())
        )
        return {"status": "salvo", "id": cur.lastrowid, "projeto": projeto.strip()}


def consultar_memoria(projeto: str, limite: int = 20) -> dict:
    if not isinstance(projeto, str) or not projeto.strip():
        return {"erro": "Informe o nome do projeto."}
    if not isinstance(limite, int) or not 1 <= limite <= 100:
        return {"erro": "limite deve estar entre 1 e 100."}
    with _conectar() as conn:
        rows = conn.execute(
            "SELECT id, agente, conteudo, criado_em FROM memorias WHERE projeto = ? ORDER BY id DESC LIMIT ?",
            (projeto.strip(), limite)
        ).fetchall()
    return {"projeto": projeto.strip(), "total": len(rows), "memorias": [
        {"id": r[0], "agente": r[1], "conteudo": r[2], "criado_em": r[3]} for r in rows
    ], "observacao": "No Render sem disco persistente, os dados podem ser perdidos em reinicializações ou novas implantações."}
