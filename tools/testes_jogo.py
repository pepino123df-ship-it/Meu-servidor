"""Disparo e consulta dos testes automatizados de projetos Godot via GitHub Actions."""
import json
import os
import re
import urllib.error
import urllib.parse
import urllib.request

API = "https://api.github.com"
WORKFLOW = ".github/workflows/testar-projeto-godot.yml"


def _call(url, method="GET", payload=None):
    token = os.getenv("GITHUB_TOKEN", "").strip()
    if not token:
        raise ValueError("Configure GITHUB_TOKEN no Render com permissões Actions: Read and write.")
    headers = {
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
        "User-Agent": "MCP-Universal-Jogos",
        "Authorization": f"Bearer {token}",
    }
    data = json.dumps(payload).encode("utf-8") if payload is not None else None
    if data is not None:
        headers["Content-Type"] = "application/json"
    req = urllib.request.Request(url, data=data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=45) as response:
            raw = response.read()
            return json.loads(raw.decode("utf-8")) if raw else {}
    except urllib.error.HTTPError as exc:
        raise ValueError(f"GitHub respondeu HTTP {exc.code}: {exc.read(1200).decode('utf-8', 'replace')}") from exc


def _repo(value):
    if not re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+", value or ""):
        raise ValueError("Repositório inválido. Use dono/repositorio.")
    return value


def executar_testes_jogo(repositorio, projeto_path, branch="main"):
    """Dispara importação, análise headless e execução curta do projeto Godot."""
    repo = _repo(repositorio)
    path = (projeto_path or "").strip().strip("/")
    if not path or any(p in ("", ".", "..") for p in path.split("/")):
        raise ValueError("Caminho do projeto inválido.")
    if not branch or len(branch) > 200:
        raise ValueError("Branch inválida.")
    url = f"{API}/repos/{repo}/actions/workflows/testar-projeto-godot.yml/dispatches"
    _call(url, "POST", {"ref": branch, "inputs": {"project_path": path}})
    return {
        "sucesso": True,
        "mensagem": "Testes solicitados. O GitHub Actions vai importar o projeto, verificar os recursos e executar a cena principal em modo headless.",
        "repositorio": repo,
        "projeto": path,
        "branch": branch,
        "workflow": WORKFLOW,
        "url_acoes": f"https://github.com/{repo}/actions/workflows/testar-projeto-godot.yml",
        "proximo_passo": "Use consultar_testes_jogo para acompanhar o resultado e os detalhes das etapas."
    }


def consultar_testes_jogo(repositorio, run_id):
    """Consulta o resultado e as etapas de uma execução de testes Godot."""
    repo = _repo(repositorio)
    run_id = int(run_id)
    if run_id <= 0:
        raise ValueError("ID de execução inválido.")
    base = f"{API}/repos/{repo}/actions/runs/{run_id}"
    run = _call(base)
    jobs = _call(base + "/jobs?per_page=50").get("jobs", [])
    artifacts = _call(base + "/artifacts?per_page=100").get("artifacts", [])
    return {
        "sucesso": True,
        "run_id": run_id,
        "status": run.get("status"),
        "resultado": run.get("conclusion"),
        "branch": run.get("head_branch"),
        "commit": run.get("head_sha"),
        "url": run.get("html_url"),
        "jobs": [{
            "nome": job.get("name"),
            "status": job.get("status"),
            "resultado": job.get("conclusion"),
            "etapas": [{
                "nome": step.get("name"),
                "status": step.get("status"),
                "resultado": step.get("conclusion")
            } for step in job.get("steps", [])]
        } for job in jobs],
        "artifacts": [{
            "id": a.get("id"),
            "nome": a.get("name"),
            "expira_em": a.get("expires_at")
        } for a in artifacts],
        "diagnostico": "Aprovado" if run.get("conclusion") == "success" else ("Em execução" if run.get("status") != "completed" else "Falhou; examine as etapas e o artefato de logs.")
    }
