extends CharacterBody3D

@export var speed: float = 5.0
@export var gravity: float = 9.8
@export var mouse_sensitivity: float = 0.005

@onready var camera_pivot: Node3D = $CameraPivot

var touch_joystick_vector: Vector2 = Vector2.ZERO
var look_input: Vector2 = Vector2.ZERO

func _ready():
	Input.mouse_mode = Input.MOUSE_MODE_CAPTURED

func _unhandled_input(event):
	if event is InputEventMouseMotion and Input.mouse_mode == Input.MOUSE_MODE_CAPTURED:
		camera_pivot.rotation.y -= event.relative.x * mouse_sensitivity
		camera_pivot.rotation.x -= event.relative.y * mouse_sensitivity
		camera_pivot.rotation.x = clamp(camera_pivot.rotation.x, deg_to_rad(-60), deg_to_rad(60))

	if event.is_action_pressed("ui_cancel"):
		if Input.mouse_mode == Input.MOUSE_MODE_CAPTURED:
			Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
		else:
			Input.mouse_mode = Input.MOUSE_MODE_CAPTURED

func _physics_process(delta):
	if not is_on_floor():
		velocity.y -= gravity * delta

	var input_dir = Input.get_vector("move_left", "move_right", "move_forward", "move_backward")
	
	if touch_joystick_vector != Vector2.ZERO:
		input_dir = touch_joystick_vector

	var direction = (camera_pivot.transform.basis * Vector3(input_dir.x, 0, -input_dir.y)).normalized()
	direction.y = 0

	if direction != Vector3.ZERO:
		velocity.x = direction.x * speed
		velocity.z = direction.z * speed
		look_at(global_position + direction, Vector3.UP)
	else:
		velocity.x = move_toward(velocity.x, 0, speed)
		velocity.z = move_toward(velocity.z, 0, speed)

	move_and_slide()

func set_joystick_vector(vec: Vector2):
	touch_joystick_vector = vec
