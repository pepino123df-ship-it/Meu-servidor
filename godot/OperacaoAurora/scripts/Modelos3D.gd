extends RefCounted

static func carregar_modelo(caminho_b64: String) -> Node3D:
	var arquivo := FileAccess.open(caminho_b64, FileAccess.READ)
	if arquivo == null:
		push_error("Nao foi possivel abrir o modelo: " + caminho_b64)
		return null
	var texto := arquivo.get_as_text().strip_edges()
	var compactado := Marshalls.base64_to_raw(texto)
	var glb := compactado.decompress_dynamic(50000, FileAccess.COMPRESSION_GZIP)
	if glb.is_empty():
		push_error("Falha ao descompactar o modelo 3D: " + caminho_b64)
		return null
	var documento := GLTFDocument.new()
	var estado := GLTFState.new()
	var erro := documento.append_from_buffer(glb, "", estado)
	if erro != OK:
		push_error("Falha ao importar o modelo 3D. Codigo: " + str(erro))
		return null
	return documento.generate_scene(estado) as Node3D
