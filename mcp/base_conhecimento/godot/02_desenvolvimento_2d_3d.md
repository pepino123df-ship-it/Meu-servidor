# Godot — desenvolvimento 2D e 3D

Versão-alvo: Godot 4.x. Adapte nomes de classes e propriedades à versão instalada.

## Personagem 2D
Árvore sugerida: CharacterBody2D > Sprite2D, CollisionShape2D, Camera2D.

```gdscript
extends CharacterBody2D

@export var speed: float = 240.0

func _physics_process(_delta: float) -> void:
    var direction := Input.get_vector("mover_esquerda", "mover_direita", "mover_cima", "mover_baixo")
    velocity = direction * speed
    move_and_slide()
```

## Personagem 3D
Árvore sugerida: CharacterBody3D > CollisionShape3D, MeshInstance3D, Camera3D.

```gdscript
extends CharacterBody3D

@export var speed: float = 5.0
@export var gravity: float = 9.8

func _physics_process(delta: float) -> void:
    if not is_on_floor():
        velocity.y -= gravity * delta
    var input_2d := Input.get_vector("mover_esquerda", "mover_direita", "mover_frente", "mover_tras")
    var direction := (transform.basis * Vector3(input_2d.x, 0.0, input_2d.y)).normalized()
    velocity.x = direction.x * speed
    velocity.z = direction.z * speed
    move_and_slide()
```

## Física e colisões
- Use CharacterBody para movimento controlado, RigidBody para simulação física e StaticBody para cenário fixo.
- Ajuste CollisionShape ao formato do objeto.
- Separe camadas e máscaras de colisão por função.
- Teste rampas, cantos e espaços estreitos.

## Animação, UI e áudio
Use AnimationPlayer para animações e AnimationTree para transições complexas. Use Control e contêineres para interfaces adaptáveis. Use AudioStreamPlayer para áudio global e variantes 2D/3D para áudio posicional.

## Processo recomendado
1. Prototipe com formas simples.
2. Valide movimento, câmera e colisões.
3. Integre assets com licença documentada.
4. Adicione animações, UI e áudio.
5. Teste teclado, controle e toque conforme a plataforma.

Documentação oficial: https://docs.godotengine.org/en/stable/
