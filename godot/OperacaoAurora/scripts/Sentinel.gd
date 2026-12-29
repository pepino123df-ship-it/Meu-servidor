extends CharacterBody3D

const MODELOS_3D = preload("res://scripts/Modelos3D.gd")

const PATROL_SPEED := 2.0
const CHASE_SPEED := 3.4
const DETECTION_RANGE := 13.0
var disabled_timer := 0.0
var patrol_origin := Vector3.ZERO
var body_material: StandardMaterial3D
var visual_root: Node3D
var player: CharacterBody3D
var gravity: float = ProjectSettings.get_setting("physics/3d/default_gravity")
var animation_clock := 0.0
var arm_pivots: Array[Node3D] = []
var leg_pivots: Array[Node3D] = []

func _ready() -> void:
	patrol_origin = global_position
	player = get_parent().get_node_or_null("RaviCosta") as CharacterBody3D
	_build_robot_visual()
	var collision := CollisionShape3D.new()
	var shape := CapsuleShape3D.new()
	shape.radius = 0.48
	shape.height = 1.9
	collision.shape = shape
	collision.position.y = 0.95
	add_child(collision)

func _build_robot_visual() -> void:
	visual_root = MODELOS_3D.carregar_nexus()
	if visual_root:
		visual_root.name = "Modelo3DNEXUS"
		add_child(visual_root)
		return
	visual_root = Node3D.new()
	visual_root.name = "NEXUSVisualAnimado"
	add_child(visual_root)
	body_material = _material(Color(0.2, 0.25, 0.31), 0.42)
	var armor := _material(Color(0.72, 0.19, 0.12), 0.38)
	var dark := _material(Color(0.035, 0.055, 0.075), 0.72)
	var red_glow := _material(Color(1.0, 0.035, 0.02), 0.22, true)
	_piece(CapsuleMesh.new(), Vector3(0, 1.05, 0), Vector3(0.8, 0.9, 0.55), body_material)
	_piece(SphereMesh.new(), Vector3(0, 1.78, 0), Vector3(0.48, 0.38, 0.42), dark)
	_piece(BoxMesh.new(), Vector3(0, 1.78, -0.205), Vector3(0.52, 0.13, 0.07), red_glow)
	for side in [-1.0, 1.0]:
		_piece(SphereMesh.new(), Vector3(side * 0.48, 1.45, 0), Vector3(0.34, 0.32, 0.34), armor)
		var arm := Node3D.new()
		arm.position = Vector3(side * 0.55, 1.32, 0)
		visual_root.add_child(arm)
		arm_pivots.append(arm)
		_piece_at(arm, CapsuleMesh.new(), Vector3(0, -0.23, 0), Vector3(0.25, 0.35, 0.25), dark)
		_piece_at(arm, BoxMesh.new(), Vector3(0, -0.55, -0.04), Vector3(0.28, 0.24, 0.3), armor)
		var leg := Node3D.new()
		leg.position = Vector3(side * 0.22, 0.58, 0)
		visual_root.add_child(leg)
		leg_pivots.append(leg)
		_piece_at(leg, CapsuleMesh.new(), Vector3(0, -0.19, 0), Vector3(0.27, 0.3, 0.28), dark)
		_piece_at(leg, BoxMesh.new(), Vector3(0, -0.47, -0.1), Vector3(0.34, 0.18, 0.44), armor)
	_piece(BoxMesh.new(), Vector3(0, 1.08, -0.3), Vector3(0.32, 0.34, 0.1), armor)
	var core := OmniLight3D.new()
	core.position = Vector3(0, 1.15, -0.42)
	core.light_color = Color(1.0, 0.08, 0.025)
	core.light_energy = 0.8
	core.omni_range = 3.0
	visual_root.add_child(core)

func _material(color: Color, roughness: float, emission := false) -> StandardMaterial3D:
	var mat := StandardMaterial3D.new()
	mat.albedo_color = color
	mat.roughness = roughness
	if emission:
		mat.emission_enabled = true
		mat.emission = color
		mat.emission_energy_multiplier = 2.0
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

func _set_visual_emp(active: bool) -> void:
	if visual_root:
		var overlay: StandardMaterial3D = null
		if active:
			overlay = StandardMaterial3D.new()
			overlay.albedo_color = Color(0.12, 0.65, 0.9, 0.72)
			overlay.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
			overlay.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		for node in visual_root.find_children("*", "GeometryInstance3D", true, false):
			var geometry := node as GeometryInstance3D
			geometry.material_overlay = overlay
	elif body_material:
		body_material.albedo_color = Color(0.12, 0.25, 0.31) if active else Color(0.2, 0.25, 0.31)

func disable_temporarily(seconds: float) -> void:
	disabled_timer = seconds
	_set_visual_emp(true)


func _process(delta: float) -> void:
	if visual_root == null:
		return
	animation_clock += delta
	var moving := Vector2(velocity.x, velocity.z).length() > 0.4
	var stride := sin(animation_clock * (8.0 if moving else 1.6)) * (0.48 if moving else 0.025)
	for i in range(arm_pivots.size()):
		arm_pivots[i].rotation.x = stride * (0.8 if i == 0 else -0.8)
	for i in range(leg_pivots.size()):
		leg_pivots[i].rotation.x = stride * (1.0 if i == 0 else -1.0)
	visual_root.position.y = sin(animation_clock * (7.5 if moving else 2.2)) * (0.045 if moving else 0.025)
	if disabled_timer > 0.0:
		visual_root.rotation.z = lerpf(visual_root.rotation.z, 0.0, minf(delta * 5.0, 1.0))
	else:
		var target_tilt := sin(animation_clock * 3.0) * 0.035
		visual_root.rotation.z = lerpf(visual_root.rotation.z, target_tilt, minf(delta * 3.0, 1.0))

func _physics_process(delta: float) -> void:
	if not is_on_floor():
		velocity.y -= gravity * delta
	if disabled_timer > 0.0:
		disabled_timer -= delta
		velocity.x = move_toward(velocity.x, 0.0, delta * 8.0)
		velocity.z = move_toward(velocity.z, 0.0, delta * 8.0)
		if disabled_timer <= 0.0:
			_set_visual_emp(false)
		move_and_slide()
		return
	if player == null or int(player.get("health")) <= 0:
		_patrol(delta)
		move_and_slide()
		return
	var offset := player.global_position - global_position
	offset.y = 0.0
	if offset.length() <= DETECTION_RANGE:
		if offset.length() > 1.45:
			var chase_direction := offset.normalized()
			velocity.x = chase_direction.x * CHASE_SPEED
			velocity.z = chase_direction.z * CHASE_SPEED
			look_at(Vector3(player.global_position.x, global_position.y, player.global_position.z), Vector3.UP)
		else:
			velocity.x = move_toward(velocity.x, 0.0, delta * 8.0)
			velocity.z = move_toward(velocity.z, 0.0, delta * 8.0)
	else:
		_patrol(delta)
	move_and_slide()

func _patrol(delta: float) -> void:
	var target_x := patrol_origin.x + sin(Time.get_ticks_msec() / 1400.0) * 4.0
	var patrol_direction := signf(target_x - global_position.x)
	velocity.x = patrol_direction * PATROL_SPEED
	velocity.z = move_toward(velocity.z, 0.0, delta * 5.0)
	if absf(target_x - global_position.x) > 0.2:
		rotation.y = 0.0 if patrol_direction > 0.0 else PI
