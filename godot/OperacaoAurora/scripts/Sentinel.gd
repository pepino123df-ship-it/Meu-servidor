extends CharacterBody3D

var disabled_timer := 0.0
var patrol_origin := Vector3.ZERO
var direction := 1.0
var health := 3
var body_material: StandardMaterial3D

func _ready() -> void:
	patrol_origin = global_position
	var body_mesh := MeshInstance3D.new()
	var mesh := BoxMesh.new()
	mesh.size = Vector3(1.1, 1.6, 0.8)
	body_mesh.mesh = mesh
	var mat := StandardMaterial3D.new()
	mat.albedo_color = Color(0.85, 0.25, 0.12)
	body_mesh.material_override = mat
	body_material = mat
	body_mesh.position.y = 0.8
	add_child(body_mesh)
	var collision := CollisionShape3D.new()
	var shape := BoxShape3D.new()
	shape.size = Vector3(1.1, 1.6, 0.8)
	collision.shape = shape
	collision.position.y = 0.8
	add_child(collision)
	var eye := MeshInstance3D.new()
	var eye_mesh := BoxMesh.new()
	eye_mesh.size = Vector3(0.55, 0.12, 0.08)
	eye.mesh = eye_mesh
	var eye_mat := StandardMaterial3D.new()
	eye_mat.albedo_color = Color(1, 0.12, 0.08)
	eye.material_override = eye_mat
	eye.position = Vector3(0, 1.15, -0.43)
	add_child(eye)

func disable_temporarily(seconds: float) -> void:
	disabled_timer = seconds
	body_material.albedo_color = Color(0.3, 0.8, 1.0)

func _physics_process(delta: float) -> void:
	if disabled_timer > 0.0:
		disabled_timer -= delta
		if disabled_timer <= 0.0:
			body_material.albedo_color = Color(0.85, 0.25, 0.12)
		return
	var target_x := patrol_origin.x + sin(Time.get_ticks_msec() / 1400.0) * 4.0
	global_position.x = move_toward(global_position.x, target_x, delta * 1.8)
