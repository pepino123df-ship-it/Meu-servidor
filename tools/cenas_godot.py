"""Geração de cenas 3D Godot e gravação no GitHub."""
import json
import os
import re
import urllib.error
import urllib.parse
import urllib.request

API = "https://api.github.com"
SUPPORTED = {
    "box": ("BoxMesh", "MeshInstance3D"),
    "sphere": ("SphereMesh", "MeshInstance3D"),
    "capsule": ("CapsuleMesh", "MeshInstance3D"),
    "cylinder": ("CylinderMesh", "MeshInstance3D"),
    "plane": ("PlaneMesh", "MeshInstance3D"),
    "luz_direcional": (None, "DirectionalLight3D"),
    "luz_omni": (None, "OmniLight3D"),
    "camera": (None, "Camera3D"),
}


def _request(url, method="GET", payload=None):
    token = os.getenv("GITHUB_TOKEN", "").strip()
    if not token:
        raise ValueError("Configure GITHUB_TOKEN no Render com permissão Contents: Read and write.")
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
        detail = exc.read(1200).decode("utf-8", "replace")
        raise ValueError(f"GitHub respondeu HTTP {exc.code}: {detail}") from exc


def _identifier(value, label):
    value = re.sub(r"[^A-Za-z0-9_]", "_", (value or "").strip())
    if not value:
        raise ValueError(f"{label} inválido.")
    if value[0].isdigit():
        value = "N_" + value
    return value


def _vector(value, default, label):
    if value is None:
        return default
    if not isinstance(value, (list, tuple)) or len(value) != 3:
        raise ValueError(f"{label} deve ter três números.")
    result = []
    for part in value:
        if isinstance(part, bool) or not isinstance(part, (int, float)):
            raise ValueError(f"{label} aceita somente números.")
        if abs(float(part)) > 100000:
            raise ValueError(f"{label} fora do limite.")
        result.append(round(float(part), 4))
    return result


def _fmt(vector):
    return "Vector3(" + ", ".join(f"{v:g}" for v in vector) + ")"


def _color(value):
    if value is None:
        return "Color(0.72, 0.78, 0.86, 1)"
    if not isinstance(value, (list, tuple)) or len(value) not in (3, 4):
        raise ValueError("cor deve ter 3 ou 4 componentes entre 0 e 1.")
    parts = list(value) + ([1] if len(value) == 3 else [])
    if any(isinstance(x, bool) or not isinstance(x, (int, float)) or not 0 <= x <= 1 for x in parts):
        raise ValueError("componentes da cor devem ficar entre 0 e 1.")
    return "Color(" + ", ".join(f"{float(x):g}" for x in parts) + ")"


def criar_cena_3d_godot(repositorio, projeto_path, nome_cena, descricao, objetos, branch="main"):
    """Gera um arquivo .tscn 3D com malhas primitivas, câmera e luzes e grava no GitHub."""
    if not re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+", repositorio or ""):
        raise ValueError("Repositório inválido. Use dono/repositorio.")
    project_path = (projeto_path or "").strip().strip("/")
    if not project_path or any(p in ("", ".", "..") for p in project_path.split("/")):
        raise ValueError("Caminho do projeto inválido.")
    if not isinstance(objetos, list) or len(objetos) > 80:
        raise ValueError("Envie uma lista com até 80 objetos.")
    scene_name = _identifier(nome_cena, "Nome da cena")
    lines = []
    resources = []
    nodes = []
    for index, item in enumerate(objetos):
        if not isinstance(item, dict):
            raise ValueError(f"Objeto {index + 1} precisa ser um objeto.")
        kind = str(item.get("tipo", "box")).lower()
        if kind not in SUPPORTED:
            raise ValueError(f"Tipo não suportado: {kind}. Tipos: {', '.join(SUPPORTED)}.")
        node_name = _identifier(item.get("nome", f"{kind}_{index + 1}"), "Nome do objeto")
        mesh_type, node_type = SUPPORTED[kind]
        pos = _vector(item.get("posicao"), [0, 0, 0], "posição")
        rot = _vector(item.get("rotacao"), [0, 0, 0], "rotação")
        scale = _vector(item.get("escala"), [1, 1, 1], "escala")
        if any(abs(x) < 0.0001 for x in scale):
            raise ValueError("Escala não pode conter zero.")
        parent = item.get("pai", ".")
        if parent != ".":
            parent = _identifier(parent, "Nó pai")
        node = [f'[node name="{node_name}" type="{node_type}" parent="{parent}"]',
                f'position = {_fmt(pos)}',
                f'rotation = {_fmt(rot)}',
                f'scale = {_fmt(scale)}']
        if mesh_type:
            mesh_id = f"Mesh_{index + 1}"
            resources.append(f'[sub_resource type="{mesh_type}" id="{mesh_id}"]')
            mesh_size = _vector(item.get("tamanho"), [1, 1, 1], "tamanho")
            if kind == "box":
                resources.append(f'size = {_fmt(mesh_size)}')
            elif kind in ("sphere", "capsule", "cylinder"):
                radius = float(item.get("raio", 0.5))
                if not 0.01 <= radius <= 1000:
                    raise ValueError("raio deve ficar entre 0.01 e 1000.")
                resources.append(f'radius = {radius:g}')
                if kind in ("capsule", "cylinder"):
                    height = float(item.get("altura", 2))
                    if not 0.02 <= height <= 2000:
                        raise ValueError("altura deve ficar entre 0.02 e 2000.")
                    resources.append(f'height = {height:g}')
            elif kind == "plane":
                resources.append(f'size = Vector2({mesh_size[0]:g}, {mesh_size[2]:g})')
            resources.append("")
            mat_id = f"Material_{index + 1}"
            resources.append(f'[sub_resource type="StandardMaterial3D" id="{mat_id}"]')
            resources.append(f'albedo_color = {_color(item.get("cor"))}')
            resources.append("")
            node.extend([f'mesh = SubResource("{mesh_id}")',
                         f'material_override = SubResource("{mat_id}")'])
        elif kind == "luz_direcional":
            node.append(f'light_color = {_color(item.get("cor", [1, 0.95, 0.82]))}')
            node.append(f'light_energy = {float(item.get("energia", 1.0)):g}')
            node.append("shadow_enabled = true")
        elif kind == "luz_omni":
            node.append(f'light_color = {_color(item.get("cor", [1, 1, 1]))}')
            node.append(f'light_energy = {float(item.get("energia", 1.0)):g}')
            node.append(f'omni_range = {float(item.get("alcance", 10)):g}')
        elif kind == "camera":
            node.append("current = true")
            node.append(f'fov = {float(item.get("fov", 75)):g}')
        nodes.extend(node + [""])
    if not any(isinstance(x, dict) and str(x.get("tipo", "")).lower() == "camera" for x in objetos):
        nodes.extend([
            '[node name="Camera3D" type="Camera3D" parent="."]',
            'position = Vector3(0, 4, 10)',
            'rotation = Vector3(-0.25, 0, 0)',
            'current = true',
            ''
        ])
    if not any(isinstance(x, dict) and str(x.get("tipo", "")).lower() == "luz_direcional" for x in objetos):
        nodes.extend([
            '[node name="LuzDirecional" type="DirectionalLight3D" parent="."]',
            'rotation = Vector3(-0.8, -0.5, 0)',
            'shadow_enabled = true',
            ''
        ])
    subresource_count = sum(1 for line in resources if line.startswith("[sub_resource "))
    header = [f'[gd_scene load_steps={1 + subresource_count} format=3]', '']
    root = [f'[node name="{scene_name}" type="Node3D"]', f'metadata/description = {json.dumps(str(descricao or "")[:500], ensure_ascii=False)}', '']
    content = "\n".join(header + resources + root + nodes).rstrip() + "\n"
    path = f"{project_path}/scenes/{scene_name}.tscn"
    url = f"{API}/repos/{repositorio}/contents/{urllib.parse.quote(path, safe='/')}"
    payload = {
        "message": f"Criar cena 3D Godot: {scene_name}",
        "content": __import__("base64").b64encode(content.encode("utf-8")).decode("ascii"),
        "branch": branch,
    }
    try:
        existing = _request(url)
        if existing.get("sha"):
            payload["sha"] = existing["sha"]
    except ValueError as exc:
        if "HTTP 404" not in str(exc):
            raise
    result = _request(url, "PUT", payload)
    return {
        "sucesso": True,
        "motor": "Godot 4",
        "cena": scene_name,
        "arquivo": path,
        "quantidade_objetos": len(objetos),
        "objetos_suportados": list(SUPPORTED),
        "commit": result.get("commit", {}).get("sha"),
        "url": f"https://github.com/{repositorio}/blob/{branch}/{path}",
        "observacao": "Cena gravada no repositório. Execute a validação Godot para confirmar a importação e ajuste recursos ou scripts conforme necessário."
    }
