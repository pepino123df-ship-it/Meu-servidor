extends Node3D

const SPEED := 5.0
const GRAVITY := 18.0
const INTERACT_DISTANCE := 3.2

var player: CharacterBody3D
var camera_pivot: Node3D
var camera: Camera3D
var symbols := 0
var door_open := false
var nearby_symbols: Array[Node3D] = []
var move_touch := Vector2.ZERO
var touch_left := false
var touch_right := false
var touch_up := false
var touch_down := false
var look_touch := -1
var last_look := Vector2.ZERO
var hud_label: Label
var counter_label: Label
var action_button: Button

func _ready() -> void:
	_build_world()
	_build_player()
	_build_hud()
	_update_hud()

func _build_world() -> void:
	_add_box("Ground", Vector3(0, -0.5, 0), Vector3(54, 1, 54), Color(0.20, 0.31, 0.19), true)
	# Paredes naturais do vale
	for i in range(12):
		var angle := TAU * float(i) / 12.0
		var pos := Vector3(cos(angle) * 23.0, 4.0, sin(angle) * 23.0)
		_add_box("Cliff", pos, Vector3(8, 10, 3), Color(0.28, 0.30, 0.27), true, angle)
	# Trilha de pedras
	for i in range(8):
		_add_box("PathStone", Vector3(-2.0 + i * 1.5, 0.03, -5.0 - i * 1.8), Vector3(1.2, 0.12, 1.0), Color(0.38, 0.37, 0.31), false)
	# Árvores simples, sem arquivos externos
	for i in range(22):
		var a := float(i) * 2.399
		var radius := 9.0 + float(i % 5) * 1.6
		var p := Vector3(cos(a) * radius, 0, sin(a) * radius)
		if p.distance_to(Vector3(0,0,0)) > 7.0:
			_add_tree(p)
	# Torre e entrada
	# Torre em segmentos, deixando a entrada central livre.
	_add_box("TowerLeftWall", Vector3(-2.25, 3.0, -15.0), Vector3(1.9, 7.0, 6.4), Color(0.34, 0.35, 0.34), true)
	_add_box("TowerRightWall", Vector3(2.25, 3.0, -15.0), Vector3(1.9, 7.0, 6.4), Color(0.34, 0.35, 0.34), true)
	_add_box("TowerBackWall", Vector3(0, 3.0, -18.1), Vector3(6.4, 7.0, 0.4), Color(0.34, 0.35, 0.34), true)
	_add_box("TowerFrontLeft", Vector3(-2.25, 3.0, -11.8), Vector3(1.9, 7.0, 0.4), Color(0.34, 0.35, 0.34), true)
	_add_box("TowerFrontRight", Vector3(2.25, 3.0, -11.8), Vector3(1.9, 7.0, 0.4), Color(0.34, 0.35, 0.34), true)
	_add_box("TowerRoof", Vector3(0, 6.4, -15.0), Vector3(6.4, 0.4, 6.4), Color(0.34, 0.35, 0.34), true)
	_add_box("TowerDoorFrame", Vector3(0, 1.4, -11.7), Vector3(2.8, 2.8, 0.5), Color(0.20,0.19,0.16), false)
	var door := _add_box("AncientDoor", Vector3(0, 1.35, -11.35), Vector3(1.8, 2.5, 0.35), Color(0.12,0.20,0.24), true)
	door.name = "AncientDoor"
	# Três símbolos luminosos
	_add_symbol(Vector3(-7, 0, -2), Color(0.1, 0.8, 1.0), "Símbolo da Água")
	_add_symbol(Vector3(7, 0, -5), Color(1.0, 0.65, 0.12), "Símbolo do Sol")
	_add_symbol(Vector3(0, 0, 7), Color(0.7, 0.3, 1.0), "Símbolo da Lua")
	_add_box("LeverBase", Vector3(0, 0.45, -8.5), Vector3(0.8, 0.9, 0.8), Color(0.25,0.22,0.17), true)
	_add_box("LeverHandle", Vector3(0, 1.1, -8.5), Vector3(0.18, 1.0, 0.18), Color(0.65,0.55,0.35), false, 0.35)

func _build_player() -> void:
	player = CharacterBody3D.new()
	player.name = "Nilo"
	add_child(player)
	player.position = Vector3(0, 1.2, 10)
	var body := MeshInstance3D.new()
	var capsule := CapsuleMesh.new()
	capsule.radius = 0.42
	capsule.height = 1.8
	body.mesh = capsule
	body.material_override = _material(Color(0.18,0.36,0.62))
	player.add_child(body)
	var shape := CollisionShape3D.new()
	var capsule_shape := CapsuleShape3D.new()
	capsule_shape.radius = 0.42
	capsule_shape.height = 1.8
	shape.shape = capsule_shape
	player.add_child(shape)
	camera_pivot = Node3D.new()
	camera_pivot.position = Vector3(0, 1.3, 0)
	player.add_child(camera_pivot)
	camera = Camera3D.new()
	camera.position = Vector3(0, 2.4, 6.5)
	camera.look_at(Vector3.ZERO, Vector3.UP)
	camera_pivot.add_child(camera)
	camera.current = true

func _build_hud() -> void:
	var layer := CanvasLayer.new()
	add_child(layer)
	var panel := PanelContainer.new()
	panel.position = Vector2(18, 18)
	panel.custom_minimum_size = Vector2(360, 92)
	layer.add_child(panel)
	var column := VBoxContainer.new()
	panel.add_child(column)
	hud_label = Label.new()
	hud_label.text = "Explore o vale."
	column.add_child(hud_label)
	counter_label = Label.new()
	column.add_child(counter_label)
	var hint := Label.new()
	hint.text = "PC: WASD + E | Celular: controles na tela"
	column.add_child(hint)
	var controls := HBoxContainer.new()
	controls.set_anchors_preset(Control.PRESET_BOTTOM_WIDE)
	controls.offset_left = 18
	controls.offset_top = -92
	controls.offset_right = -18
	controls.offset_bottom = -18
	controls.alignment = BoxContainer.ALIGNMENT_CENTER
	layer.add_child(controls)
	for item in [["◀","left"],["▲","up"],["▼","down"],["▶","right"]]:
		var b := Button.new()
		b.text = item[0]
		b.custom_minimum_size = Vector2(64,64)
		b.button_down.connect(_set_touch_direction.bind(item[1], true))
		b.button_up.connect(_set_touch_direction.bind(item[1], false))
		controls.add_child(b)
	action_button = Button.new()
	action_button.text = "AÇÃO"
	action_button.custom_minimum_size = Vector2(110,64)
	action_button.pressed.connect(_interact)
	controls.add_child(action_button)

func _set_touch_direction(direction: String, pressed: bool) -> void:
	match direction:
		"left": touch_left = pressed
		"right": touch_right = pressed
		"up": touch_up = pressed
		"down": touch_down = pressed
	move_touch = Vector2(
		float(touch_right) - float(touch_left),
		float(touch_down) - float(touch_up)
	).normalized()

func _unhandled_input(event: InputEvent) -> void:
	if event is InputEventScreenTouch:
		if event.pressed and event.position.x > get_viewport().get_visible_rect().size.x * 0.52:
			look_touch = event.index
			last_look = event.position
		elif not event.pressed and event.index == look_touch:
			look_touch = -1
	elif event is InputEventScreenDrag and event.index == look_touch:
			var delta: Vector2 = event.position - last_look
			camera_pivot.rotation.y -= delta.x * 0.006
			camera_pivot.rotation.x = clamp(camera_pivot.rotation.x - delta.y * 0.004, -0.65, 0.45)
			last_look = event.position
	elif event is InputEventMouseMotion and Input.is_mouse_button_pressed(MOUSE_BUTTON_RIGHT):
		camera_pivot.rotation.y -= event.relative.x * 0.004
		camera_pivot.rotation.x = clamp(camera_pivot.rotation.x - event.relative.y * 0.003, -0.65, 0.45)

func _physics_process(delta: float) -> void:
	if player == null:
		return
	var keys := Input.get_vector("move_left", "move_right", "move_forward", "move_back")
	var input_dir := keys
	if move_touch.length() > 0.05:
		input_dir = move_touch
	var forward := -camera_pivot.global_transform.basis.z
	var right := camera_pivot.global_transform.basis.x
	var direction := (right * input_dir.x + forward * -input_dir.y)
	direction.y = 0
	direction = direction.normalized()
	player.velocity.x = direction.x * SPEED
	player.velocity.z = direction.z * SPEED
	if not player.is_on_floor():
		player.velocity.y -= GRAVITY * delta
	else:
		player.velocity.y = -0.1
	if direction.length() > 0.1:
		player.rotation.y = lerp_angle(player.rotation.y, atan2(-direction.x, -direction.z), delta * 8.0)
	player.move_and_slide()
	if Input.is_action_just_pressed("interact"):
		_interact()

func _interact() -> void:
	var closest: Node3D
	var best := INTERACT_DISTANCE
	for item in get_tree().get_nodes_in_group("symbols"):
		var distance := player.global_position.distance_to(item.global_position)
		if distance < best:
			best = distance
			closest = item
	if closest:
		closest.queue_free()
		symbols += 1
		_update_hud()
		return
	if player.global_position.distance_to(Vector3(0,0,-8.5)) < INTERACT_DISTANCE:
		if symbols >= 3 and not door_open:
			door_open = true
			var door := get_node_or_null("AncientDoor")
			if door:
				door.queue_free()
			hud_label.text = "A torre foi aberta. Entre!"
		elif symbols < 3:
			hud_label.text = "O mecanismo precisa dos três símbolos."
		return
	if door_open and player.global_position.distance_to(Vector3(0,0,-11.3)) < 4.0:
		hud_label.text = "Você encontrou o coração do Vale da Queda."

func _update_hud() -> void:
	counter_label.text = "Símbolos encontrados: %d/3" % symbols
	if symbols == 3:
		hud_label.text = "Todos os símbolos! Ative a alavanca perto da torre."
	else:
		hud_label.text = "Encontre os três símbolos espalhados pelo vale."

func _add_symbol(pos: Vector3, tint: Color, title: String) -> void:
	var pedestal := _add_cylinder(title + " Pedestal", pos + Vector3(0,0.55,0), 0.55, 1.1, Color(0.25,0.24,0.20), true)
	var orb := MeshInstance3D.new()
	var sphere := SphereMesh.new()
	sphere.radius = 0.42
	sphere.height = 0.84
	orb.mesh = sphere
	orb.material_override = _material(tint, true)
	orb.position = pos + Vector3(0,1.65,0)
	add_child(orb)
	orb.add_to_group("symbols")
	orb.set_meta("symbol_title", title)

func _add_tree(pos: Vector3) -> void:
	_add_cylinder("TreeTrunk", pos + Vector3(0,1.0,0), 0.25, 2.0, Color(0.22,0.13,0.08), true)
	var crown := MeshInstance3D.new()
	var mesh := SphereMesh.new()
	mesh.radius = 1.25
	mesh.height = 2.5
	crown.mesh = mesh
	crown.material_override = _material(Color(0.12,0.28,0.14))
	crown.position = pos + Vector3(0,2.6,0)
	add_child(crown)

func _add_box(label: String, pos: Vector3, size: Vector3, tint: Color, collision: bool, yaw := 0.0) -> Node3D:
	var root := StaticBody3D.new() if collision else Node3D.new()
	root.name = label
	root.position = pos
	root.rotation.y = yaw
	add_child(root)
	var mesh_instance := MeshInstance3D.new()
	var mesh := BoxMesh.new()
	mesh.size = size
	mesh_instance.mesh = mesh
	mesh_instance.material_override = _material(tint)
	root.add_child(mesh_instance)
	if collision:
		var col := CollisionShape3D.new()
		var box := BoxShape3D.new()
		box.size = size
		col.shape = box
		root.add_child(col)
	return root

func _add_cylinder(label: String, pos: Vector3, radius: float, height: float, tint: Color, collision: bool) -> Node3D:
	var root := StaticBody3D.new() if collision else Node3D.new()
	root.name = label
	root.position = pos
	add_child(root)
	var mi := MeshInstance3D.new()
	var mesh := CylinderMesh.new()
	mesh.top_radius = radius
	mesh.bottom_radius = radius
	mesh.height = height
	mi.mesh = mesh
	mi.material_override = _material(tint)
	root.add_child(mi)
	if collision:
		var col := CollisionShape3D.new()
		var shape := CylinderShape3D.new()
		shape.radius = radius
		shape.height = height
		col.shape = shape
		root.add_child(col)
	return root

func _material(tint: Color, glow := false) -> StandardMaterial3D:
	var mat := StandardMaterial3D.new()
	mat.albedo_color = tint
	if glow:
		mat.emission_enabled = true
		mat.emission = tint
		mat.emission_energy_multiplier = 1.5
	return mat
