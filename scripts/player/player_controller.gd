class_name PlayerController
extends CharacterBody2D
## Jogador: movimento em 8 direções, detecção do interagível mais próximo e câmera.
## Visual: sprite sheet assets/characters/player.png (3 colunas x 4 linhas).

@export var speed: float = 90.0

var facing: Vector2 = Vector2.DOWN
var focus: Interactable = null
var _anim_time: float = 0.0
var _idle_time: float = 0.0
var _dust_timer: float = 0.0

const WALK_CYCLE: Array[int] = [1, 0, 2, 0]
const ROW_DOWN := 0
const ROW_LEFT := 1
const ROW_RIGHT := 2
const ROW_UP := 3

@onready var detector: Area2D = $InteractionDetector
@onready var camera: Camera2D = $Camera2D
@onready var sprite: Sprite2D = $Sprite
@onready var shadow: Sprite2D = $Shadow


func _ready() -> void:
    add_to_group("player")
    PlayerProfile.appearance_changed.connect(_refresh_look)
    _refresh_look()
    shadow.texture = Assets.shadow()


## Aparência escolhida no cadastro (camadas compostas pelo CharacterComposer).
func _refresh_look() -> void:
    sprite.texture = PlayerProfile.walk_texture()


func _physics_process(delta: float) -> void:
    if not GameState.is_exploring():
        velocity = Vector2.ZERO
        move_and_slide()
        _set_focus(null)
        _animate(delta, false)
        return
    var dir := Input.get_vector("move_left", "move_right", "move_up", "move_down")
    velocity = dir * speed
    if dir != Vector2.ZERO:
        facing = dir.normalized()
    move_and_slide()
    _animate(delta, dir != Vector2.ZERO)
    if dir != Vector2.ZERO:
        _dust_timer -= delta
        if _dust_timer <= 0.0:
            _dust_timer = 0.24
            Fx.spawn("fx_dust", 3, 10.0, global_position + Vector2(0, -2), get_parent(), -1)
    _set_focus(_find_best_interactable())


func _unhandled_input(event: InputEvent) -> void:
    if event.is_action_pressed("interact") and GameState.is_exploring() and focus != null:
        get_viewport().set_input_as_handled()
        focus.interact(self)


func _find_best_interactable() -> Interactable:
    var best: Interactable = null
    var best_score := INF
    for area in detector.get_overlapping_areas():
        var it := area as Interactable
        if it == null or not it.can_interact():
            continue
        var to := it.global_position - global_position
        # Prefere o que está à frente: distância penalizada por estar atrás.
        var score := to.length() - 6.0 * maxf(0.0, facing.dot(to.normalized()))
        if score < best_score:
            best_score = score
            best = it
    return best


func _set_focus(target: Interactable) -> void:
    if target == focus:
        return
    if is_instance_valid(focus):
        focus.set_focused(false)
    focus = target
    if focus != null:
        focus.set_focused(true)
    EventBus.focus_changed.emit(focus)


func set_camera_limits(rect: Rect2i) -> void:
    camera.limit_left = rect.position.x
    camera.limit_top = rect.position.y
    camera.limit_right = rect.end.x
    camera.limit_bottom = rect.end.y


func clear_camera_limits() -> void:
    camera.limit_left = -10000000
    camera.limit_top = -10000000
    camera.limit_right = 10000000
    camera.limit_bottom = 10000000


func teleport(pos: Vector2) -> void:
    global_position = pos
    camera.reset_smoothing()


func _animate(delta: float, moving: bool) -> void:
    var row := ROW_DOWN
    if absf(facing.x) > absf(facing.y):
        row = ROW_RIGHT if facing.x > 0.0 else ROW_LEFT
    else:
        row = ROW_DOWN if facing.y >= 0.0 else ROW_UP
    var col := 0
    if moving:
        _anim_time += delta * 8.0
        _idle_time = 0.0
        col = WALK_CYCLE[int(_anim_time) % WALK_CYCLE.size()]
    else:
        _anim_time = 0.0
        _idle_time += delta
        col = 3 if int(_idle_time / 0.7) % 2 == 1 else 0  # respiração
    sprite.frame = row * 4 + col
