class_name Gate
extends Interactable
## Portão/porta com requisito (cadeado do GDD). Estrutura esperada:
##   Gate (Area2D, zona de interação) -> Blocker (StaticBody2D) -> CollisionShape2D
## Requisitos e textos vêm de data/interactions.json (campos if, locked_text, unlocked_text).

@export var interaction_id: String = ""

var is_open: bool = false
var _spr: Sprite2D = null


func _ready() -> void:
    prompt = "Abrir"
    debug_color = Color(0.55, 0.35, 0.2, 0.8)
    var tex := Assets.prop("portao")
    if tex != null:  # sheet de 4 frames: fechado, abrindo, abrindo, aberto
        _spr = Sprite2D.new()
        _spr.texture = tex
        _spr.hframes = 4
        _spr.centered = false
        _spr.offset = Vector2(-32, -36)
        add_child(_spr)
        move_child(_spr, 0)
        debug_visual = false
    super()
    if GameState.has_flag("gate_" + interaction_id):
        _set_open(true, false)


func _indicator_kind() -> String:
    return "" if is_open else "lock"


func can_interact() -> bool:
    return not is_open and super()


func interact(_player: Node) -> void:
    var d := Data.get_interaction(interaction_id)
    var cond: Variant = d.get("if", {})
    if not Rules.check(cond):
        EventBus.toast.emit(str(d.get("locked_text", Rules.describe(cond))), "warn")
        return
    Rules.apply_all(d.get("effects", []))
    GameState.set_flag("gate_" + interaction_id)
    EventBus.toast.emit(str(d.get("unlocked_text", "Aberto.")), "info")
    _set_open(true)


func _set_open(value: bool, animate: bool = true) -> void:
    is_open = value
    if _spr != null:
        if value and animate:
            create_tween().tween_method(func(i: float) -> void: _spr.frame = int(i), 0.0, 3.99, 0.6)
        else:
            _spr.frame = 3 if value else 0
    refresh_visuals()
    var shape := get_node_or_null("Blocker/CollisionShape2D") as CollisionShape2D
    if shape:
        shape.set_deferred("disabled", value)
    set_focused(false)
