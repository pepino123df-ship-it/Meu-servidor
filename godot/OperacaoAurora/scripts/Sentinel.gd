extends CharacterBody3D

var disabled_timer := 0.0
var patrol_origin := Vector3.ZERO
var body_material: StandardMaterial3D

func _ready() -> void:
	patrol_origin = global_position
	_build_robot_visual()
	var collision := CollisionShape3D.new()
	var shape := CapsuleShape3D.new()
	shape.radius = 0.48
	shape.height = 1.9
	collision.shape = shape
	collision.position.y = 0.95
	add_child(collision)

func _build_robot_visual() -> void:
	body_material = _material(Color(0.2, 0.25, 0.31), 0.42)
	var armor := _material(Color(0.72, 0.19, 0.12), 0.38)
	var dark := _material(Color(0.035, 0.055, 0.075), 0.72)
	var red_glow := _material(Color(1.0, 0.035, 0.02), 0.22, true)
	_piece(CapsuleMesh.new(), Vector3(0, 1.05, 0), Vector3(0.8, 0.9, 0.55), body_material)
	_piece(SphereMesh.new(), Vector3(0, 1.78, 0), Vector3(0.48, 0.38, 0.42), dark)
	_piece(BoxMesh.new(), Vector3(0, 1.78, -0.205), Vector3(0.52, 0.13, 0.07), red_glow)
	for side in [-1.0, 1.0]:
		_piece(SphereMesh.new(), Vector3(side * 0.48, 1.45, 0), Vector3(0.34, 0.32, 0.34), armor)
		_piece(CapsuleMesh.new(), Vector3(side * 0.55, 1.02, 0), Vector3(0.25, 0.7, 0.25), dark)
		_piece(BoxMesh.new(), Vector3(side * 0.55, 0.62, -0.04), Vector3(0.28, 0.24, 0.3), armor)
		_piece(CapsuleMesh.new(), Vector3(side * 0.22, 0.36, 0), Vector3(0.27, 0.68, 0.28), dark)
		_piece(BoxMesh.new(), Vector3(side * 0.22, 0.1, -0.1), Vector3(0.34, 0.18, 0.44), armor)
	_piece(BoxMesh.new(), Vector3(0, 1.08, -0.3), Vector3(0.32, 0.34, 0.1), armor)
	var core := OmniLight3D.new()
	core.position = Vector3(0, 1.15, -0.42)
	core.light_color = Color(1.0, 0.08, 0.025)
	core.light_energy = 0.8
	core.omni_range = 3.0
	add_child(core)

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
	add_child(part)

func disable_temporarily(seconds: float) -> void:
	disabled_timer = seconds
	body_material.albedo_color = Color(0.12, 0.55, 0.72)

func _physics_process(delta: float) -> void:
	if disabled_timer > 0.0:
		disabled_timer -= delta
		if disabled_timer <= 0.0:
			body_material.albedo_color = Color(0.2, 0.25, 0.31)
		return
	var target_x := patrol_origin.x + sin(Time.get_ticks_msec() / 1400.0) * 4.0
	global_position.x = move_toward(global_position.x, target_x, delta * 1.8)
