class_name RestrictedZone
extends Area2D
## Área proibida: enquanto o jogador está dentro sem autorização, a suspeita sobe.
## Autorização = condição "if" da interação (ex.: ter o crachá temporário).

@export var interaction_id: String = ""
@export var suspicion_per_second: float = 3.0

var _inside: bool = false
var _acc: float = 0.0
var _warned: bool = false


func _ready() -> void:
    collision_layer = 0
    collision_mask = 2
    body_entered.connect(func(b: Node2D) -> void: _on_body(b, true))
    body_exited.connect(func(b: Node2D) -> void: _on_body(b, false))
    _build_tape()


## Delimita a área com fita zebrada (assets/props/fita_zebrada.png) no chão.
func _build_tape() -> void:
    var tex := Assets.prop("fita_zebrada")
    var cs := get_node_or_null("CollisionShape2D") as CollisionShape2D
    if tex == null or cs == null or not (cs.shape is RectangleShape2D):
        return
    var size: Vector2 = cs.shape.size
    var c := cs.position
    for e in [[Vector2(c.x, c.y - size.y / 2.0 + 4.0), size.x, 0.0], [Vector2(c.x, c.y + size.y / 2.0 - 4.0), size.x, 0.0],
            [Vector2(c.x - size.x / 2.0 + 4.0, c.y), size.y, PI / 2.0], [Vector2(c.x + size.x / 2.0 - 4.0, c.y), size.y, PI / 2.0]]:
        var s := Sprite2D.new()
        s.texture = tex
        s.texture_repeat = CanvasItem.TEXTURE_REPEAT_ENABLED
        s.region_enabled = true
        s.region_rect = Rect2(0, 0, e[1], 8)
        s.position = e[0]
        s.rotation = e[2]
        s.z_index = -4  # acima do piso e decalques, abaixo das entidades
        add_child(s)


func _on_body(body: Node2D, entered: bool) -> void:
    if body is PlayerController:
        _inside = entered
        if not entered:
            _warned = false


func _physics_process(delta: float) -> void:
    if not _inside or not GameState.is_exploring():
        return
    var d := Data.get_interaction(interaction_id)
    if Rules.check(d.get("if", {})):
        return
    if not _warned:
        _warned = true
        EventBus.toast.emit(str(d.get("warn_text", "Você não deveria estar aqui!")), "warn")
    _acc += suspicion_per_second * delta
    if _acc >= 1.0:
        var whole := int(_acc)
        _acc -= whole
        Relations.change_suspicion(whole, true)
