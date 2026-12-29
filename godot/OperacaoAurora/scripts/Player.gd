extends CharacterBody3D

const SPEED := 6.0
const JUMP_VELOCITY := 4.5
const DODGE_SPEED := 13.0
const MOUSE_SENSITIVITY := 0.0025
var gravity: float = ProjectSettings.get_setting("physics/3d/default_gravity")
var camera_pivot: Node3D
var dodge_timer := 0.0
var emp_cooldown := 0.0
var health := 100

func _ready() -> void:
	var capsule := CapsuleMesh.new()
	capsule.radius = 0.45
	capsule.height = 1.8
	var visual := MeshInstance3D.new()
	visual.mesh = capsule
	var mat := StandardMaterial3D.new()
	mat.albedo_color = Color(0.12, 0.72, 0.88)
	visual.material_override = mat
	visual.position.y = 0.9
	add_child(visual)
	var collision := CollisionShape3D.new()
	var shape := CapsuleShape3D.new()
	shape.radius = 0.45
	shape.height = 1.8
	collision.shape = shape
	collision.position.y = 0.9
	add_child(collision)
	camera_pivot = Node3D.new()
	camera_pivot.position.y = 1.5
	add_child(camera_pivot)
	var camera := Camera3D.new()
	camera.position = Vector3(0, 1.1, 4.5)
	camera.rotation_degrees.x = -12
	camera.current = true
	camera_pivot.add_child(camera)
	_add_input_actions()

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

func _unhandled_input(event: InputEvent) -> void:
	if event is InputEventMouseMotion and Input.mouse_mode == Input.MOUSE_MODE_CAPTURED:
		rotate_y(-event.relative.x * MOUSE_SENSITIVITY)
		camera_pivot.rotate_x(-event.relative.y * MOUSE_SENSITIVITY)
		camera_pivot.rotation.x = clamp(camera_pivot.rotation.x, deg_to_rad(-55), deg_to_rad(35))
	if event.is_action_pressed("ui_cancel"):
		Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
	if event is InputEventMouseButton and event.pressed and Input.mouse_mode == Input.MOUSE_MODE_VISIBLE:
		Input.mouse_mode = Input.MOUSE_MODE_CAPTURED

func _physics_process(delta: float) -> void:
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
		var enemy := get_parent().get_node_or_null("SentinelaNEXUS")
		if enemy and global_position.distance_to(enemy.global_position) < 10.0 and enemy.has_method("disable_temporarily"):
			enemy.disable_temporarily(3.0)
	emp_cooldown = maxf(0.0, emp_cooldown - delta)
	move_and_slide()
