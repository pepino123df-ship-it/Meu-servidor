"""Controle de builds do GitHub Actions para projetos de jogos."""
import base64
import json
import os
import re
import urllib.error
import urllib.parse
import urllib.request

API = "https://api.github.com"
MAX_DOWNLOAD = 40 * 1024 * 1024


def _token():
    value = os.getenv("GITHUB_TOKEN", "").strip()
    if not value:
        raise ValueError("Configure GITHUB_TOKEN no Render com permissões Actions: Read and write.")
    return value


def _repo(value):
    if not re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+", value or ""):
        raise ValueError("Repositório inválido. Use dono/repositorio.")
    return value


def _workflow(value):
    value = (value or "").strip()
    if not value or ".." in value or not re.fullmatch(r"[A-Za-z0-9_./-]+\.ya?ml", value):
        raise ValueError("Informe o arquivo YAML do workflow, por exemplo .github/workflows/build-operacao-aurora.yml.")
    return value


def _request(url, method="GET", payload=None, binary=False):
    headers = {
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
        "User-Agent": "MCP-Universal-Jogos",
        "Authorization": f"Bearer {_token()}",
    }
    data = json.dumps(payload).encode("utf-8") if payload is not None else None
    if data is not None:
        headers["Content-Type"] = "application/json"
    req = urllib.request.Request(url, data=data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=60) as response:
            raw = response.read(MAX_DOWNLOAD + 1 if binary else 5 * 1024 * 1024)
            if binary:
                if len(raw) > MAX_DOWNLOAD:
                    raise ValueError("O artefato excede o limite de download de 40 MB.")
                return raw
            return json.loads(raw.decode("utf-8")) if raw else {}
    except urllib.error.HTTPError as exc:
        detail = exc.read(1500).decode("utf-8", "replace")
        raise ValueError(f"GitHub respondeu HTTP {exc.code}: {detail}") from exc
    except urllib.error.URLError as exc:
        raise ValueError(f"Falha de conexão com GitHub: {exc.reason}") from exc


def iniciar_build(repositorio, workflow_file=".github/workflows/build-operacao-aurora.yml", branch="main"):
    """Dispara um workflow de compilação no GitHub Actions."""
    repo = _repo(repositorio)
    workflow = _workflow(workflow_file)
    if not branch or len(branch) > 200:
        raise ValueError("Branch inválida.")
    url = f"{API}/repos/{repo}/actions/workflows/{urllib.parse.quote(workflow, safe='/')}/dispatches"
    _request(url, method="POST", payload={"ref": branch})
    return {
        "sucesso": True,
        "mensagem": "Build solicitada ao GitHub Actions. A execução pode levar alguns instantes para aparecer na lista.",
        "repositorio": repo,
        "workflow": workflow,
        "branch": branch,
        "url_acoes": f"https://github.com/{repo}/actions",
        "proximo_passo": "Use listar_builds para localizar a execução e consultar_build para acompanhar o resultado.",
    }


def listar_builds(repositorio, workflow_file=".github/workflows/build-operacao-aurora.yml", branch="", limite=10):
    """Lista execuções recentes de um workflow, com status e links."""
    repo = _repo(repositorio)
    workflow = _workflow(workflow_file)
    limite = max(1, min(int(limite), 30))
    query = {"per_page": limite}
    if branch:
        query["branch"] = branch
    url = f"{API}/repos/{repo}/actions/workflows/{urllib.parse.quote(workflow, safe='/')}/runs?{urllib.parse.urlencode(query)}"
    data = _request(url)
    runs = [{
        "id": item.get("id"),
        "numero": item.get("run_number"),
        "nome": item.get("name"),
        "status": item.get("status"),
        "resultado": item.get("conclusion"),
        "branch": item.get("head_branch"),
        "commit": item.get("head_sha"),
        "criado_em": item.get("created_at"),
        "atualizado_em": item.get("updated_at"),
        "url": item.get("html_url"),
        "artifacts_url": item.get("artifacts_url"),
    } for item in data.get("workflow_runs", [])]
    return {"sucesso": True, "quantidade": len(runs), "execucoes": runs}


def consultar_build(repositorio, run_id):
    """Consulta status, conclusão e jobs de uma execução."""
    repo = _repo(repositorio)
    run_id = int(run_id)
    if run_id <= 0:
        raise ValueError("ID da execução inválido.")
    base = f"{API}/repos/{repo}/actions/runs/{run_id}"
    run = _request(base)
    jobs_data = _request(base + "/jobs?per_page=50")
    jobs = [{
        "nome": job.get("name"),
        "status": job.get("status"),
        "resultado": job.get("conclusion"),
        "inicio": job.get("started_at"),
        "fim": job.get("completed_at"),
        "url": job.get("html_url"),
        "etapas": [{
            "nome": step.get("name"),
            "status": step.get("status"),
            "resultado": step.get("conclusion"),
        } for step in job.get("steps", [])],
    } for job in jobs_data.get("jobs", [])]
    return {
        "sucesso": True,
        "id": run.get("id"),
        "nome": run.get("name"),
        "status": run.get("status"),
        "resultado": run.get("conclusion"),
        "branch": run.get("head_branch"),
        "commit": run.get("head_sha"),
        "criado_em": run.get("created_at"),
        "inicio": run.get("run_started_at"),
        "fim": run.get("updated_at") if run.get("status") == "completed" else None,
        "url": run.get("html_url"),
        "jobs": jobs,
        "mensagem": "Em andamento." if run.get("status") != "completed" else ("Build concluída com sucesso." if run.get("conclusion") == "success" else "Build terminou sem sucesso; consulte as etapas dos jobs."),
    }


def listar_artifacts_build(repositorio, run_id):
    """Lista os arquivos gerados por uma execução concluída."""
    repo = _repo(repositorio)
    run_id = int(run_id)
    if run_id <= 0:
        raise ValueError("ID da execução inválido.")
    data = _request(f"{API}/repos/{repo}/actions/runs/{run_id}/artifacts?per_page=100")
    items = [{
        "id": item.get("id"),
        "nome": item.get("name"),
        "tamanho_bytes": item.get("size_in_bytes"),
        "expirado": item.get("expired"),
        "expira_em": item.get("expires_at"),
    } for item in data.get("artifacts", [])]
    return {"sucesso": True, "run_id": run_id, "quantidade": len(items), "artefatos": items}


def baixar_artifact_build(repositorio, artifact_id):
    """Baixa um artefato do Actions e retorna o ZIP em base64."""
    repo = _repo(repositorio)
    artifact_id = int(artifact_id)
    if artifact_id <= 0:
        raise ValueError("ID do artefato inválido.")
    url = f"{API}/repos/{repo}/actions/artifacts/{artifact_id}/zip"
    content = _request(url, binary=True)
    return {
        "sucesso": True,
        "artifact_id": artifact_id,
        "nome_arquivo": f"artifact-{artifact_id}.zip",
        "tamanho_bytes": len(content),
        "conteudo_base64": base64.b64encode(content).decode("ascii"),
        "instrucao": "Decodifique conteudo_base64 para obter o ZIP do artefato.",
    }


def cancelar_build(repositorio, run_id):
    """Cancela uma execução que ainda esteja em andamento."""
    repo = _repo(repositorio)
    run_id = int(run_id)
    if run_id <= 0:
        raise ValueError("ID da execução inválido.")
    _request(f"{API}/repos/{repo}/actions/runs/{run_id}/cancel", method="POST")
    return {"sucesso": True, "run_id": run_id, "mensagem": "Solicitação de cancelamento enviada."}
