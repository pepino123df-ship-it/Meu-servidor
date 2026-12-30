extends Control

var etapa := 0
var titulo: Label
var texto: Label
var escolha_a: Button
var escolha_b: Button

func _ready() -> void:
	_build_ui()
	_mostrar_abertura()

func _build_ui() -> void:
	var fundo := ColorRect.new()
	fundo.color = Color("#101923")
	fundo.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	add_child(fundo)

	var painel := VBoxContainer.new()
	painel.set_anchors_preset(Control.PRESET_CENTER)
	painel.position = Vector2(-430, -230)
	painel.size = Vector2(860, 460)
	painel.add_theme_constant_override("separation", 24)
	add_child(painel)

	titulo = Label.new()
	titulo.text = "POUSADA BRANCA"
	titulo.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	titulo.add_theme_font_size_override("font_size", 38)
	painel.add_child(titulo)

	texto = Label.new()
	texto.custom_minimum_size = Vector2(820, 190)
	texto.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	texto.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	texto.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	texto.add_theme_font_size_override("font_size", 23)
	painel.add_child(texto)

	var aviso := Label.new()
	aviso.text = "Uma história de mistério e escolhas"
	aviso.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	aviso.add_theme_color_override("font_color", Color("#aab7c4"))
	painel.add_child(aviso)

	var botoes := HBoxContainer.new()
	botoes.alignment = BoxContainer.ALIGNMENT_CENTER
	botoes.add_theme_constant_override("separation", 20)
	painel.add_child(botoes)

	escolha_a = Button.new()
	escolha_a.custom_minimum_size = Vector2(300, 58)
	escolha_a.pressed.connect(_escolher_a)
	botoes.add_child(escolha_a)

	escolha_b = Button.new()
	escolha_b.custom_minimum_size = Vector2(300, 58)
	escolha_b.pressed.connect(_escolher_b)
	botoes.add_child(escolha_b)

func _mostrar_abertura() -> void:
	etapa = 0
	titulo.text = "POUSADA BRANCA"
	texto.text = "A névoa não bate na porta. Ela entra.\n\nNo fim de uma estrada esquecida, uma pousada aparece entre as árvores. A luz da recepção está acesa, embora o lugar pareça abandonado.\n\nUma placa range ao vento: HÁ VAGAS."
	escolha_a.text = "Entrar na pousada"
	escolha_b.text = "Continuar pela estrada"

func _escolher_a() -> void:
	if etapa == 0:
		etapa = 1
		texto.text = "A porta se abre antes que você toque nela. Atrás do balcão, um livro de hóspedes está aberto. A última linha foi escrita com seu nome.\n\nUma voz vem do corredor: “Estávamos esperando por você.”"
		escolha_a.text = "Perguntar quem está aí"
		escolha_b.text = "Examinar o livro"
	elif etapa == 1:
		texto.text = "“A pousada escolhe quem fica”, responde a voz. As lâmpadas piscam. No livro, a tinta começa a se mover sozinha."
		escolha_a.text = "Continuar"
		escolha_b.text = "Voltar ao início"
		etapa = 2
	else:
		_mostrar_abertura()

func _escolher_b() -> void:
	if etapa == 0:
		etapa = 1
		texto.text = "Você segue pela estrada. Depois de alguns minutos, a mesma placa surge à sua frente. A pousada está novamente ali — e agora há uma luz acesa no seu quarto do segundo andar."
		escolha_a.text = "Entrar na pousada"
		escolha_b.text = "Tentar outra vez"
	else:
		_mostrar_abertura()
