"""Transferencia de pastas entre projetos de jogos e GitHub."""
import base64
import io
import json
import os
import re
import urllib.error
import urllib.parse
import urllib.request
import zipfile

API = "https://api.github.com"
MAX_FILE = 8 * 1024 * 1024
MAX_TOTAL = 20 * 1024 * 1024


def _request(url: str, method: str = "GET", payload=None, token: str = ""):
    headers = {
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
        "User-Agent": "MCP-Universal-Jogos",
    }
    if token:
        headers["Authorization"] = f"Bearer {token}"
    data = None
    if payload is not None:
        headers["Content-Type"] = "application/json"
        data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(url, data=data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=40) as response:
            raw = response.read()
            return json.loads(raw.decode("utf-8")) if raw else {}
    except urllib.error.HTTPError as exc:
        detail = exc.read(1200).decode("utf-8", "replace")
        raise ValueError(f"GitHub respondeu HTTP {exc.code}: {detail}") from exc
    except urllib.error.URLError as exc:
        raise ValueError(f"Falha de conexão com GitHub: {exc.reason}") from exc


def _valid_repo(repo: str) -> str:
    if not re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+", repo or ""):
        raise ValueError("Repositório inválido. Use formato dono/repositorio.")
    return repo


def _valid_path(path: str) -> str:
    path = (path or "").strip().strip("/")
    parts = path.split("/") if path else []
    if not parts or any(p in ("", ".", "..") for p in parts):
        raise ValueError("Informe uma pasta válida dentro do repositório.")
    return "/".join(parts)


def enviar_pasta_para_jogo(
    repositorio: str,
    pasta_destino: str,
    arquivos: list[dict],
    branch: str = "main",
) -> dict:
    """Envia vários arquivos para uma pasta do repositório. Cada item usa caminho_relativo e conteudo_base64."""
    repo = _valid_repo(repositorio)
    folder = _valid_path(pasta_destino)
    token = os.getenv("GITHUB_TOKEN", "").strip()
    if not token:
        return {"sucesso": False, "erro": "Configure GITHUB_TOKEN no Render com permissão Contents: Read and write."}
    if not isinstance(arquivos, list) or not arquivos or len(arquivos) > 100:
        return {"sucesso": False, "erro": "Envie de 1 a 100 arquivos."}
    total = 0
    enviados = []
    for item in arquivos:
        if not isinstance(item, dict):
            return {"sucesso": False, "erro": "Formato de arquivo inválido."}
        relative = _valid_path(item.get("caminho_relativo", ""))
        encoded = item.get("conteudo_base64", "")
        if not isinstance(encoded, str) or not encoded:
            return {"sucesso": False, "erro": f"Conteúdo ausente em {relative}."}
        try:
            binary = base64.b64decode(encoded, validate=True)
        except Exception as exc:
            raise ValueError(f"Base64 inválido em {relative}.") from exc
        total += len(binary)
        if len(binary) > MAX_FILE or total > MAX_TOTAL:
            return {"sucesso": False, "erro": "Limite excedido: 8 MB por arquivo e 20 MB por envio."}
        target = f"{folder}/{relative}"
        url = f"{API}/repos/{repo}/contents/{urllib.parse.quote(target, safe='/')}"
        payload = {
            "message": f"Adicionar recurso do jogo: {target}",
            "content": base64.b64encode(binary).decode("ascii"),
            "branch": branch,
        }
        try:
            existing = _request(url, token=token)
            if isinstance(existing, dict) and existing.get("sha"):
                payload["sha"] = existing["sha"]
        except ValueError as exc:
            if "HTTP 404" not in str(exc):
                raise
        result = _request(url, method="PUT", payload=payload, token=token)
        enviados.append({"arquivo": target, "commit": result.get("commit", {}).get("sha")})
    return {"sucesso": True, "quantidade": len(enviados), "arquivos": enviados}


def baixar_pasta_do_jogo(
    repositorio: str,
    pasta: str,
    branch: str = "main",
) -> dict:
    """Compacta somente a pasta solicitada em ZIP e retorna o arquivo em base64."""
    repo = _valid_repo(repositorio)
    folder = _valid_path(pasta)
    token = os.getenv("GITHUB_TOKEN", "").strip()
    branch_encoded = urllib.parse.quote(branch, safe="")
    tree = _request(f"{API}/repos/{repo}/git/trees/{branch_encoded}?recursive=1", token=token)
    entries = tree.get("tree", [])
    prefix = folder + "/"
    selected = [entry for entry in entries if entry.get("type") == "blob" and entry.get("path", "").startswith(prefix)]
    if not selected:
        return {"sucesso": False, "erro": "A pasta não existe ou está vazia.", "pasta": folder}
    if len(selected) > 200:
        return {"sucesso": False, "erro": "A pasta contém mais de 200 arquivos. Divida o download em subpastas."}
    buffer = io.BytesIO()
    total = 0
    with zipfile.ZipFile(buffer, "w", zipfile.ZIP_DEFLATED) as archive:
        for entry in selected:
            path = entry["path"]
            raw_url = f"https://raw.githubusercontent.com/{repo}/{branch_encoded}/{urllib.parse.quote(path, safe='/')}"
            request = urllib.request.Request(raw_url, headers={"User-Agent": "MCP-Universal-Jogos"})
            with urllib.request.urlopen(request, timeout=40) as response:
                data = response.read(MAX_TOTAL + 1)
            total += len(data)
            if len(data) > MAX_FILE or total > MAX_TOTAL:
                return {"sucesso": False, "erro": "Limite excedido: 8 MB por arquivo e 20 MB no total."}
            archive.writestr(path[len(prefix):], data)
    return {
        "sucesso": True,
        "pasta": folder,
        "quantidade": len(selected),
        "nome_zip": folder.rsplit("/", 1)[-1] + ".zip",
        "tamanho_bytes": len(buffer.getvalue()),
        "conteudo_base64": base64.b64encode(buffer.getvalue()).decode("ascii"),
        "instrucao": "Decodifique conteudo_base64 para obter o arquivo ZIP.",
    }
