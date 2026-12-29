extends Node3D

const WALK_SPEED := 4.2
const LOOK_SENSITIVITY := 0.003
const INTERACT_DISTANCE := 2.8

var player: CharacterBody3D
var camera: Camera3D
var key_node: Node3D
var exit_door: Node3D
var shadow_figure: Node3D
var has_key := false
var ending_shown := false
var touch_move := Vector2.ZERO
var look_finger := -1
var move_finger := -1
var last_look := Vector2.ZERO
var pitch := 0.0

var status_label: Label
var hint_label: Label
var touch_hint: Label
var ending_panel: PanelContainer

func _ready() -> void:
    _build_world()
    _build_player()
    _build_ui()
    Input.mouse_mode = Input.MOUSE_MODE_VISIBLE

func _build_world() -> void:
    var env := WorldEnvironment.new()
    var environment := Environment.new()
    environment.background_mode = Environment.BG_COLOR
    environment.background_color = Color(0.018, 0.023, 0.035)
    environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
    environment.ambient_light_color = Color(0.38, 0.42, 0.52)
    environment.ambient_light_energy = 0.55
    env.environment = environment
    add_child(env)

    var sun := DirectionalLight3D.new()
    sun.rotation_degrees = Vector3(-48, -25, 0)
    sun.light_energy = 0.28
    sun.shadow_enabled = true
    add_child(sun)

    _make_box("Piso", Vector3(0, -0.25, 0), Vector3(20, 0.5, 24), Color(0.19, 0.16, 0.14))
    _make_box("Teto", Vector3(0, 4.2, 0), Vector3(20, 0.4, 24), Color(0.10, 0.095, 0.09))
    _make_box("Parede esquerda", Vector3(-10, 2, 0), Vector3(0.4, 4, 24), Color(0.28, 0.24, 0.21))
    _make_box("Parede direita", Vector3(10, 2, 0), Vector3(0.4, 4, 24), Color(0.28, 0.24, 0.21))
    _make_box("Parede fundo esquerda", Vector3(-5.7, 2, -12), Vector3(8.6, 4, 0.4), Color(0.25, 0.22, 0.20))\n    _make_box("Parede fundo direita", Vector3(5.7, 2, -12), Vector3(8.6, 4, 0.4), Color(0.25, 0.22, 0.20))\n    _make_box("Parede acima da saida", Vector3(0, 3.55, -12), Vector3(3.0, 0.9, 0.4), Color(0.25, 0.22, 0.20))
    _make_box("Parede entrada", Vector3(0, 2, 12), Vector3(20, 4, 0.4), Color(0.25, 0.22, 0.20))

    # Divisórias que formam a recepção e o corredor.
    _make_box("Divisoria recepcao A", Vector3(-5.8, 2, 3.0), Vector3(0.35, 4, 9), Color(0.24, 0.20, 0.18))
    _make_box("Divisoria recepcao B", Vector3(5.8, 2, 3.0), Vector3(0.35, 4, 9), Color(0.24, 0.20, 0.18))
    _make_box("Balcao", Vector3(-3.8, 0.65, 1.0), Vector3(3.2, 1.3, 1.0), Color(0.20, 0.095, 0.055))
    _make_box("Tapete", Vector3(0, 0.015, 1.5), Vector3(4.2, 0.03, 5.0), Color(0.28, 0.035, 0.035))

    for z in [-7.0, -2.0, 3.0, 8.0]:
        var lamp := OmniLight3D.new()
        lamp.position = Vector3(0, 3.5, z)
        lamp.light_color = Color(1.0, 0.72, 0.46)
        lamp.light_energy = 0.8
        lamp.omni_range = 8.0
        add_child(lamp)
        _make_box("Luminaria", Vector3(0, 3.92, z), Vector3(1.2, 0.12, 0.35), Color(0.78, 0.58, 0.34))

    # Portas decorativas nos quartos laterais.
    for side in [-1, 1]:
        for z in [-7.0, -2.0]:
            var door := _make_box("Porta de quarto", Vector3(side * 9.72, 1.25, z), Vector3(0.12, 2.5, 2.0), Color(0.16, 0.075, 0.045), false)
            door.rotation_degrees.y = 0

    # Chave visível no balcão.
    key_node = Node3D.new()
    key_node.position = Vector3(-3.8, 1.55, 0.75)
    add_child(key_node)
    var key_mesh := MeshInstance3D.new()
    var key_shape := CylinderMesh.new()
    key_shape.top_radius = 0.07
    key_shape.bottom_radius = 0.07
    key_shape.height = 0.55
    key_mesh.mesh = key_shape
    key_mesh.rotation_degrees.z = 90
    key_mesh.material_override = _mat(Color(0.95, 0.72, 0.22), 0.65, 0.25)
    key_node.add_child(key_mesh)
    var key_ring := MeshInstance3D.new()
    var ring := TorusMesh.new()
    ring.inner_radius = 0.10
    ring.outer_radius = 0.16
    key_ring.mesh = ring
    key_ring.position = Vector3(-0.32, 0, 0)
    key_ring.material_override = _mat(Color(0.95, 0.72, 0.22), 0.65, 0.25)
    key_node.add_child(key_ring)

    exit_door = _make_box("Porta de saida", Vector3(0, 1.5, -11.72), Vector3(2.2, 3.0, 0.18), Color(0.12, 0.055, 0.035), true)
    _make_box("Placa saida", Vector3(0, 3.35, -11.55), Vector3(1.4, 0.28, 0.08), Color(0.48, 0.12, 0.08), false)

    # Silhueta distante: elemento de suspense, sem combate.
    shadow_figure = Node3D.new()
    shadow_figure.position = Vector3(0, 0, -6.5)
    add_child(shadow_figure)
    var body := MeshInstance3D.new()
    var capsule := CapsuleMesh.new()
    capsule.radius = 0.38
    capsule.height = 1.9
    body.mesh = capsule
    body.position.y = 0.95
    body.material_override = _mat(Color(0.025, 0.025, 0.04), 0.0, 0.95)
    shadow_figure.add_child(body)
    var head := MeshInstance3D.new()
    var sphere := SphereMesh.new()
    sphere.radius = 0.27
    head.mesh = sphere
    head.position.y = 2.0
    head.material_override = _mat(Color(0.018, 0.018, 0.028), 0.0, 1.0)
    shadow_figure.add_child(head)

func _build_player() -> void:
    player = CharacterBody3D.new()
    player.name = "Jogador"
    player.position = Vector3(0, 0.15, 8.0)
    add_child(player)

    var shape := CollisionShape3D.new()
    var capsule := CapsuleShape3D.new()
    capsule.radius = 0.34
    capsule.height = 1.7
    shape.shape = capsule
    shape.position.y = 0.85
    player.add_child(shape)

    camera = Camera3D.new()
    camera.position.y = 1.52
    camera.current = true
    camera.fov = 78
    player.add_child(camera)

func _build_ui() -> void:
    var layer := CanvasLayer.new()
    add_child(layer)

    status_label = Label.new()
    status_label.position = Vector2(24, 20)
    status_label.add_theme_font_size_override("font_size", 22)
    status_label.add_theme_color_override("font_color", Color(0.96, 0.88, 0.72))
    status_label.text = "A POUSADA MISTERIOSA  |  Encontre a chave"
    layer.add_child(status_label)

    hint_label = Label.new()
    hint_label.anchor_left = 0.5
    hint_label.anchor_right = 0.5
    hint_label.anchor_top = 0.82
    hint_label.anchor_bottom = 0.82
    hint_label.offset_left = -260
    hint_label.offset_right = 260
    hint_label.offset_top = -25
    hint_label.offset_bottom = 25
    hint_label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
    hint_label.add_theme_font_size_override("font_size", 20)
    hint_label.add_theme_color_override("font_color", Color(1, 0.86, 0.62))
    layer.add_child(hint_label)

    touch_hint = Label.new()
    touch_hint.anchor_left = 0.02
    touch_hint.anchor_top = 0.88
    touch_hint.text = "Arraste a esquerda para andar • arraste a direita para olhar"
    touch_hint.add_theme_font_size_override("font_size", 15)
    touch_hint.add_theme_color_override("font_color", Color(0.82, 0.82, 0.82, 0.8))
    layer.add_child(touch_hint)

    var interact_button := Button.new()
    interact_button.text = "INTERAGIR"
    interact_button.anchor_left = 1.0
    interact_button.anchor_right = 1.0
    interact_button.anchor_top = 1.0
    interact_button.anchor_bottom = 1.0
    interact_button.offset_left = -190
    interact_button.offset_right = -25
    interact_button.offset_top = -105
    interact_button.offset_bottom = -35
    interact_button.add_theme_font_size_override("font_size", 18)
    interact_button.pressed.connect(_interact)
    layer.add_child(interact_button)

    var intro := Label.new()
    intro.anchor_left = 0.5
    intro.anchor_right = 0.5
    intro.anchor_top = 0.5
    intro.anchor_bottom = 0.5
    intro.offset_left = -300
    intro.offset_right = 300
    intro.offset_top = -80
    intro.offset_bottom = 80
    intro.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
    intro.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
    intro.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
    intro.add_theme_font_size_override("font_size", 23)
    intro.add_theme_color_override("font_color", Color(1, 0.9, 0.78))
    intro.text = "A POUSADA MISTERIOSA\n\nVocê chegou tarde. A recepção está vazia.\nEncontre a chave e descubra por que a pousada\nparece estar esperando por você.\n\nToque para começar."
    layer.add_child(intro)
    intro.gui_input.connect(func(event):
        if event is InputEventMouseButton and event.pressed:
            intro.queue_free()
        elif event is InputEventScreenTouch and event.pressed:
            intro.queue_free()
    )

    ending_panel = PanelContainer.new()
    ending_panel.anchor_left = 0.5
    ending_panel.anchor_right = 0.5
    ending_panel.anchor_top = 0.5
    ending_panel.anchor_bottom = 0.5
    ending_panel.offset_left = -260
    ending_panel.offset_right = 260
    ending_panel.offset_top = -150
    ending_panel.offset_bottom = 150
    ending_panel.visible = false
    layer.add_child(ending_panel)

func _physics_process(delta: float) -> void:
    if not is_instance_valid(player) or ending_shown:
        return
    var direction := Vector3.ZERO
    var input_2d := touch_move
    if Input.is_key_pressed(KEY_W) or Input.is_key_pressed(KEY_UP):
        input_2d.y -= 1.0
    if Input.is_key_pressed(KEY_S) or Input.is_key_pressed(KEY_DOWN):
        input_2d.y += 1.0
    if Input.is_key_pressed(KEY_A) or Input.is_key_pressed(KEY_LEFT):
        input_2d.x -= 1.0
    if Input.is_key_pressed(KEY_D) or Input.is_key_pressed(KEY_RIGHT):
        input_2d.x += 1.0
    input_2d = input_2d.limit_length(1.0)
    direction = (player.global_transform.basis * Vector3(input_2d.x, 0, input_2d.y)).normalized()
    player.velocity.x = direction.x * WALK_SPEED
    player.velocity.z = direction.z * WALK_SPEED
    if not player.is_on_floor():
        player.velocity.y -= 18.0 * delta
    else:
        player.velocity.y = 0
    player.move_and_slide()

    if is_instance_valid(key_node) and not has_key and player.global_position.distance_to(key_node.global_position) < 1.7:
        hint_label.text = "A chave está aqui. Toque em INTERAGIR."
    elif player.global_position.distance_to(exit_door.global_position) < INTERACT_DISTANCE:
        hint_label.text = "A porta principal. Talvez a chave abra."
    else:
        hint_label.text = ""

    if is_instance_valid(shadow_figure) and player.global_position.z < -2.0:
        shadow_figure.visible = true
    elif is_instance_valid(shadow_figure):
        shadow_figure.visible = false

func _unhandled_input(event: InputEvent) -> void:
    if event is InputEventMouseButton and event.pressed and event.button_index == MOUSE_BUTTON_LEFT:
        if Input.mouse_mode == Input.MOUSE_MODE_VISIBLE:
            Input.mouse_mode = Input.MOUSE_MODE_CAPTURED
    elif event is InputEventMouseMotion and Input.mouse_mode == Input.MOUSE_MODE_CAPTURED:
        _look(event.relative)
    elif event is InputEventKey and event.pressed and event.keycode == KEY_ESCAPE:
        Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
    elif event is InputEventScreenTouch:
        if event.pressed:
            if event.position.x < get_viewport().size.x * 0.48:
                move_finger = event.index
            else:
                look_finger = event.index
                last_look = event.position
        else:
            if event.index == move_finger:
                move_finger = -1
                touch_move = Vector2.ZERO
            if event.index == look_finger:
                look_finger = -1
    elif event is InputEventScreenDrag:
        if event.index == move_finger:
            var center := Vector2(get_viewport().size.x * 0.22, get_viewport().size.y * 0.72)
            touch_move = ((event.position - center) / 90.0).limit_length(1.0)
        elif event.index == look_finger:
            _look(event.relative)

func _look(relative: Vector2) -> void:
    player.rotate_y(-relative.x * LOOK_SENSITIVITY)
    pitch = clamp(pitch - relative.y * LOOK_SENSITIVITY, -1.15, 1.15)
    camera.rotation.x = pitch

func _interact() -> void:
    if ending_shown:
        return
    if is_instance_valid(key_node) and not has_key and player.global_position.distance_to(key_node.global_position) < INTERACT_DISTANCE:
        has_key = true
        key_node.queue_free()
        status_label.text = "Chave encontrada. A saída está no fim do corredor."
        hint_label.text = "Você ouviu uma porta se fechar em algum lugar."
        return
    if player.global_position.distance_to(exit_door.global_position) < INTERACT_DISTANCE:
        if has_key:
            _show_ending()
        else:
            hint_label.text = "Está trancada. Procure a chave na recepção."
        return
    hint_label.text = "Não há nada para usar aqui."

func _show_ending() -> void:
    ending_shown = true
    var content := VBoxContainer.new()
    content.add_theme_constant_override("separation", 14)
    var title := Label.new()
    title.text = "A POUSADA FEZ SUA ESCOLHA"
    title.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
    title.add_theme_font_size_override("font_size", 23)
    content.add_child(title)
    var description := Label.new()
    description.text = "A porta se abre. Do lado de fora, não existe estrada: apenas outra recepção, igual à primeira. Uma voz tranquila pergunta se você deseja fugir… ou assumir o lugar de quem está esperando."
    description.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
    description.custom_minimum_size = Vector2(450, 95)
    content.add_child(description)
    var escape_button := Button.new()
    escape_button.text = "TENTAR FUGIR"
    escape_button.pressed.connect(func(): _finish("Você atravessa a porta. A pousada apaga as luzes. O que existe do outro lado permanece desconhecido."))
    content.add_child(escape_button)
    var accept_button := Button.new()
    accept_button.text = "ACEITAR O LUGAR"
    accept_button.pressed.connect(func(): _finish("Você aceita a chave da recepção. As luzes se acendem uma a uma. Agora a pousada espera pelo próximo hóspede."))
    content.add_child(accept_button)
    ending_panel.add_child(content)
    ending_panel.visible = true

func _finish(message: String) -> void:
    for child in ending_panel.get_children():
        child.queue_free()
    var result := Label.new()
    result.text = message + "\n\nFIM DA PRIMEIRA DEMONSTRAÇÃO"
    result.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
    result.custom_minimum_size = Vector2(440, 180)
    result.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
    result.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
    ending_panel.add_child(result)

func _make_box(label: String, position: Vector3, size: Vector3, color: Color, collision := true) -> Node3D:
    var body := StaticBody3D.new()
    body.name = label
    body.position = position
    add_child(body)
    var mesh_instance := MeshInstance3D.new()
    var mesh := BoxMesh.new()
    mesh.size = size
    mesh_instance.mesh = mesh
    mesh_instance.material_override = _mat(color)
    body.add_child(mesh_instance)
    if collision:
        var collider := CollisionShape3D.new()
        var box := BoxShape3D.new()
        box.size = size
        collider.shape = box
        body.add_child(collider)
    return body

func _mat(color: Color, metallic := 0.0, roughness := 0.8) -> StandardMaterial3D:
    var material := StandardMaterial3D.new()
    material.albedo_color = color
    material.metallic = metallic
    material.roughness = roughness
    return material
