extends Node3D

const PLAYER_SCRIPT = preload("res://scripts/Player.gd")
const ENEMY_SCRIPT = preload("res://scripts/Sentinel.gd")

var objective_complete := false
var hud: Label
var status_label: Label
var health_label: Label
var sentinel: CharacterBody3D
var contact_cooldown := 0.0
var mission_failed := false

func _ready() -> void:
	_build_world()
	_build_player()
	_build_sentinel()
	_build_hud()
	Input.mouse_mode = Input.MOUSE_MODE_CAPTURED

func _build_world() -> void:
	var world_env := WorldEnvironment.new()
	var env := Environment.new()
	env.background_mode = Environment.BG_COLOR
	env.background_color = Color(0.025, 0.045, 0.075)
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = Color(0.45, 0.58, 0.78)
	env.ambient_light_energy = 0.8
	world_env.environment = env
	add_child(world_env)
	var sun := DirectionalLight3D.new()
	sun.rotation_degrees = Vector3(-48, -25, 0)
	sun.light_energy = 1.2
	add_child(sun)
	_make_box("Piso", Vector3(0, -0.5, 0), Vector3(70, 1, 70), Color(0.12, 0.16, 0.2))
	for i in range(8):
		var x := -24.0 + float(i) * 7.0
		_make_box("Predio_%d" % i, Vector3(x, 5, -22), Vector3(5, 10 + float(i % 3) * 4, 5), Color(0.12, 0.2, 0.27))
		_make_box("Predio_lateral_%d" % i, Vector3(25, 4, -18 + float(i) * 6), Vector3(6, 8 + float(i % 2) * 5, 5), Color(0.1, 0.17, 0.23))
	_make_box("Repetidor", Vector3(0, 3, -25), Vector3(2, 6, 2), Color(0.1, 0.55, 0.75))
	_make_box("Plataforma_repetidor", Vector3(0, 0.15, -25), Vector3(7, 0.3, 7), Color(0.18, 0.28, 0.34))
	_build_city_details()

func _make_box(label: String, pos: Vector3, size: Vector3, color: Color) -> void:
	var body := StaticBody3D.new()
	body.name = label
	body.position = pos
	var mesh := MeshInstance3D.new()
	var box := BoxMesh.new()
	box.size = size
	mesh.mesh = box
	var mat := StandardMaterial3D.new()
	mat.albedo_color = color
	mesh.material_override = mat
	body.add_child(mesh)
	var shape := CollisionShape3D.new()
	var collision := BoxShape3D.new()
	collision.size = size
	shape.shape = collision
	body.add_child(shape)
	add_child(body)

func _build_player() -> void:
	var player := CharacterBody3D.new()
	player.name = "RaviCosta"
	player.position = Vector3(0, 1, 8)
	player.set_script(PLAYER_SCRIPT)
	add_child(player)

func _build_sentinel() -> void:
	sentinel = CharacterBody3D.new()
	sentinel.name = "SentinelaNEXUS"
	sentinel.position = Vector3(0, 1, -9)
	sentinel.set_script(ENEMY_SCRIPT)
	add_child(sentinel)

func _build_hud() -> void:
	var layer := CanvasLayer.new()
	add_child(layer)
	hud = Label.new()
	hud.position = Vector2(24, 20)
	hud.add_theme_font_size_override("font_size", 22)
	hud.text = "OPERACAO AURORA  |  DISTRITO AURORA"
	layer.add_child(hud)
	status_label = Label.new()
	status_label.position = Vector2(24, 58)
	status_label.add_theme_font_size_override("font_size", 17)
	status_label.text = "Objetivo: alcance o repetidor azul. Pressione E para desativar."
	layer.add_child(status_label)
	health_label = Label.new()
	health_label.position = Vector2(24, 88)
	health_label.add_theme_font_size_override("font_size", 17)
	health_label.text = "INTEGRIDADE: 100%"
	layer.add_child(health_label)
	var help := Label.new()
	help.position = Vector2(24, 660)
	help.add_theme_font_size_override("font_size", 15)
	help.text = "WASD: mover  |  Mouse: olhar  |  ESPACO: esquiva  |  CLIQUE: pulso EMP  |  E: interagir  |  ESC: soltar mouse"
	layer.add_child(help)

func _process(delta: float) -> void:
	contact_cooldown = maxf(0.0, contact_cooldown - delta)
	var player_node := get_node_or_null("RaviCosta")
	if player_node == null:
		return
	var current_health := int(player_node.get("health"))
	health_label.text = "INTEGRIDADE: %d%%" % current_health
	if current_health <= 0:
		mission_failed = true
		status_label.text = "RAVI FOI DESABILITADO — PRESSIONE R PARA REINICIAR."
		return
	if objective_complete:
		status_label.text = "OBJETIVO CONCLUIDO — ROTA PARA O ABRIGO LIBERADA!"
		return
	if sentinel and player_node.global_position.distance_to(sentinel.global_position) < 1.7 and contact_cooldown <= 0.0:
		player_node.set("health", maxi(0, current_health - 10))
		contact_cooldown = 1.0
		current_health = int(player_node.get("health"))
		health_label.text = "INTEGRIDADE: %d%%" % current_health
		if current_health <= 0:
			mission_failed = true
			status_label.text = "RAVI FOI DESABILITADO — PRESSIONE R PARA REINICIAR."
			return
	var near_repeater := player_node.global_position.distance_to(Vector3(0, 0, -25)) < 4.0
	if near_repeater:
		status_label.text = "PRESSIONE E PARA DESATIVAR O REPETIDOR."
	else:
		status_label.text = "OBJETIVO: ALCANCE O REPETIDOR AZUL. A SENTINELA ESTA ATIVA."
	if Input.is_action_just_pressed("interact") and near_repeater:
		objective_complete = true
		status_label.text = "OBJETIVO CONCLUIDO — ROTA PARA O ABRIGO LIBERADA!"

func _unhandled_input(event: InputEvent) -> void:
	if event is InputEventKey and event.pressed and not event.echo:
		if event.keycode == KEY_R and mission_failed:
			get_tree().reload_current_scene()

func _build_city_details() -> void:
	_make_box("Avenida_central", Vector3(0, 0.015, -5), Vector3(9, 0.04, 58), Color(0.08, 0.12, 0.16))
	for i in range(12):
		var z := -31.0 + float(i) * 5.0
		_make_box("Faixa_avenida_%02d" % i, Vector3(0, 0.05, z), Vector3(0.16, 0.025, 2.2), Color(0.25, 0.65, 0.75))
	var window_mat := StandardMaterial3D.new()
	window_mat.albedo_color = Color(0.12, 0.55, 0.72)
	window_mat.emission_enabled = true
	window_mat.emission = Color(0.04, 0.28, 0.42)
	window_mat.emission_energy_multiplier = 1.4
	for i in range(8):
		var x := -24.0 + float(i) * 7.0
		var floors := 3 + (i % 3)
		for floor_index in range(floors):
			for column in range(2):
				var wx := x - 1.25 + float(column) * 2.5
				var wy := 2.0 + float(floor_index) * 3.0
				_make_visual_box("Janela_%d_%d_%d" % [i, floor_index, column], Vector3(wx, wy, -19.42), Vector3(0.8, 1.15, 0.08), window_mat)
	for i in range(6):
		var z := -26.0 + float(i) * 9.0
		_make_box("Poste_%d" % i, Vector3(-6.2, 2.0, z), Vector3(0.16, 4.0, 0.16), Color(0.18, 0.25, 0.3))
		_make_box("Braco_poste_%d" % i, Vector3(-5.55, 3.85, z), Vector3(1.4, 0.12, 0.12), Color(0.18, 0.25, 0.3))
		var lamp := OmniLight3D.new()
		lamp.position = Vector3(-5.0, 3.7, z)
		lamp.light_color = Color(0.18, 0.72, 0.95)
		lamp.light_energy = 1.1
		lamp.omni_range = 8.0
		add_child(lamp)
	for i in range(4):
		var z := -2.0 - float(i) * 7.0
		_make_box("Barreira_%d" % i, Vector3(4.6, 0.65, z), Vector3(1.8, 1.3, 0.35), Color(0.72, 0.32, 0.1))
		_make_box("Faixa_barreira_%d" % i, Vector3(4.6, 0.67, z - 0.19), Vector3(1.2, 0.22, 0.04), Color(0.95, 0.72, 0.22))

func _make_visual_box(label: String, pos: Vector3, size: Vector3, material: Material) -> void:
	var mesh := MeshInstance3D.new()
	mesh.name = label
	var box := BoxMesh.new()
	box.size = size
	mesh.mesh = box
	mesh.material_override = material
	mesh.position = pos
	add_child(mesh)
