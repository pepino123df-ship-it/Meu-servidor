extends CharacterBody3D

const PATROL_SPEED := 2.0
const CHASE_SPEED := 3.4
const DETECTION_RANGE := 13.0
var disabled_timer := 0.0
var patrol_origin := Vector3.ZERO
var body_material: StandardMaterial3D
var visual_root: Node3D
var model_animation_player: AnimationPlayer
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
	visual_root = Node3D.new()
	visual_root.name = "NEXUSModelo3D"
	add_child(visual_root)
	var metal := _material(Color(0.19, 0.25, 0.31), 0.28)
	var dark := _material(Color(0.035, 0.055, 0.075), 0.42)
	var red := _material(Color(0.95, 0.055, 0.035), 0.22, true)
	var joint := _material(Color(0.08, 0.12, 0.16), 0.5)
	var torso := BoxMesh.new()
	torso.size = Vector3(0.78, 0.82, 0.42)
	_piece(torso, Vector3(0, 1.13, 0), Vector3.ONE, metal)
	var chest := BoxMesh.new()
	chest.size = Vector3(0.52, 0.48, 0.12)
	_piece(chest, Vector3(0, 1.2, -0.25), Vector3.ONE, dark)
	var core := SphereMesh.new()
	core.radius = 0.13
	core.height = 0.26
	_piece(core, Vector3(0, 1.2, -0.34), Vector3.ONE, red)
	var head := BoxMesh.new()
	head.size = Vector3(0.48, 0.38, 0.4)
	_piece(head, Vector3(0, 1.78, -0.015), Vector3.ONE, dark)
	var sensor := BoxMesh.new()
	sensor.size = Vector3(0.3, 0.075, 0.045)
	_piece(sensor, Vector3(0, 1.8, -0.23), Vector3.ONE, red)
	var antenna := CylinderMesh.new()
	antenna.top_radius = 0.025
	antenna.bottom_radius = 0.04
	antenna.height = 0.34
	_piece(antenna, Vector3(0.17, 2.12, 0), Vector3.ONE, metal)
	var pack := BoxMesh.new()
	pack.size = Vector3(0.56, 0.56, 0.24)
	_piece(pack, Vector3(0, 1.18, 0.32), Vector3.ONE, dark)
	for side in [-1.0, 1.0]:
		var shoulder := BoxMesh.new()
		shoulder.size = Vector3(0.3, 0.32, 0.34)
		_piece(shoulder, Vector3(side * 0.55, 1.42, 0), Vector3.ONE, metal)
		var arm := Node3D.new()
		arm.position = Vector3(side * 0.56, 1.32, 0)
		visual_root.add_child(arm)
		var upper := CapsuleMesh.new()
		upper.radius = 0.13
		upper.height = 0.48
		_piece_at(arm, upper, Vector3(0, -0.24, 0), Vector3.ONE, joint)
		var forearm := BoxMesh.new()
		forearm.size = Vector3(0.24, 0.38, 0.28)
		_piece_at(arm, forearm, Vector3(0, -0.57, -0.015), Vector3.ONE, metal)
		arm_pivots.append(arm)
		var leg := Node3D.new()
		leg.position = Vector3(side * 0.23, 0.72, 0)
		visual_root.add_child(leg)
		var thigh := BoxMesh.new()
		thigh.size = Vector3(0.27, 0.52, 0.3)
		_piece_at(leg, thigh, Vector3(0, -0.25, 0), Vector3.ONE, metal)
		var shin := BoxMesh.new()
		shin.size = Vector3(0.23, 0.36, 0.26)
		_piece_at(leg, shin, Vector3(0, -0.59, 0), Vector3.ONE, joint)
		leg_pivots.append(leg)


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
	var movement_speed := Vector2(velocity.x, velocity.z).length()
	var moving := movement_speed > 0.4
	var desired_animation := "idle"
	if moving:
		desired_animation = "run" if movement_speed > 2.7 else "walk"
	if disabled_timer > 0.0:
		desired_animation = "idle"
	if model_animation_player and model_animation_player.has_animation(desired_animation) and model_animation_player.current_animation != desired_animation:
		model_animation_player.play(desired_animation)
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
