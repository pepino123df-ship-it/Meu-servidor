extends CharacterBody3D

const SPEED := 6.0
const DODGE_SPEED := 13.0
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

func _ready() -> void:
	_build_character_visual()
	var collision := CollisionShape3D.new()
	var shape := CapsuleShape3D.new()
	shape.radius = 0.38
	shape.height = 1.8
	collision.shape = shape
	collision.position.y = 0.9
	add_child(collision)
	camera_pivot = Node3D.new()
	camera_pivot.position.y = 1.55
	add_child(camera_pivot)
	var camera := Camera3D.new()
	camera.position = Vector3(0, 1.15, 5.4)
	camera.rotation_degrees.x = -11
	camera.fov = 68
	camera.near = 0.08
	camera.far = 180.0
	camera.current = true
	camera_pivot.add_child(camera)
	_add_input_actions()
	touch_mode = DisplayServer.is_touchscreen_available() or OS.has_feature("mobile")
	if touch_mode:
		_build_touch_controls()

func _build_character_visual() -> void:
	visual_root = Node3D.new()
	visual_root.name = "RaviModelo3D"
	add_child(visual_root)
	var suit := _material(Color(0.035, 0.12, 0.19), 0.58)
	var armor := _material(Color(0.08, 0.42, 0.55), 0.38)
	var bright := _material(Color(0.12, 0.78, 0.92), 0.28, true)
	var dark := _material(Color(0.018, 0.028, 0.045), 0.78)
	var visor := _material(Color(0.025, 0.42, 0.62), 0.18, true)
	var cloth := _material(Color(0.12, 0.17, 0.2), 0.9)
	# Tronco com placas sobrepostas
	_piece(CapsuleMesh.new(), Vector3(0, 1.13, 0), Vector3(0.43, 0.53, 0.29), suit)
	_piece(BoxMesh.new(), Vector3(0, 1.2, -0.245), Vector3(0.58, 0.52, 0.12), armor)
	_piece(BoxMesh.new(), Vector3(0, 1.34, -0.315), Vector3(0.38, 0.16, 0.035), dark)
	_piece(BoxMesh.new(), Vector3(0, 1.34, -0.34), Vector3(0.22, 0.055, 0.025), bright)
	_piece(BoxMesh.new(), Vector3(0, 0.79, -0.02), Vector3(0.52, 0.18, 0.34), dark)
	_piece(BoxMesh.new(), Vector3(0, 0.78, -0.2), Vector3(0.3, 0.1, 0.035), armor)
	# Mochila de resgate e cilindros laterais
	_piece(BoxMesh.new(), Vector3(0, 1.23, 0.29), Vector3(0.43, 0.58, 0.2), dark)
	for side in [-1.0, 1.0]:
		_piece(CylinderMesh.new(), Vector3(side * 0.25, 1.25, 0.31), Vector3(0.09, 0.36, 0.09), armor)
		_piece(SphereMesh.new(), Vector3(side * 0.43, 1.43, 0), Vector3(0.3, 0.28, 0.3), armor)
	# Capacete, gola e visor frontal
	_piece(CylinderMesh.new(), Vector3(0, 1.56, 0), Vector3(0.25, 0.12, 0.25), dark)
	_piece(SphereMesh.new(), Vector3(0, 1.78, 0), Vector3(0.34, 0.36, 0.32), dark)
	_piece(BoxMesh.new(), Vector3(0, 1.79, -0.285), Vector3(0.43, 0.13, 0.045), visor)
	_piece(BoxMesh.new(), Vector3(0, 1.59, -0.02), Vector3(0.34, 0.1, 0.28), armor)
	for side in [-1.0, 1.0]:
		var arm := Node3D.new()
		arm.position = Vector3(side * 0.48, 1.39, 0)
		visual_root.add_child(arm)
		arm_pivots.append(arm)
		_piece_at(arm, CapsuleMesh.new(), Vector3(0, -0.22, 0), Vector3(0.19, 0.29, 0.19), suit)
		_piece_at(arm, SphereMesh.new(), Vector3(0, -0.43, -0.015), Vector3(0.21, 0.2, 0.21), armor)
		_piece_at(arm, CapsuleMesh.new(), Vector3(0, -0.63, -0.025), Vector3(0.15, 0.2, 0.15), dark)
		_piece_at(arm, BoxMesh.new(), Vector3(0, -0.75, -0.08), Vector3(0.19, 0.13, 0.23), armor)
		var leg := Node3D.new()
		leg.position = Vector3(side * 0.18, 0.72, 0)
		visual_root.add_child(leg)
		leg_pivots.append(leg)
		_piece_at(leg, CapsuleMesh.new(), Vector3(0, -0.18, 0), Vector3(0.2, 0.29, 0.2), suit)
		_piece_at(leg, BoxMesh.new(), Vector3(0, -0.4, -0.015), Vector3(0.23, 0.13, 0.25), armor)
		_piece_at(leg, CapsuleMesh.new(), Vector3(0, -0.59, -0.035), Vector3(0.17, 0.17, 0.17), dark)
		_piece_at(leg, BoxMesh.new(), Vector3(0, -0.72, -0.12), Vector3(0.25, 0.14, 0.38), suit)
	var chest_light := OmniLight3D.new()
	chest_light.position = Vector3(0, 1.3, -0.42)
	chest_light.light_color = Color(0.08, 0.72, 1.0)
	chest_light.light_energy = 0.35
	chest_light.omni_range = 2.0
	visual_root.add_child(chest_light)

func _material(color: Color, roughness: float, emission := false) -> StandardMaterial3D:
	var mat := StandardMaterial3D.new()
	mat.albedo_color = color
	mat.roughness = roughness
	if emission:
		mat.emission_enabled = true
		mat.emission = color
		mat.emission_energy_multiplier = 1.5
	return mat

func _piece(mesh: Mesh, pos: Vector3, scale_value: Vector3, mat: Material) -> void:
	var part := MeshInstance3D.new()
	part.mesh = mesh
	part.position = pos
	part.scale = scale_value
	part.material_override = mat
	visual_root.add_child(part)

func _piece_at(parent: Node3D, mesh: Mesh, pos: Vector3, scale_value: Vector3, mat: Material) -> void:
	var part := MeshInstance3D.new()
	part.mesh = mesh
	part.position = pos
	part.scale = scale_value
	part.material_override = mat
	parent.add_child(part)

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
	button.modulate = Color(0.75, 0.9, 1.0, 0.88)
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
		if not touch_mode:
		Input.mouse_mode = Input.MOUSE_MODE_CAPTURED


func _process(delta: float) -> void:
	if visual_root == null:
		return
	animation_clock += delta
	var moving := Vector2(velocity.x, velocity.z).length() > 0.7
	var stride := sin(animation_clock * (10.5 if moving else 1.8)) * (0.62 if moving else 0.035)
	for i in range(arm_pivots.size()):
		arm_pivots[i].rotation.x = stride * (0.85 if i == 0 else -0.85)
	for i in range(leg_pivots.size()):
		leg_pivots[i].rotation.x = stride * (1.0 if i == 0 else -1.0)
	var bob_amount := 0.035 if moving else 0.012
	visual_root.position.y = sin(animation_clock * (12.0 if moving else 2.0)) * bob_amount
	var lean := clampf(-velocity.x * 0.018, -0.12, 0.12)
	visual_root.rotation.z = lerpf(visual_root.rotation.z, lean, minf(delta * 8.0, 1.0))
	if dodge_timer > 0.0:
		for arm in arm_pivots:
			arm.rotation.x = -0.9
		visual_root.rotation.x = lerpf(visual_root.rotation.x, -0.22, minf(delta * 12.0, 1.0))
	else:
		visual_root.rotation.x = lerpf(visual_root.rotation.x, 0.0, minf(delta * 8.0, 1.0))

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
			dodge_timer = 0.22
	if Input.is_action_just_pressed("emp") and emp_cooldown <= 0.0:
		emp_cooldown = 1.5
		var enemy := get_parent().get_node_or_null("SentinelaNEXUS") as CharacterBody3D
		if enemy and global_position.distance_to(enemy.global_position) < 10.0 and enemy.has_method("disable_temporarily"):
			enemy.disable_temporarily(3.0)
	emp_cooldown = maxf(0.0, emp_cooldown - delta)
	move_and_slide()
