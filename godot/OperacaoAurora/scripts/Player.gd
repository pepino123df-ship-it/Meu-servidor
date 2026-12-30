extends CharacterBody3D

const SPEED := 6.2
const DODGE_SPEED := 13.5
const MOUSE_SENSITIVITY := 0.0025
var gravity: float = ProjectSettings.get_setting("physics/3d/default_gravity")
var camera_pivot: Node3D
var dodge_timer := 0.0
var emp_cooldown := 0.0
var health := 100
var touch_mode := false
var visual_root: Node3D
var animation_clock := 0.0
var arm_pivots: Array[Node3D] = []
var leg_pivots: Array[Node3D] = []
var suit_material: StandardMaterial3D
var armor_material: StandardMaterial3D
var dark_material: StandardMaterial3D
var visor_material: StandardMaterial3D
var accent_material: StandardMaterial3D

func _ready() -> void:
	_build_character_visual()
	var collision := CollisionShape3D.new()
	var shape := CapsuleShape3D.new()
	shape.radius = 0.38
	shape.height = 1.82
	collision.shape = shape
	collision.position.y = 0.91
	add_child(collision)
	camera_pivot = Node3D.new()
	camera_pivot.position.y = 1.58
	add_child(camera_pivot)
	var camera := Camera3D.new()
	camera.position = Vector3(0, 1.12, 5.2)
	camera.rotation_degrees.x = -12
	camera.fov = 66
	camera.near = 0.08
	camera.far = 220.0
	camera.current = true
	camera_pivot.add_child(camera)
	_add_input_actions()
	touch_mode = DisplayServer.is_touchscreen_available() or OS.has_feature("mobile")
	if touch_mode:
		_build_touch_controls()

func _mat(color: Color, metallic: float, roughness: float, emission := Color.BLACK) -> StandardMaterial3D:
	var material := StandardMaterial3D.new()
	material.albedo_color = color
	material.metallic = metallic
	material.roughness = roughness
	if emission != Color.BLACK:
		material.emission_enabled = true
		material.emission = emission
		material.emission_energy_multiplier = 1.35
	return material

func _mesh(parent: Node3D, mesh: Mesh, position: Vector3, scale_value: Vector3, material: Material, part_name: String) -> MeshInstance3D:
	var instance := MeshInstance3D.new()
	instance.name = part_name
	instance.mesh = mesh
	instance.position = position
	instance.scale = scale_value
	instance.material_override = material
	instance.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON
	parent.add_child(instance)
	return instance

func _box(parent: Node3D, position: Vector3, size: Vector3, material: Material, part_name: String) -> void:
	var mesh := BoxMesh.new()
	mesh.size = size
	_mesh(parent, mesh, position, Vector3.ONE, material, part_name)

func _sphere(parent: Node3D, position: Vector3, scale_value: Vector3, material: Material, part_name: String) -> void:
	var mesh := SphereMesh.new()
	_mesh(parent, mesh, position, scale_value, material, part_name)

func _capsule(parent: Node3D, position: Vector3, radius: float, height: float, material: Material, part_name: String) -> void:
	var mesh := CapsuleMesh.new()
	mesh.radius = radius
	mesh.height = height
	_mesh(parent, mesh, position, Vector3.ONE, material, part_name)

func _build_character_visual() -> void:
	visual_root = Node3D.new()
	visual_root.name = "Ravi_Operador"
	visual_root.rotation.y = PI
	add_child(visual_root)

	suit_material = _mat(Color(0.19, 0.24, 0.29), 0.18, 0.62)
	armor_material = _mat(Color(0.72, 0.77, 0.79), 0.62, 0.3)
	dark_material = _mat(Color(0.035, 0.055, 0.075), 0.42, 0.34)
	visor_material = _mat(Color(0.012, 0.075, 0.11), 0.82, 0.12, Color(0.015, 0.16, 0.23))
	accent_material = _mat(Color(0.9, 0.31, 0.09), 0.38, 0.3, Color(0.3, 0.055, 0.01))

	# Silhueta adulta: tronco técnico, membros segmentados e capacete de escala humana.
	_capsule(visual_root, Vector3(0, 1.12, 0), 0.29, 0.78, suit_material, "Torso_pressurizado")
	_box(visual_root, Vector3(0, 1.22, -0.025), Vector3(0.48, 0.48, 0.19), armor_material, "Peitoral_composto")
	_box(visual_root, Vector3(0, 1.22, 0.085), Vector3(0.22, 0.24, 0.035), dark_material, "Painel_peitoral")
	_box(visual_root, Vector3(0, 0.79, 0), Vector3(0.43, 0.16, 0.34), dark_material, "Cinto_modular")
	_box(visual_root, Vector3(0, 0.79, 0.19), Vector3(0.16, 0.12, 0.035), accent_material, "Fecho_cinto")
	_box(visual_root, Vector3(0, 1.17, -0.25), Vector3(0.4, 0.47, 0.24), dark_material, "Mochila_suporte_vida")
	_box(visual_root, Vector3(0, 1.2, -0.39), Vector3(0.27, 0.24, 0.08), armor_material, "Modulo_energia")
	_sphere(visual_root, Vector3(0, 1.76, 0), Vector3(0.34, 0.35, 0.34), armor_material, "Capacete_composto")
	_sphere(visual_root, Vector3(0, 1.77, 0.255), Vector3(0.275, 0.235, 0.105), visor_material, "Visor_panoramico")
	_box(visual_root, Vector3(0, 1.53, 0.01), Vector3(0.34, 0.075, 0.34), dark_material, "Anel_trava_capacete")
	_box(visual_root, Vector3(-0.345, 1.76, 0), Vector3(0.07, 0.18, 0.18), accent_material, "Comunicador_esquerdo")
	_box(visual_root, Vector3(0.345, 1.76, 0), Vector3(0.07, 0.18, 0.18), dark_material, "Comunicador_direito")
	_box(visual_root, Vector3(0, 1.37, 0.18), Vector3(0.2, 0.055, 0.025), accent_material, "Identificacao")

	for side in [-1.0, 1.0]:
		var shoulder := Node3D.new()
		shoulder.position = Vector3(side * 0.36, 1.42, 0)
		visual_root.add_child(shoulder)
		arm_pivots.append(shoulder)
		_sphere(shoulder, Vector3(0, 0, 0), Vector3(0.2, 0.18, 0.19), armor_material, "Ombreira")
		_capsule(shoulder, Vector3(0, -0.23, 0), 0.105, 0.43, suit_material, "Braco_articulado")
		_capsule(shoulder, Vector3(0, -0.49, 0.015), 0.09, 0.2, armor_material, "Antebraco_blindado")
		_box(shoulder, Vector3(0, -0.58, 0.025), Vector3(0.16, 0.12, 0.14), dark_material, "Luva_tatica")
		_box(shoulder, Vector3(0, -0.3, 0.105), Vector3(0.13, 0.08, 0.035), accent_material if side < 0 else dark_material, "Faixa_braco")
		var hip := Node3D.new()
		hip.position = Vector3(side * 0.145, 0.72, 0)
		visual_root.add_child(hip)
		leg_pivots.append(hip)
		_capsule(hip, Vector3(0, -0.22, 0), 0.125, 0.52, suit_material, "Coxa")
		_box(hip, Vector3(0, -0.16, 0.115), Vector3(0.22, 0.24, 0.09), armor_material, "Placa_coxa")
		_sphere(hip, Vector3(0, -0.48, 0.025), Vector3(0.14, 0.13, 0.14), dark_material, "Articulacao_joelho")
		_capsule(hip, Vector3(0, -0.68, 0), 0.105, 0.42, suit_material, "Canela")
		_box(hip, Vector3(0, -0.87, 0.075), Vector3(0.22, 0.17, 0.34), dark_material, "Bota_magnetica")
		_box(hip, Vector3(0, -0.83, 0.23), Vector3(0.17, 0.07, 0.035), armor_material, "Protetor_bota")

	_box(visual_root, Vector3(-0.27, 1.02, 0.02), Vector3(0.12, 0.22, 0.2), dark_material, "Bolsa_ferramentas")
	_box(visual_root, Vector3(0.27, 1.02, 0.02), Vector3(0.12, 0.22, 0.2), dark_material, "Cartucho_auxiliar")

func _add_input_actions() -> void:
	_bind_key("move_forward", KEY_W)
	_bind_key("move_back", KEY_S)
	_bind_key("move_left", KEY_A)
	_bind_key("move_right", KEY_D)
	_bind_key("dodge", KEY_SPACE)
	_bind_key("interact", KEY_E)
	if not InputMap.has_action("emp"):
		InputMap.add_action("emp")
		var mouse_event := InputEventMouseButton.new()
		mouse_event.button_index = MOUSE_BUTTON_LEFT
		InputMap.action_add_event("emp", mouse_event)

func _bind_key(action: String, key: Key) -> void:
	if not InputMap.has_action(action):
		InputMap.add_action(action)
		var event := InputEventKey.new()
		event.physical_keycode = key
		InputMap.action_add_event(action, event)

func _build_touch_controls() -> void:
	var layer := CanvasLayer.new()
	layer.name = "ControlesCelular"
	add_child(layer)
	var root := Control.new()
	root.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	root.mouse_filter = Control.MOUSE_FILTER_PASS
	layer.add_child(root)
	_add_touch_button(root, "↑", Vector2(112, -174), "move_forward", Vector2(58, 58))
	_add_touch_button(root, "↓", Vector2(112, -54), "move_back", Vector2(58, 58))
	_add_touch_button(root, "←", Vector2(52, -114), "move_left", Vector2(58, 58))
	_add_touch_button(root, "→", Vector2(172, -114), "move_right", Vector2(58, 58))
	_add_touch_button(root, "ESQUIVA", Vector2(-230, -84), "dodge", Vector2(100, 58))
	_add_touch_button(root, "EMP", Vector2(-118, -154), "emp", Vector2(92, 58))
	_add_touch_button(root, "USAR", Vector2(-118, -84), "interact", Vector2(92, 58))

func _add_touch_button(root: Control, caption: String, offset: Vector2, action: String, button_size: Vector2) -> void:
	var button := Button.new()
	button.text = caption
	button.size = button_size
	button.anchor_left = 0.0 if offset.x >= 0.0 else 1.0
	button.anchor_right = button.anchor_left
	button.anchor_top = 1.0
	button.anchor_bottom = 1.0
	button.position = offset
	button.add_theme_font_size_override("font_size", 16)
	button.modulate = Color(0.78, 0.88, 0.96, 0.92)
	root.add_child(button)
	button.button_down.connect(func(): Input.action_press(action))
	button.button_up.connect(func(): Input.action_release(action))
	button.tree_exiting.connect(func(): Input.action_release(action))

func _unhandled_input(event: InputEvent) -> void:
	if event is InputEventScreenDrag and touch_mode:
		if event.position.x > get_viewport().get_visible_rect().size.x * 0.38:
			rotate_y(-event.relative.x * MOUSE_SENSITIVITY * 1.8)
			camera_pivot.rotate_x(-event.relative.y * MOUSE_SENSITIVITY * 1.8)
			camera_pivot.rotation.x = clamp(camera_pivot.rotation.x, deg_to_rad(-55), deg_to_rad(35))
		return
	if event is InputEventMouseMotion and Input.mouse_mode == Input.MOUSE_MODE_CAPTURED:
		rotate_y(-event.relative.x * MOUSE_SENSITIVITY)
		camera_pivot.rotate_x(-event.relative.y * MOUSE_SENSITIVITY)
		camera_pivot.rotation.x = clamp(camera_pivot.rotation.x, deg_to_rad(-55), deg_to_rad(35))
	if event.is_action_pressed("ui_cancel"):
		Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
	if not touch_mode and event is InputEventMouseButton and event.pressed and Input.mouse_mode == Input.MOUSE_MODE_VISIBLE:
		Input.mouse_mode = Input.MOUSE_MODE_CAPTURED

func _process(delta: float) -> void:
	animation_clock += delta
	var speed := Vector2(velocity.x, velocity.z).length()
	var moving := speed > 0.65
	var stride := sin(animation_clock * (9.2 if moving else 1.5)) * (0.52 if moving else 0.018)
	for i in range(arm_pivots.size()):
		arm_pivots[i].rotation.x = stride * (0.78 if i == 0 else -0.78)
	for i in range(leg_pivots.size()):
		leg_pivots[i].rotation.x = stride * (1.0 if i == 0 else -1.0)
	visual_root.position.y = 0.22 + sin(animation_clock * (11.0 if moving else 2.0)) * (0.025 if moving else 0.008)
	var target_lean := clampf(-velocity.x * 0.014, -0.1, 0.1)
	visual_root.rotation.z = lerpf(visual_root.rotation.z, target_lean, minf(delta * 7.0, 1.0))
	if dodge_timer > 0.0:
		visual_root.rotation.x = lerpf(visual_root.rotation.x, -0.18, minf(delta * 10.0, 1.0))
	else:
		visual_root.rotation.x = lerpf(visual_root.rotation.x, 0.0, minf(delta * 7.0, 1.0))

func _physics_process(delta: float) -> void:
	if health <= 0:
		velocity = Vector3.ZERO
		return
	if not is_on_floor():
		velocity.y -= gravity * delta
	if dodge_timer > 0.0:
		dodge_timer -= delta
		var forward := -global_transform.basis.z
		velocity.x = forward.x * DODGE_SPEED
		velocity.z = forward.z * DODGE_SPEED
	else:
		var input_dir := Vector2(
			float(Input.is_action_pressed("move_right")) - float(Input.is_action_pressed("move_left")),
			float(Input.is_action_pressed("move_back")) - float(Input.is_action_pressed("move_forward"))
		).normalized()
		var direction := (transform.basis * Vector3(input_dir.x, 0, input_dir.y)).normalized()
		if direction:
			velocity.x = direction.x * SPEED
			velocity.z = direction.z * SPEED
		else:
			velocity.x = move_toward(velocity.x, 0, SPEED)
			velocity.z = move_toward(velocity.z, 0, SPEED)
		if Input.is_action_just_pressed("dodge") and is_on_floor():
			dodge_timer = 0.24
	if Input.is_action_just_pressed("emp") and emp_cooldown <= 0.0:
		emp_cooldown = 1.5
		var enemy := get_parent().get_node_or_null("SentinelaNEXUS") as CharacterBody3D
		if enemy and global_position.distance_to(enemy.global_position) < 11.0 and enemy.has_method("disable_temporarily"):
			enemy.disable_temporarily(3.2)
	emp_cooldown = maxf(0.0, emp_cooldown - delta)
	move_and_slide()
