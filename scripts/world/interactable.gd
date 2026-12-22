class_name Interactable
extends Area2D
## Base de tudo que o jogador pode interagir. Mostra contorno branco quando em foco (GDD 16.4).
## Pode ter disponibilidade por período do dia (NPCs e locais que mudam de rotina).

@export var display_name: String = "Objeto"
@export var prompt: String = "Interagir"
@export var available_periods: Array[String] = []
@export var require_flag: String = ""
@export var debug_visual: bool = true
@export var debug_color: Color = Color(0.4, 0.6, 0.9, 0.55)

const INDICATOR_SHEETS := {"talk": "ind_talk", "look": "ind_look", "alert": "ind_alert", "lock": "ind_lock"}

var focused: bool = false
var _available: bool = true
var _indicator: Sprite2D
var _sparkle: Sprite2D
var _t: float = 0.0
var _ind_base: Vector2 = Vector2.ZERO
## Força um indicador temporário (ex.: "alert" = exclamação) por cima do indicador normal.
var indicator_override: String = ""


func _init() -> void:
    collision_layer = 4
    collision_mask = 0
    monitoring = false


func _ready() -> void:
    _t = randf() * 10.0
    EventBus.period_changed.connect(func(_p: String) -> void: _refresh_availability())
    EventBus.flag_changed.connect(func(_f: String, _v: Variant) -> void: refresh_visuals())
    _build_visuals()
    _refresh_availability()


## Sinais do GDD 7.1: balão sobre quem/o que tem interação e brilho em objetos investigáveis.
func _build_visuals() -> void:
    var rect := _shape_rect()
    _ind_base = Vector2(rect.get_center().x, rect.position.y - 8.0)
    _indicator = Sprite2D.new()
    _indicator.hframes = 4
    _indicator.z_index = 20
    _indicator.visible = false
    add_child(_indicator)
    _sparkle = Sprite2D.new()
    _sparkle.texture = Assets.fx("fx_sparkle")
    _sparkle.hframes = 4
    _sparkle.z_index = 19
    _sparkle.visible = false
    _sparkle.position = Vector2(rect.get_center().x + rect.size.x * 0.25, rect.position.y + rect.size.y * 0.3)
    add_child(_sparkle)


## Subclasses: "talk" | "look" | "alert" | "lock" | "" (nenhum).
func _indicator_kind() -> String:
    return ""


func _wants_sparkle() -> bool:
    return false


func refresh_visuals() -> void:
    if _indicator == null:
        return
    var kind := ""
    if _available:
        kind = indicator_override if indicator_override != "" else _indicator_kind()
    if kind != "":
        _indicator.texture = Assets.fx(INDICATOR_SHEETS[kind])
    _indicator.visible = kind != "" and _indicator.texture != null
    _sparkle.visible = _available and _wants_sparkle() and _sparkle.texture != null
    set_process(_indicator.visible or _sparkle.visible)


func _process(delta: float) -> void:
    _t += delta
    _indicator.frame = int(_t * 4.0) % 4
    _indicator.position = _ind_base + Vector2(0, round(sin(_t * 3.0) * 1.5))
    _sparkle.frame = int(_t * 5.0) % 4


func _refresh_availability() -> void:
    _available = available_periods.is_empty() or Clock.get_period() in available_periods
    visible = _available
    set_deferred("monitorable", _available)
    refresh_visuals()


func can_interact() -> bool:
    if not _available:
        return false
    return require_flag == "" or GameState.has_flag(require_flag)


func get_prompt() -> String:
    return prompt


func interact(_player: Node) -> void:
    pass  # sobrescrever


func set_focused(value: bool) -> void:
    focused = value
    queue_redraw()


func _shape_rect() -> Rect2:
    for child in get_children():
        var cs := child as CollisionShape2D
        if cs == null:
            continue
        if cs.shape is RectangleShape2D:
            var size: Vector2 = cs.shape.size
            return Rect2(cs.position - size / 2.0, size)
        if cs.shape is CircleShape2D:
            var r: float = cs.shape.radius
            return Rect2(cs.position - Vector2(r, r), Vector2(r, r) * 2.0)
    return Rect2(-8, -8, 16, 16)


func _draw() -> void:
    var rect := _shape_rect()
    if debug_visual:
        draw_rect(rect, debug_color)
        draw_string(ThemeDB.fallback_font, rect.position + Vector2(0, -3), display_name,
            HORIZONTAL_ALIGNMENT_LEFT, -1, 8)
    if focused:
        draw_rect(rect.grow(1.0), Color.WHITE, false, 2.0)
