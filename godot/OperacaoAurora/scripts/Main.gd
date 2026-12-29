extends Node3D

const PLAYER_SCRIPT = preload("res://scripts/Player.gd")
const ENEMY_SCRIPT = preload("res://scripts/Sentinel.gd")

var objective_complete := false
var hud: Label
var status_label: Label
var sentinel: CharacterBody3D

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
	var help := Label.new()
	help.position = Vector2(24, 660)
	help.add_theme_font_size_override("font_size", 15)
	help.text = "WASD: mover  |  Mouse: olhar  |  ESPACO: esquiva  |  CLIQUE: pulso EMP  |  E: interagir  |  ESC: soltar mouse"
	layer.add_child(help)

func _process(_delta: float) -> void:
	if objective_complete:
		status_label.text = "REPETIDOR DESATIVADO — ROTA PARA O ABRIGO LIBERADA!"
		return
	var player := get_node_or_null("RaviCosta")
	if player and player.global_position.distance_to(Vector3(0, 0, -25)) < 4.0:
		status_label.text = "Pressione E para desativar o repetidor."
	else:
		status_label.text = "Objetivo: alcance o repetidor azul. Sentinela NEXUS ativa."
	if Input.is_action_just_pressed("interact") and player and player.global_position.distance_to(Vector3(0, 0, -25)) < 4.0:
		objective_complete = true
