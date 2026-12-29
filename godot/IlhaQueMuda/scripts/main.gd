extends Node3D

var player: CharacterBody3D
var camera: Camera3D
var hud_label: Label
var collected := 0
var move_flags := {"forward": false, "back": false, "left": false, "right": false}
var finished := false
var crystal_positions := [Vector3(-5, 1.1, -3), Vector3(5, 1.1, -5), Vector3(4, 1.1, 5)]

func _ready() -> void:
    _build_world()
    _build_player()
    _build_crystals()
    _build_ui()
    _update_hud()

func _process(delta: float) -> void:
    if player == null:
        return
    var target := player.global_position + Vector3(0, 8, 11)
    camera.global_position = camera.global_position.lerp(target, min(delta * 4.0, 1.0))
    camera.look_at(player.global_position + Vector3(0, 0.8, 0), Vector3.UP)
    _check_crystals()
    if collected >= 3 and player.global_position.distance_to(Vector3(0, 0, -10)) < 4.0 and not finished:
        finished = true
        hud_label.text = "FAROL ACESO! Você conseguiu pedir ajuda. Toque em REINICIAR para jogar novamente."

func _physics_process(_delta: float) -> void:
    if player == null or finished:
        return
    var direction := Vector3.ZERO
    if Input.is_key_pressed(KEY_W) or Input.is_key_pressed(KEY_UP) or move_flags["forward"]:
        direction.z -= 1.0
    if Input.is_key_pressed(KEY_S) or Input.is_key_pressed(KEY_DOWN) or move_flags["back"]:
        direction.z += 1.0
    if Input.is_key_pressed(KEY_A) or Input.is_key_pressed(KEY_LEFT) or move_flags["left"]:
        direction.x -= 1.0
    if Input.is_key_pressed(KEY_D) or Input.is_key_pressed(KEY_RIGHT) or move_flags["right"]:
        direction.x += 1.0
    direction = direction.normalized()
    player.velocity.x = direction.x * 5.0
    player.velocity.z = direction.z * 5.0
    player.velocity.y = 0.0
    player.move_and_slide()

func _build_world() -> void:
    var world_env := WorldEnvironment.new()
    var environment := Environment.new()
    environment.background_mode = Environment.BG_SKY
    environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
    environment.ambient_light_color = Color(0.72, 0.82, 0.9)
    environment.ambient_light_energy = 0.8
    world_env.environment = environment
    add_child(world_env)

    var sun := DirectionalLight3D.new()
    sun.rotation_degrees = Vector3(-55, -25, 0)
    sun.light_energy = 1.2
    add_child(sun)

    _add_box("Island", Vector3(0, -0.5, 0), Vector3(24, 1, 24), Color(0.82, 0.7, 0.43), true)
    _add_box("Sea", Vector3(0, -1.2, 0), Vector3(200, 0.2, 200), Color(0.12, 0.48, 0.68), false)

    # A simple path leading from the beach to the lighthouse.
    _add_box("Path", Vector3(0, 0.03, -4), Vector3(3.2, 0.08, 12), Color(0.65, 0.55, 0.37), false)
    _add_box("Shelter", Vector3(-7, 1.2, 1), Vector3(3.2, 2.4, 3.0), Color(0.42, 0.29, 0.19), true)
    _add_box("ShelterDoor", Vector3(-7, 0.9, -0.56), Vector3(0.9, 1.8, 0.12), Color(0.2, 0.13, 0.1), false)

    _add_cylinder("Lighthouse", Vector3(0, 2.0, -10), 1.25, 4.0, Color(0.88, 0.86, 0.76), true)
    _add_cylinder("LanternRoom", Vector3(0, 4.35, -10), 1.0, 0.7, Color(0.25, 0.42, 0.48), false)
    _add_cone("LighthouseRoof", Vector3(0, 5.2, -10), 1.25, 1.2, Color(0.65, 0.16, 0.12))

    for i in range(12):
        var x := -10.0 + float((i * 7) % 20)
        var z := -9.0 + float((i * 11) % 18)
        if Vector2(x, z).length() > 3.0 and Vector2(x, z - 10).length() > 2.8:
            _add_tree(Vector3(x, 0, z))

func _build_player() -> void:
    player = CharacterBody3D.new()
    player.name = "Player"
    player.position = Vector3(0, 0.15, 7)
    var shape := CollisionShape3D.new()
    var capsule := CapsuleShape3D.new()
    capsule.radius = 0.42
    capsule.height = 1.5
    shape.shape = capsule
    shape.position.y = 0.75
    player.add_child(shape)

    var body_mesh := MeshInstance3D.new()
    var mesh := CapsuleMesh.new()
    mesh.radius = 0.42
    mesh.height = 1.5
    body_mesh.mesh = mesh
    body_mesh.position.y = 0.75
    body_mesh.material_override = _material(Color(0.18, 0.35, 0.78))
    player.add_child(body_mesh)
    add_child(player)

    camera = Camera3D.new()
    camera.position = Vector3(0, 8, 18)
    add_child(camera)
    camera.current = true
    camera.look_at(player.global_position, Vector3.UP)

func _build_crystals() -> void:
    for i in range(crystal_positions.size()):
        var crystal := MeshInstance3D.new()
        crystal.name = "FarolPeca" + str(i + 1)
        var mesh := SphereMesh.new()
        mesh.radius = 0.48
        mesh.height = 0.96
        crystal.mesh = mesh
        crystal.position = crystal_positions[i]
        crystal.material_override = _material(Color(0.15, 0.95, 1.0))
        add_child(crystal)

func _check_crystals() -> void:
    for node in get_children():
        if node is MeshInstance3D and node.name.begins_with("FarolPeca"):
            if player.global_position.distance_to(node.global_position) < 1.5:
                node.queue_free()
                collected += 1
                _update_hud()

func _build_ui() -> void:
    var layer := CanvasLayer.new()
    add_child(layer)
    var root := Control.new()
    root.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
    layer.add_child(root)

    hud_label = Label.new()
    hud_label.position = Vector2(20, 18)
    hud_label.size = Vector2(900, 70)
    hud_label.add_theme_font_size_override("font_size", 25)
    hud_label.add_theme_color_override("font_color", Color.WHITE)
    hud_label.add_theme_color_override("font_shadow_color", Color.BLACK)
    hud_label.add_theme_constant_override("shadow_offset_x", 2)
    hud_label.add_theme_constant_override("shadow_offset_y", 2)
    root.add_child(hud_label)

    _make_move_button(root, "▲", "forward", Vector2(28, -205))
    _make_move_button(root, "▼", "back", Vector2(28, -105))
    _make_move_button(root, "◀", "left", Vector2(128, -105))
    _make_move_button(root, "▶", "right", Vector2(128, -205))

    var restart := Button.new()
    restart.text = "REINICIAR"
    restart.position = Vector2(-145, -100)
    restart.set_anchors_preset(Control.PRESET_BOTTOM_RIGHT)
    restart.size = Vector2(125, 62)
    restart.add_theme_font_size_override("font_size", 18)
    restart.pressed.connect(_restart_game)
    root.add_child(restart)

func _make_move_button(root: Control, caption: String, key: String, offset: Vector2) -> void:
    var button := Button.new()
    button.text = caption
    button.set_anchors_preset(Control.PRESET_BOTTOM_LEFT)
    button.position = offset
    button.size = Vector2(88, 82)
    button.add_theme_font_size_override("font_size", 28)
    button.button_down.connect(func(): move_flags[key] = true)
    button.button_up.connect(func(): move_flags[key] = false)
    root.add_child(button)

func _update_hud() -> void:
    if hud_label:
        hud_label.text = "A ILHA QUE MUDA   |   Peças do farol: %d/3" % collected

func _restart_game() -> void:
    get_tree().reload_current_scene()

func _add_box(label: String, pos: Vector3, dimensions: Vector3, color: Color, collision: bool) -> void:
    var body: Node3D
    if collision:
        body = StaticBody3D.new()
    else:
        body = Node3D.new()
    body.name = label
    body.position = pos
    var instance := MeshInstance3D.new()
    var mesh := BoxMesh.new()
    mesh.size = dimensions
    instance.mesh = mesh
    instance.material_override = _material(color)
    body.add_child(instance)
    if collision:
        var collider := CollisionShape3D.new()
        var box := BoxShape3D.new()
        box.size = dimensions
        collider.shape = box
        body.add_child(collider)
    add_child(body)

func _add_cylinder(label: String, pos: Vector3, radius: float, height: float, color: Color, collision: bool) -> void:
    var body: Node3D = StaticBody3D.new() if collision else Node3D.new()
    body.name = label
    body.position = pos
    var instance := MeshInstance3D.new()
    var mesh := CylinderMesh.new()
    mesh.top_radius = radius
    mesh.bottom_radius = radius
    mesh.height = height
    instance.mesh = mesh
    instance.material_override = _material(color)
    body.add_child(instance)
    if collision:
        var collider := CollisionShape3D.new()
        var shape := CylinderShape3D.new()
        shape.radius = radius
        shape.height = height
        collider.shape = shape
        body.add_child(collider)
    add_child(body)

func _add_cone(label: String, pos: Vector3, radius: float, height: float, color: Color) -> void:
    var instance := MeshInstance3D.new()
    var mesh := CylinderMesh.new()
    mesh.top_radius = 0.0
    mesh.bottom_radius = radius
    mesh.height = height
    instance.mesh = mesh
    instance.position = pos
    instance.name = label
    instance.material_override = _material(color)
    add_child(instance)

func _add_tree(pos: Vector3) -> void:
    _add_cylinder("TreeTrunk", pos + Vector3(0, 1, 0), 0.22, 2.0, Color(0.32, 0.19, 0.1), true)
    var leaves := MeshInstance3D.new()
    var mesh := SphereMesh.new()
    mesh.radius = 1.15
    mesh.height = 2.3
    leaves.mesh = mesh
    leaves.position = pos + Vector3(0, 2.5, 0)
    leaves.material_override = _material(Color(0.13, 0.39, 0.2))
    add_child(leaves)

func _material(color: Color) -> StandardMaterial3D:
    var material := StandardMaterial3D.new()
    material.albedo_color = color
    return material
