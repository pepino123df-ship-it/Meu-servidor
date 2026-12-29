extends Node3D

@onready var player = $Player
@onready var lbl_objective = $HUD/Control/VBoxContainer/LblObjective
@onready var lbl_counter = $HUD/Control/VBoxContainer/LblCounter
@onready var btn_action = $HUD/Control/TouchControls/BtnAction
@onready var joystick_base = $HUD/Control/TouchControls/JoystickBase
@onready var joystick_stick = $HUD/Control/TouchControls/JoystickBase/JoystickStick

@onready var door = $Environment/Door

var joystick_active: bool = false
var joystick_center: Vector2 = Vector2.ZERO
var max_joystick_radius: float = 50.0

func _ready():
	joystick_center = joystick_base.global_position + joystick_base.size / 2.0
	
	# Gerar floresta procedural simples
	generate_forest()

func generate_forest():
	var rng = RandomNumberGenerator.new()
	rng.seed = 42
	var tree_mesh = CylinderMesh.new()
	tree_mesh.top_radius = 0.5
	tree_mesh.bottom_radius = 0.8
	tree_mesh.height = 4.0
	
	var mat = StandardMaterial3D.new()
	mat.albedo_color = Color(0.1, 0.4, 0.2)
	tree_mesh.material = mat

	for i in range(30):
		var inst = MeshInstance3D.new()
		inst.mesh = tree_mesh
		var x = rng.randf_range(-30.0, 30.0)
		var z = rng.randf_range(10.0, 80.0)
		# Evitar em cima da ponte e torre
		if abs(x) < 4.0:
			continue
		inst.global_position = Vector3(x, 2.0, z)
		add_child(inst)

func _process(delta):
	update_hud()
	check_door()

func update_hud():
	lbl_counter.text = "Simbolos: %d / %d" % [Global.symbols_collected, Global.total_symbols]
	if Global.door_opened:
		lbl_objective.text = "Objetivo: A torre esta aberta! Entre no misterio."
	else:
		lbl_objective.text = "Objetivo: Colete os 3 simbolos e ative a alavanca."

func check_door():
	if Global.door_opened:
		door.position.y = move_toward(door.position.y, 5.0, delta * 2.0)

func _unhandled_input(event):
	# Touch do Joystick Esquerdo
	if event is InputEventScreenTouch:
		if event.pressed:
			if event.position.x < get_viewport().size.x / 2.0:
				joystick_active = true
				joystick_center = event.position
				joystick_base.global_position = joystick_center - joystick_base.size / 2.0
		else:
			joystick_active = false
			joystick_stick.position = joystick_base.size / 2.0 - joystick_stick.size / 2.0
			player.set_joystick_vector(Vector2.ZERO)

	if event is InputEventScreenDrag and joystick_active:
		var diff = event.position - joystick_center
		if diff.length() > max_joystick_radius:
			diff = diff.normalized() * max_joystick_radius
		joystick_stick.position = joystick_base.size / 2.0 + diff - joystick_stick.size / 2.0
		player.set_joystick_vector(diff / max_joystick_radius)

	# Camera touch arrasto direito
	if event is InputEventScreenDrag and not joystick_active:
		if event.position.x >= get_viewport().size.x / 2.0:
			player.camera_pivot.rotation.y -= event.relative.x * 0.005
			player.camera_pivot.rotation.x -= event.relative.y * 0.005
			player.camera_pivot.rotation.x = clamp(player.camera_pivot.rotation.x, deg_to_rad(-60), deg_to_rad(60))

func _on_btn_action_pressed():
	# Interagir com Símbolos ou Alavanca se perto
	var symbols = get_tree().get_nodes_in_group("collectibles")
	for s in symbols:
		if player.global_position.distance_to(s.global_position) < 3.0:
			s.queue_free()
			Global.collect_symbol()
			break
			
	var lever = $Environment/Lever
	if player.global_position.distance_to(lever.global_position) < 3.0:
		if Global.symbols_collected >= Global.total_symbols:
			Global.open_door()
