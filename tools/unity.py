"""Ferramentas de preparação de projetos Unity; não controlam um Editor remoto."""
import re


def _identificador(nome: str) -> str:
    if not isinstance(nome, str) or not nome.strip():
        raise ValueError("Informe o nome da classe.")
    partes = re.findall(r"[A-Za-z0-9]+", nome)
    if not partes:
        raise ValueError("O nome precisa conter letras ou números.")
    identificador = "".join(p[:1].upper() + p[1:] for p in partes)
    if identificador[0].isdigit():
        identificador = "Script" + identificador
    return identificador


def gerar_script_unity(nome_classe: str, descricao: str, incluir_update: bool = True) -> dict:
    """Gera uma estrutura inicial de script C# para Unity."""
    try:
        classe = _identificador(nome_classe)
    except ValueError as exc:
        return {"erro": str(exc)}
    if not isinstance(descricao, str) or not descricao.strip():
        return {"erro": "Informe a finalidade do script."}
    if not isinstance(incluir_update, bool):
        return {"erro": "incluir_update precisa ser verdadeiro ou falso."}

    update = (
        "\n    void Update()\n    {\n        // Atualize a lógica a cada quadro.\n    }\n"
        if incluir_update else ""
    )
    codigo = (
        "using UnityEngine;\n\n"
        f"/// <summary>\n/// {descricao.strip()}\n/// </summary>\n"
        f"public class {classe} : MonoBehaviour\n{{\n"
        "    void Start()\n    {\n        // Inicialização do componente.\n    }\n"
        f"{update}"
        "}\n"
    )
    return {
        "status": "gerado",
        "arquivo_sugerido": f"{classe}.cs",
        "classe": classe,
        "codigo_csharp": codigo,
        "observacao": "Estrutura inicial. Ainda precisa ser adicionada a um GameObject no Unity Editor."
    }


def planejar_cena_unity(nome_cena: str, objetivo: str, objetos: list[str]) -> dict:
    """Organiza uma proposta de hierarquia de cena Unity sem alterar um projeto."""
    if not isinstance(nome_cena, str) or not nome_cena.strip():
        return {"erro": "Informe o nome da cena."}
    if not isinstance(objetivo, str) or not objetivo.strip():
        return {"erro": "Informe o objetivo da cena."}
    if not isinstance(objetos, list) or not objetos:
        return {"erro": "Informe ao menos um objeto para a cena."}
    if any(not isinstance(item, str) or not item.strip() for item in objetos):
        return {"erro": "Cada objeto precisa ter um nome válido."}

    hierarquia = [{"game_object": "SceneRoot", "filhos": [
        {"game_object": item.strip(), "componentes_sugeridos": ["Transform"]}
        for item in objetos
    ]}]
    return {
        "status": "planejado",
        "cena": nome_cena.strip(),
        "objetivo": objetivo.strip(),
        "hierarquia": hierarquia,
        "observacao": "É uma especificação para montar no Unity Editor; esta ferramenta não cria a cena diretamente."
    }
