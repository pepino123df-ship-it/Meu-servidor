extends CharacterBody3D

const PATROL_SPEED := 1.8
const CHASE_SPEED := 3.1
const DETECTION_RANGE := 15.0
var disabled_timer := 0.0
var patrol_origin := Vector3.ZERO
var visual_root: Node3D
var player: CharacterBody3D
var gravity: float = ProjectSettings.get_setting("physics/3d/default_gravity")
var animation_clock := 0.0
var arm_pivots: Array[Node3D] = []
var leg_pivots: Array[Node3D] = []
var armor_material: StandardMaterial3D
var dark_material: StandardMaterial3D
var optic_material: StandardMaterial3D
var core_material: StandardMaterial3D
var emp_overlay: StandardMaterial3D

func _ready() -> void:
	patrol_origin = global_position
	player = get_parent().get_node_or_null("RaviCosta") as CharacterBody3D
	_build_robot_visual()
	var collision := CollisionShape3D.new()
	var shape := CapsuleShape3D.new()
	shape.radius = 0.48
	shape.height = 2.05
	collision.shape = shape
	collision.position.y = 1.02
	add_child(collision)

func _mat(color: Color, metallic: float, roughness: float, emission := Color.BLACK) -> StandardMaterial3D:
	var material := StandardMaterial3D.new()
	material.albedo_color = color
	material.metallic = metallic
	material.roughness = roughness
	if emission != Color.BLACK:
		material.emission_enabled = true
		material.emission = emission
		material.emission_energy_multiplier = 2.0
	return material

func _mesh(parent: Node3D, mesh: Mesh, position: Vector3, scale_value: Vector3, material: Material, part_name: String) -> void:
	var instance := MeshInstance3D.new()
	instance.name = part_name
	instance.mesh = mesh
	instance.position = position
	instance.scale = scale_value
	instance.material_override = material
	instance.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON
	parent.add_child(instance)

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

func _build_robot_visual() -> void:
	visual_root = Node3D.new()
	visual_root.name = "NEXUS_Mecha"
	visual_root.rotation.y = PI
	add_child(visual_root)
	armor_material = _mat(Color(0.28, 0.34, 0.39), 0.82, 0.26)
	dark_material = _mat(Color(0.035, 0.055, 0.07), 0.68, 0.32)
	optic_material = _mat(Color(0.03, 0.45, 0.62), 0.5, 0.18, Color(0.015, 0.42, 0.8))
	core_material = _mat(Color(0.12, 0.72, 0.88), 0.45, 0.2, Color(0.03, 0.65, 1.0))

	# Unidade robótica pesada: ombros largos, placas sobrepostas e núcleo de energia.
	_box(visual_root, Vector3(0, 1.24, 0), Vector3(0.82, 0.82, 0.48), armor_material, "Torso_blindado")
	_box(visual_root, Vector3(0, 1.28, 0.255), Vector3(0.58, 0.48, 0.08), dark_material, "Painel_frontal")
	_sphere(visual_root, Vector3(0, 1.3, 0.315), Vector3(0.17, 0.17, 0.07), core_material, "Nucleo_central")
	_box(visual_root, Vector3(0, 1.79, 0), Vector3(0.52, 0.38, 0.42), dark_material, "Cabeca_sensor")
	_box(visual_root, Vector3(0, 1.8, 0.225), Vector3(0.4, 0.12, 0.055), armor_material, "Moldura_sensor")
	_box(visual_root, Vector3(0, 1.8, 0.265), Vector3(0.31, 0.055, 0.045), optic_material, "Faixa_optica")
	_box(visual_root, Vector3(0, 0.78, 0), Vector3(0.55, 0.2, 0.38), dark_material, "Quadril_mecanico")
	_box(visual_root, Vector3(0, 1.72, -0.29), Vector3(0.48, 0.42, 0.2), dark_material, "Modulo_sensor_traseiro")
	for side in [-1.0, 1.0]:
		var shoulder := Node3D.new()
		shoulder.position = Vector3(side * 0.48, 1.54, 0)
		visual_root.add_child(shoulder)
		arm_pivots.append(shoulder)
		_box(shoulder, Vector3(0, 0, 0), Vector3(0.36, 0.34, 0.42), armor_material, "Ombro_exoesqueleto")
		_capsule(shoulder, Vector3(0, -0.28, 0), 0.13, 0.5, dark_material, "Junta_braco")
		_box(shoulder, Vector3(0, -0.52, 0.015), Vector3(0.28, 0.36, 0.34), armor_material, "Antebraco_placado")
		_box(shoulder, Vector3(0, -0.72, 0.05), Vector3(0.3, 0.16, 0.3), dark_material, "Mao_mecanica")
		_box(shoulder, Vector3(0, -0.52, 0.195), Vector3(0.17, 0.045, 0.035), optic_material, "Indicador_braco")
		var hip := Node3D.new()
		hip.position = Vector3(side * 0.2, 0.72, 0)
		visual_root.add_child(hip)
		leg_pivots.append(hip)
		_box(hip, Vector3(0, -0.18, 0), Vector3(0.3, 0.42, 0.34), armor_material, "Coxa_mecanica")
		_sphere(hip, Vector3(0, -0.42, 0), Vector3(0.16, 0.15, 0.16), dark_material, "Junta_joelho")
		_box(hip, Vector3(0, -0.65, 0), Vector3(0.26, 0.42, 0.3), armor_material, "Canela_blindada")
		_box(hip, Vector3(0, -0.89, 0.09), Vector3(0.34, 0.18, 0.46), dark_material, "Pe_magnetico")
		_box(hip, Vector3(0, -0.83, 0.31), Vector3(0.23, 0.06, 0.035), optic_material, "Luz_bota")
	for i in range(3):
		_box(visual_root, Vector3(-0.18 + float(i) * 0.18, 1.57, -0.255), Vector3(0.08, 0.46, 0.08), dark_material, "Dissipador_%d" % i)
	_box(visual_root, Vector3(0, 0.94, 0.28), Vector3(0.48, 0.08, 0.04), optic_material, "Barra_identificacao")

func _set_visual_emp(active: bool) -> void:
	if not visual_root:
		return
	if active and emp_overlay == null:
		emp_overlay = StandardMaterial3D.new()
		emp_overlay.albedo_color = Color(0.12, 0.52, 0.72, 0.58)
		emp_overlay.emission_enabled = true
		emp_overlay.emission = Color(0.02, 0.32, 0.65)
		emp_overlay.emission_energy_multiplier = 1.8
		emp_overlay.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	for node in visual_root.find_children("*", "GeometryInstance3D", true, false):
		var geometry := node as GeometryInstance3D
		geometry.material_overlay = emp_overlay if active else null

func disable_temporarily(seconds: float) -> void:
	disabled_timer = seconds
	_set_visual_emp(true)

func _process(delta: float) -> void:
	animation_clock += delta
	var speed := Vector2(velocity.x, velocity.z).length()
	var moving := speed > 0.35 and disabled_timer <= 0.0
	var stride := sin(animation_clock * (7.0 if moving else 1.4)) * (0.34 if moving else 0.012)
	for i in range(arm_pivots.size()):
		arm_pivots[i].rotation.x = stride * (0.65 if i == 0 else -0.65)
	for i in range(leg_pivots.size()):
		leg_pivots[i].rotation.x = stride * (0.8 if i == 0 else -0.8)
	visual_root.position.y = 0.26 + sin(animation_clock * (6.8 if moving else 2.0)) * (0.035 if moving else 0.012)
	if disabled_timer > 0.0:
		visual_root.rotation.z = lerpf(visual_root.rotation.z, 0.0, minf(delta * 5.0, 1.0))
	else:
		var idle_tilt := sin(animation_clock * 2.2) * 0.018
		visual_root.rotation.z = lerpf(visual_root.rotation.z, idle_tilt, minf(delta * 3.0, 1.0))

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
		if offset.length() > 1.55:
			var direction := offset.normalized()
			velocity.x = direction.x * CHASE_SPEED
			velocity.z = direction.z * CHASE_SPEED
			look_at(Vector3(player.global_position.x, global_position.y, player.global_position.z), Vector3.UP)
		else:
			velocity.x = move_toward(velocity.x, 0.0, delta * 8.0)
			velocity.z = move_toward(velocity.z, 0.0, delta * 8.0)
	else:
		_patrol(delta)
	move_and_slide()

func _patrol(delta: float) -> void:
	var target_x := patrol_origin.x + sin(Time.get_ticks_msec() / 1400.0) * 4.0
	var direction := signf(target_x - global_position.x)
	velocity.x = direction * PATROL_SPEED
	velocity.z = move_toward(velocity.z, 0.0, delta * 5.0)
	if absf(target_x - global_position.x) > 0.2:
		rotation.y = 0.0 if direction > 0.0 else PI
