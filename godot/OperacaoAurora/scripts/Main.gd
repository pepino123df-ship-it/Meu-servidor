extends Node3D

const PLAYER_SCRIPT = preload("res://scripts/Player.gd")
const ENEMY_SCRIPT = preload("res://scripts/Sentinel.gd")

var objective_complete := false
var hud: Label
var status_label: Label
var health_label: Label
var objective_distance_label: Label
var threat_label: Label
var sentinel: CharacterBody3D
var contact_cooldown := 0.0
var mission_failed := false
var end_overlay: ColorRect
var end_title: Label
var end_description: Label
var end_screen_shown := false
var data_cores: Array[Node3D] = []
var cores_collected := 0

func _ready() -> void:
	_build_world()
	_build_player()
	_build_sentinel()
	_build_hud()
	Input.mouse_mode = Input.MOUSE_MODE_CAPTURED

func _build_world() -> void:
	var world_env := WorldEnvironment.new()
	var env := Environment.new()
	var sky := Sky.new()
	var sky_material := ProceduralSkyMaterial.new()
	sky_material.sky_top_color = Color(0.018, 0.055, 0.105)
	sky_material.sky_horizon_color = Color(0.16, 0.29, 0.38)
	sky_material.ground_bottom_color = Color(0.012, 0.02, 0.035)
	sky_material.ground_horizon_color = Color(0.07, 0.12, 0.17)
	sky_material.sun_angle_max = 18.0
	sky.sky_material = sky_material
	env.background_mode = Environment.BG_SKY
	env.sky = sky
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = Color(0.52, 0.62, 0.76)
	env.ambient_light_energy = 1.2
	env.fog_enabled = true
	env.fog_light_color = Color(0.17, 0.25, 0.34)
	env.fog_density = 0.0024
	env.glow_enabled = true
	env.glow_intensity = 0.28
	env.glow_strength = 0.55
	env.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	env.tonemap_exposure = 1.22
	world_env.environment = env
	add_child(world_env)
	var sun := DirectionalLight3D.new()
	sun.rotation_degrees = Vector3(-48, -25, 0)
	sun.light_energy = 1.65
	sun.shadow_enabled = true
	sun.directional_shadow_max_distance = 110.0
	add_child(sun)
	_make_box("Piso", Vector3(0, -0.5, 0), Vector3(70, 1, 70), Color(0.12, 0.16, 0.2))
	for i in range(8):
		var x := -24.0 + float(i) * 7.0
		_make_box("Predio_%d" % i, Vector3(x, 5, -22), Vector3(5, 10 + float(i % 3) * 4, 5), Color(0.12, 0.2, 0.27))
		_make_box("Predio_lateral_%d" % i, Vector3(25, 4, -18 + float(i) * 6), Vector3(6, 8 + float(i % 2) * 5, 5), Color(0.1, 0.17, 0.23))
	_build_repeater()
	_make_box("Plataforma_repetidor", Vector3(0, 0.15, -25), Vector3(7, 0.3, 7), Color(0.18, 0.28, 0.34))
	_build_city_details()
	_build_side_buildings()
	_build_street_props()
	_build_distant_skyline()
	_build_road_details()
	_build_data_cores()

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
	player.position = Vector3(0, 0, 8)
	player.set_script(PLAYER_SCRIPT)
	add_child(player)

func _build_sentinel() -> void:
	sentinel = CharacterBody3D.new()
	sentinel.name = "SentinelaNEXUS"
	sentinel.position = Vector3(0, 0, -9)
	sentinel.set_script(ENEMY_SCRIPT)
	add_child(sentinel)

func _build_hud() -> void:
	var layer := CanvasLayer.new()
	layer.name = "InterfaceOperacao"
	add_child(layer)

	var top_panel := ColorRect.new()
	top_panel.position = Vector2(18, 18)
	top_panel.size = Vector2(690, 190)
	top_panel.color = Color(0.012, 0.025, 0.04, 0.88)
	layer.add_child(top_panel)

	var accent := ColorRect.new()
	accent.position = Vector2(18, 18)
	accent.size = Vector2(4, 190)
	accent.color = Color(0.12, 0.72, 0.95, 1.0)
	layer.add_child(accent)

	hud = Label.new()
	hud.position = Vector2(36, 26)
	hud.add_theme_font_size_override("font_size", 25)
	hud.add_theme_color_override("font_color", Color(0.78, 0.91, 0.98))
	hud.add_theme_constant_override("outline_size", 2)
	hud.add_theme_color_override("font_outline_color", Color(0.0, 0.015, 0.03, 1.0))
	hud.text = "OPERAÇÃO AURORA  /  SETOR 07"
	layer.add_child(hud)

	var mission_tag := Label.new()
	mission_tag.position = Vector2(38, 63)
	mission_tag.add_theme_font_size_override("font_size", 12)
	mission_tag.add_theme_color_override("font_color", Color(0.25, 0.72, 0.9))
	mission_tag.text = "PROTOCOLO DE CAMPO     •     MISSÃO PRINCIPAL"
	layer.add_child(mission_tag)

	status_label = Label.new()
	status_label.position = Vector2(36, 83)
	status_label.add_theme_font_size_override("font_size", 16)
	status_label.add_theme_color_override("font_color", Color(0.91, 0.95, 0.98))
	status_label.text = "OBJETIVO: LOCALIZE O REPETIDOR DE SINAL."
	layer.add_child(status_label)

	health_label = Label.new()
	health_label.position = Vector2(36, 116)
	health_label.add_theme_font_size_override("font_size", 14)
	health_label.add_theme_color_override("font_color", Color(0.35, 0.9, 0.72))
	health_label.text = "INTEGRIDADE DO TRAJE  100%"
	layer.add_child(health_label)

	objective_distance_label = Label.new()
	objective_distance_label.position = Vector2(36, 140)
	objective_distance_label.add_theme_font_size_override("font_size", 14)
	objective_distance_label.add_theme_color_override("font_color", Color(0.35, 0.82, 1.0))
	objective_distance_label.text = "REPETIDOR: CALCULANDO ROTA..."
	layer.add_child(objective_distance_label)

	threat_label = Label.new()
	threat_label.position = Vector2(36, 162)
	threat_label.add_theme_font_size_override("font_size", 13)
	threat_label.add_theme_color_override("font_color", Color(0.95, 0.62, 0.28))
	threat_label.text = "NEXUS: VARREDURA ATIVA"
	layer.add_child(threat_label)

	var reticle_h := ColorRect.new()
	reticle_h.size = Vector2(18, 2)
	reticle_h.position = Vector2(631, 359)
	reticle_h.color = Color(0.65, 0.9, 1.0, 0.8)
	layer.add_child(reticle_h)
	var reticle_v := ColorRect.new()
	reticle_v.size = Vector2(2, 18)
	reticle_v.position = Vector2(639, 351)
	reticle_v.color = Color(0.65, 0.9, 1.0, 0.8)
	layer.add_child(reticle_v)

	var help_back := ColorRect.new()
	help_back.position = Vector2(18, 650)
	help_back.size = Vector2(850, 48)
	help_back.color = Color(0.012, 0.025, 0.04, 0.82)
	layer.add_child(help_back)
	var help_accent := ColorRect.new()
	help_accent.position = Vector2(18, 650)
	help_accent.size = Vector2(4, 48)
	help_accent.color = Color(0.12, 0.72, 0.95, 1.0)
	layer.add_child(help_accent)
	var help := Label.new()
	help.position = Vector2(32, 663)
	help.add_theme_font_size_override("font_size", 14)
	help.add_theme_color_override("font_color", Color(0.74, 0.83, 0.9))
	if DisplayServer.is_touchscreen_available() or OS.has_feature("mobile"):
		help.text = "TOQUE: controles de movimento  |  ARRASTE: câmera  |  EMP: pulso de curto alcance"
	else:
		help.text = "WASD MOVER   •   MOUSE OLHAR   •   ESPAÇO ESQUIVA   •   CLIQUE EMP   •   E INTERAGIR"
	layer.add_child(help)
	_build_end_overlay(layer)

func _build_end_overlay(layer: CanvasLayer) -> void:
	end_overlay = ColorRect.new()
	end_overlay.name = "TelaFinal"
	end_overlay.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	end_overlay.color = Color(0.005, 0.012, 0.022, 0.88)
	end_overlay.visible = false
	end_overlay.mouse_filter = Control.MOUSE_FILTER_STOP
	layer.add_child(end_overlay)

	var center := CenterContainer.new()
	center.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	end_overlay.add_child(center)

	var panel := PanelContainer.new()
	panel.custom_minimum_size = Vector2(460, 260)
	var panel_style := StyleBoxFlat.new()
	panel_style.bg_color = Color(0.025, 0.055, 0.08, 0.98)
	panel_style.border_color = Color(0.08, 0.62, 0.82, 1.0)
	panel_style.set_border_width_all(2)
	panel_style.set_corner_radius_all(10)
	panel_style.content_margin_left = 30
	panel_style.content_margin_right = 30
	panel_style.content_margin_top = 26
	panel_style.content_margin_bottom = 26
	panel.add_theme_stylebox_override("panel", panel_style)
	center.add_child(panel)

	var content := VBoxContainer.new()
	content.alignment = BoxContainer.ALIGNMENT_CENTER
	content.add_theme_constant_override("separation", 16)
	panel.add_child(content)

	end_title = Label.new()
	end_title.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	end_title.add_theme_font_size_override("font_size", 30)
	end_title.add_theme_color_override("font_color", Color(0.45, 0.88, 1.0))
	content.add_child(end_title)

	end_description = Label.new()
	end_description.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	end_description.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	end_description.add_theme_font_size_override("font_size", 16)
	end_description.add_theme_color_override("font_color", Color(0.78, 0.86, 0.92))
	content.add_child(end_description)

	var restart_button := Button.new()
	restart_button.text = "JOGAR NOVAMENTE"
	restart_button.custom_minimum_size = Vector2(0, 48)
	restart_button.add_theme_font_size_override("font_size", 17)
	restart_button.pressed.connect(func(): get_tree().reload_current_scene())
	content.add_child(restart_button)

	var quit_button := Button.new()
	quit_button.text = "SAIR DO JOGO"
	quit_button.custom_minimum_size = Vector2(0, 42)
	quit_button.pressed.connect(func(): get_tree().quit())
	content.add_child(quit_button)

func _show_end_screen(victory: bool) -> void:
	if end_screen_shown:
		return
	end_screen_shown = true
	end_overlay.visible = true
	if victory:
		end_title.text = "MISSÃO CONCLUÍDA"
		end_description.text = "O repetidor foi desativado. O sinal hostil caiu e a rota para o abrigo está liberada."
	else:
		end_title.text = "SINAL PERDIDO"
		end_description.text = "A integridade do traje chegou a zero. Reinicie a operação para tentar novamente."
	var player_node := get_node_or_null("RaviCosta")
	if player_node:
		player_node.set_physics_process(false)
		player_node.set_process(false)
	var enemy_node := get_node_or_null("SentinelaNEXUS")
	if enemy_node:
		enemy_node.set_physics_process(false)
		enemy_node.set_process(false)
	Input.mouse_mode = Input.MOUSE_MODE_VISIBLE

func _process(delta: float) -> void:
	contact_cooldown = maxf(0.0, contact_cooldown - delta)
	var player_node := get_node_or_null("RaviCosta") as CharacterBody3D
	if player_node == null:
		return
	var current_health := int(player_node.get("health"))
	health_label.text = "INTEGRIDADE: %d%%" % current_health

	var repeater_distance := player_node.global_position.distance_to(Vector3(0, 0, -25))
	if objective_complete:
		objective_distance_label.text = "NÚCLEOS: %d/3  |  REPETIDOR: DESATIVADO" % cores_collected
	else:
		objective_distance_label.text = "NÚCLEOS DE ENERGIA: %d/3  |  REPETIDOR: %d m" % [cores_collected, int(round(repeater_distance))]
	if sentinel:
		var threat_distance := player_node.global_position.distance_to(sentinel.global_position)
		if threat_distance <= 15.0:
			threat_label.text = "ALERTA: NEXUS DETECTOU VOCÊ — %d m" % int(round(threat_distance))
			threat_label.add_theme_color_override("font_color", Color(1.0, 0.34, 0.22))
		else:
			threat_label.text = "NEXUS: FORA DO ALCANCE DE DETECÇÃO"
			threat_label.add_theme_color_override("font_color", Color(0.95, 0.62, 0.28))
	if current_health <= 0:
		mission_failed = true
		status_label.text = "RAVI FOI DESABILITADO."
		_show_end_screen(false)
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
			status_label.text = "RAVI FOI DESABILITADO."
			_show_end_screen(false)
			return
	var nearest_core: Node3D = null
	var nearest_core_distance := 999.0
	for core in data_cores:
		if is_instance_valid(core):
			var core_distance := player_node.global_position.distance_to(core.global_position)
			if core_distance < nearest_core_distance:
				nearest_core_distance = core_distance
				nearest_core = core
	if nearest_core and nearest_core_distance < 2.4:
		status_label.text = "PRESSIONE E PARA RECUPERAR O NÚCLEO DE ENERGIA."
		if Input.is_action_just_pressed("interact"):
			data_cores.erase(nearest_core)
			nearest_core.queue_free()
			cores_collected += 1
			status_label.text = "NÚCLEO RECUPERADO: %d/3" % cores_collected
		return
	var near_repeater := player_node.global_position.distance_to(Vector3(0, 0, -25)) < 4.0
	if near_repeater and cores_collected < 3:
		status_label.text = "REPETIDOR BLOQUEADO: RECUPERE OS 3 NÚCLEOS (%d/3)." % cores_collected
	elif near_repeater:
		status_label.text = "PRESSIONE E PARA DESATIVAR O REPETIDOR."
	else:
		status_label.text = "OBJETIVO: RECUPERE 3 NÚCLEOS E ALCANCE O REPETIDOR."
	if Input.is_action_just_pressed("interact") and near_repeater and cores_collected >= 3:
		objective_complete = true
		status_label.text = "OBJETIVO CONCLUIDO — ROTA PARA O ABRIGO LIBERADA!"
		_show_end_screen(true)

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


func _build_data_cores() -> void:
	var core_material := StandardMaterial3D.new()
	core_material.albedo_color = Color(0.08, 0.72, 1.0)
	core_material.metallic = 0.45
	core_material.roughness = 0.18
	core_material.emission_enabled = true
	core_material.emission = Color(0.02, 0.55, 1.0)
	core_material.emission_energy_multiplier = 2.8
	var ring_material := StandardMaterial3D.new()
	ring_material.albedo_color = Color(0.12, 0.3, 0.38)
	ring_material.metallic = 0.8
	ring_material.roughness = 0.25
	for index in range(3):
		var core := Node3D.new()
		core.name = "NucleoEnergia_%d" % (index + 1)
		var positions := [Vector3(-3.0, 0.0, 1.0), Vector3(3.0, 0.0, -10.0), Vector3(-2.0, 0.0, -19.0)]
		core.position = positions[index]
		var housing := MeshInstance3D.new()
		var housing_mesh := CylinderMesh.new()
		housing_mesh.top_radius = 0.42
		housing_mesh.bottom_radius = 0.42
		housing_mesh.height = 0.16
		housing.mesh = housing_mesh
		housing.position.y = 0.12
		housing.material_override = ring_material
		core.add_child(housing)
		var crystal := MeshInstance3D.new()
		var crystal_mesh := SphereMesh.new()
		crystal_mesh.radius = 0.28
		crystal_mesh.height = 0.62
		crystal.mesh = crystal_mesh
		crystal.position.y = 0.62
		crystal.material_override = core_material
		core.add_child(crystal)
		var light := OmniLight3D.new()
		light.position.y = 0.75
		light.light_color = Color(0.04, 0.62, 1.0)
		light.light_energy = 0.8
		light.omni_range = 4.0
		core.add_child(light)
		add_child(core)
		data_cores.append(core)

func _build_repeater() -> void:
	var tower := StaticBody3D.new()
	tower.name = "Repetidor"
	tower.position = Vector3(0, 0, -25)
	var collision := CollisionShape3D.new()
	var collision_shape := CylinderShape3D.new()
	collision_shape.radius = 0.65
	collision_shape.height = 6.0
	collision.shape = collision_shape
	collision.position.y = 3.0
	tower.add_child(collision)
	var mast := MeshInstance3D.new()
	var mast_mesh := CylinderMesh.new()
	mast_mesh.top_radius = 0.12
	mast_mesh.bottom_radius = 0.48
	mast_mesh.height = 5.8
	mast.mesh = mast_mesh
	mast.position.y = 3.0
	var metal := StandardMaterial3D.new()
	metal.albedo_color = Color(0.12, 0.22, 0.29)
	metal.metallic = 0.75
	metal.roughness = 0.3
	mast.material_override = metal
	tower.add_child(mast)
	var signal_mat := StandardMaterial3D.new()
	signal_mat.albedo_color = Color(0.08, 0.75, 1.0)
	signal_mat.emission_enabled = true
	signal_mat.emission = Color(0.02, 0.55, 1.0)
	signal_mat.emission_energy_multiplier = 2.5
	for ring_index in range(3):
		var ring := MeshInstance3D.new()
		var ring_mesh := CylinderMesh.new()
		ring_mesh.top_radius = 0.85
		ring_mesh.bottom_radius = 0.85
		ring_mesh.height = 0.1
		ring.mesh = ring_mesh
		ring.position.y = 1.2 + float(ring_index) * 1.65
		ring.material_override = signal_mat
		tower.add_child(ring)
	var beacon := MeshInstance3D.new()
	var beacon_mesh := SphereMesh.new()
	beacon_mesh.radius = 0.34
	beacon_mesh.height = 0.68
	beacon.mesh = beacon_mesh
	beacon.position.y = 6.1
	beacon.material_override = signal_mat
	tower.add_child(beacon)
	var light := OmniLight3D.new()
	light.position.y = 5.8
	light.light_color = Color(0.05, 0.65, 1.0)
	light.light_energy = 2.2
	light.omni_range = 10.0
	tower.add_child(light)
	add_child(tower)


func _build_side_buildings() -> void:
	var facade := StandardMaterial3D.new()
	facade.albedo_color = Color(0.055, 0.105, 0.15)
	facade.roughness = 0.78
	var glass := StandardMaterial3D.new()
	glass.albedo_color = Color(0.025, 0.19, 0.26)
	glass.metallic = 0.25
	glass.roughness = 0.22
	glass.emission_enabled = true
	glass.emission = Color(0.015, 0.12, 0.2)
	glass.emission_energy_multiplier = 1.1
	var trim := StandardMaterial3D.new()
	trim.albedo_color = Color(0.08, 0.48, 0.62)
	trim.emission_enabled = true
	trim.emission = Color(0.025, 0.24, 0.36)
	trim.emission_energy_multiplier = 1.6
	for side in [-1.0, 1.0]:
		for index in range(5):
			var z := -29.0 + float(index) * 12.0
			var height := 10.0 + float((index * 3 + int(side)) % 4) * 2.2
			var x := float(side) * 13.0
			_make_box("Torre_%d_%d" % [int(side), index], Vector3(x, height * 0.5, z), Vector3(7.0, height, 8.0), Color(0.055, 0.095, 0.14))
			for floor_index in range(int(height / 2.4)):
				for column in range(3):
					var wx := x - 2.25 + float(column) * 2.25
					var wy := 1.4 + float(floor_index) * 2.35
					var wz := z - 4.04 if side < 0.0 else z - 4.04
					_make_visual_box("Vidro_%d_%d_%d_%d" % [int(side), index, floor_index, column], Vector3(wx, wy, wz), Vector3(1.25, 1.25, 0.07), glass)
			_make_visual_box("Linha_torre_%d_%d" % [int(side), index], Vector3(x, height * 0.72, z - 4.1), Vector3(6.7, 0.12, 0.12), trim)
			_make_visual_box("Marquise_%d_%d" % [int(side), index], Vector3(x, 0.35, z - 4.35), Vector3(7.4, 0.35, 0.9), facade)

func _build_street_props() -> void:
	var cyan := StandardMaterial3D.new()
	cyan.albedo_color = Color(0.025, 0.55, 0.78)
	cyan.emission_enabled = true
	cyan.emission = Color(0.015, 0.3, 0.55)
	cyan.emission_energy_multiplier = 2.0
	var amber := StandardMaterial3D.new()
	amber.albedo_color = Color(0.85, 0.34, 0.08)
	amber.emission_enabled = true
	amber.emission = Color(0.45, 0.12, 0.015)
	amber.emission_energy_multiplier = 1.3
	for side in [-1.0, 1.0]:
		for index in range(7):
			var z := -30.0 + float(index) * 8.5
			var x := float(side) * 5.45
			_make_visual_box("Guia_luminosa_%d_%d" % [int(side), index], Vector3(x, 0.08, z), Vector3(0.09, 0.08, 7.2), cyan)
			if index % 2 == 0:
				_make_box("Bloco_entulho_%d_%d" % [int(side), index], Vector3(side * 7.2, 0.38, z + 1.8), Vector3(1.2, 0.75, 1.0), Color(0.16, 0.2, 0.23))
				_make_visual_box("Sinal_alerta_%d_%d" % [int(side), index], Vector3(side * 7.2, 0.82, z + 1.25), Vector3(0.72, 0.12, 0.06), amber)
	for index in range(5):
		var z := -27.0 + float(index) * 11.0
		_make_box("Pilar_lateral_%d" % index, Vector3(-8.0, 1.7, z), Vector3(0.35, 3.4, 0.35), Color(0.12, 0.2, 0.25))
		_make_visual_box("Faixa_pilar_%d" % index, Vector3(-7.78, 2.55, z), Vector3(0.06, 0.18, 0.5), cyan)


func _build_distant_skyline() -> void:
	var skyline_mat := StandardMaterial3D.new()
	skyline_mat.albedo_color = Color(0.035, 0.075, 0.12)
	var skyline_glass := StandardMaterial3D.new()
	skyline_glass.albedo_color = Color(0.035, 0.22, 0.3)
	skyline_glass.emission_enabled = true
	skyline_glass.emission = Color(0.015, 0.11, 0.18)
	skyline_glass.emission_energy_multiplier = 0.8
	for side in [-1.0, 1.0]:
		for index in range(7):
			var height := 13.0 + float((index * 7) % 5) * 4.0
			var x: float = float(side) * (25.0 + float(index % 3) * 4.0)
			var z := -42.0 - float(index) * 7.0
			_make_visual_box("Silhueta_cidade_%d_%d" % [int(side), index], Vector3(x, height * 0.5, z), Vector3(5.0, height, 5.0), skyline_mat)
			for floor_index in range(int(height / 3.0)):
				_make_visual_box("Luz_distante_%d_%d_%d" % [int(side), index, floor_index], Vector3(x, 2.0 + float(floor_index) * 3.0, z - 2.54), Vector3(1.5, 0.08, 0.04), skyline_glass)

func _build_road_details() -> void:
	var road_mark := StandardMaterial3D.new()
	road_mark.albedo_color = Color(0.28, 0.42, 0.48)
	var hazard := StandardMaterial3D.new()
	hazard.albedo_color = Color(0.95, 0.42, 0.08)
	hazard.emission_enabled = true
	hazard.emission = Color(0.35, 0.09, 0.01)
	hazard.emission_energy_multiplier = 0.7
	for side in [-1.0, 1.0]:
		for index in range(10):
			var z := 15.0 - float(index) * 5.0
			_make_visual_box("Marcacao_pista_%d_%d" % [int(side), index], Vector3(side * 3.65, 0.045, z), Vector3(0.055, 0.025, 1.8), road_mark)
	for index in range(5):
		var z := -3.0 - float(index) * 8.0
		_make_visual_box("Faixa_alerta_%d" % index, Vector3(0.0, 0.055, z), Vector3(8.7, 0.025, 0.09), hazard)
