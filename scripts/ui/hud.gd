extends Control
## HUD: tampinhas, dia/horário (ícone do período), suspeita, missão rastreada, indicativo de interação
## com tecla, atalhos e avisos com ícone. (Minimapa do GDD: pendente, depende do mapa do campus.)

const KIND_COLORS := {
    "clue": Color("ffe27a"), "item": Color("9be59b"), "coin": Color("f2c94c"),
    "quest": Color("8fc7ff"), "warn": Color("ff8a80"), "affinity": Color("ff9ecb"),
    "deduction": Color("c9a7ff"), "event": Color("b0b0b0"), "hint": Color("a5f3e0"), "rep": Color("ffc38a"),
}
const MAX_TOASTS := 5
const PERIOD_ICONS := {"manha": "sun", "tarde": "sunset", "noite": "moon"}
const SHORTCUTS := [["wasd", "mover"], ["e", "interagir"], ["esc", "pausa"], ["i", "itens"], ["j", "missões"], ["c", "pistas"], ["p", "perfil"]]

var _coins: Label
var _time: Label
var _period_icon: TextureRect
var _suspicion: Label
var _quest_title: Label
var _quest_obj: Label
var _prompt_row: HBoxContainer
var _prompt: Label
var _toasts: VBoxContainer


func _icon(tex: Texture2D, size: int = 12) -> TextureRect:
    var t := TextureRect.new()
    t.texture = tex
    t.custom_minimum_size = Vector2(size, size)
    t.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
    t.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
    t.mouse_filter = Control.MOUSE_FILTER_IGNORE
    return t


func _ready() -> void:
    theme = UIKit.make_theme()
    UIKit.full_rect(self)
    UIKit.ignore_mouse(self)

    var left := PanelContainer.new()
    UIKit.ignore_mouse(left)
    left.position = Vector2(4, 4)
    var lv := VBoxContainer.new()
    lv.add_theme_constant_override("separation", 1)
    _coins = UIKit.label("", false, Color("f2c94c"))
    _time = UIKit.label()
    _suspicion = UIKit.label()
    _period_icon = _icon(null)
    for row in [[_icon(Assets.item_icon("tampinha"), 14), _coins], [_period_icon, _time], [_icon(Assets.ui_icon("eye")), _suspicion]]:
        var h := HBoxContainer.new()
        h.add_theme_constant_override("separation", 4)
        h.add_child(row[0])
        h.add_child(row[1])
        lv.add_child(h)
    left.add_child(lv)
    add_child(left)

    var right := PanelContainer.new()
    UIKit.ignore_mouse(right)
    right.set_anchors_and_offsets_preset(Control.PRESET_TOP_RIGHT)
    right.grow_horizontal = Control.GROW_DIRECTION_BEGIN
    right.position += Vector2(-4, 4)
    right.custom_minimum_size.x = 190
    var rv := VBoxContainer.new()
    var qh := HBoxContainer.new()
    qh.add_theme_constant_override("separation", 4)
    qh.add_child(_icon(Assets.ui_icon("quest")))
    _quest_title = UIKit.label("", true, Color("8fc7ff"))
    _quest_title.size_flags_horizontal = Control.SIZE_EXPAND_FILL
    qh.add_child(_quest_title)
    _quest_obj = UIKit.label("", true)
    rv.add_child(qh)
    rv.add_child(_quest_obj)
    right.add_child(rv)
    add_child(right)

    # indicativo de interação: tecla E + ação
    _prompt_row = HBoxContainer.new()
    _prompt_row.add_theme_constant_override("separation", 4)
    _prompt_row.add_child(_icon(Assets.key_icon("e"), 15))
    _prompt = UIKit.label("", false, Color.WHITE)
    _prompt_row.add_child(_prompt)
    UIKit.ignore_mouse(_prompt_row)
    _prompt_row.set_anchors_and_offsets_preset(Control.PRESET_CENTER_BOTTOM)
    _prompt_row.grow_horizontal = Control.GROW_DIRECTION_BOTH
    _prompt_row.grow_vertical = Control.GROW_DIRECTION_BEGIN
    _prompt_row.position.y -= 24
    _prompt_row.visible = false
    add_child(_prompt_row)

    # atalhos
    var scrim := PanelContainer.new()
    var sb := StyleBoxFlat.new()
    sb.bg_color = Color(0.07, 0.08, 0.13, 0.78)
    sb.set_content_margin_all(2)
    scrim.add_theme_stylebox_override("panel", sb)
    UIKit.ignore_mouse(scrim)
    scrim.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_LEFT)
    scrim.grow_vertical = Control.GROW_DIRECTION_BEGIN
    scrim.position = Vector2(3, -19)
    add_child(scrim)
    var hints := HBoxContainer.new()
    hints.add_theme_constant_override("separation", 3)
    UIKit.ignore_mouse(hints)
    scrim.add_child(hints)
    for sc in SHORTCUTS:
        hints.add_child(_icon(Assets.key_icon(sc[0]), 15))
        var l := UIKit.label(sc[1], false, UIKit.COLOR_MUTED)
        hints.add_child(l)
        hints.add_child(Control.new())

    _toasts = VBoxContainer.new()
    UIKit.ignore_mouse(_toasts)
    _toasts.add_theme_constant_override("separation", 2)
    _toasts.set_anchors_and_offsets_preset(Control.PRESET_CENTER_TOP)
    _toasts.grow_horizontal = Control.GROW_DIRECTION_BOTH
    _toasts.position.y += 30
    _toasts.custom_minimum_size.x = 260
    add_child(_toasts)

    EventBus.tampinhas_changed.connect(func(_t: int) -> void: _refresh())
    EventBus.time_changed.connect(_refresh)
    EventBus.suspicion_changed.connect(func(_s: int) -> void: _refresh())
    EventBus.tracked_quest_changed.connect(_refresh)
    EventBus.quest_changed.connect(func(_q: String) -> void: _refresh())
    EventBus.focus_changed.connect(_on_focus)
    EventBus.toast.connect(_on_toast)
    EventBus.mode_changed.connect(func(_m: int) -> void: _on_focus(null))
    _refresh()


func _refresh() -> void:
    _coins.text = "%d" % Inventory.tampinhas
    _time.text = "%s %s" % [Clock.weekday_label().substr(0, 3), Clock.time_string()]
    _period_icon.texture = Assets.ui_icon(PERIOD_ICONS[Clock.get_period()])
    _suspicion.text = Relations.get_suspicion_label()
    if Quests.tracked == "":
        _quest_title.text = "Sem missão rastreada"
        _quest_obj.text = ""
    else:
        _quest_title.text = str(Data.get_quest(Quests.tracked)["title"])
        _quest_obj.text = "> " + str(Quests.current_objective(Quests.tracked).get("text", "Concluir missão"))


func _on_focus(target: Node) -> void:
    var it := target as Interactable
    if it != null and GameState.is_exploring():
        _prompt.text = it.get_prompt()
        _prompt_row.visible = true
    else:
        _prompt_row.visible = false


func _on_toast(text: String, kind: String) -> void:
    var p := PanelContainer.new()
    UIKit.ignore_mouse(p)
    var h := HBoxContainer.new()
    h.add_theme_constant_override("separation", 4)
    UIKit.ignore_mouse(h)
    h.add_child(_icon(Assets.toast_icon(kind), 10))
    var l := UIKit.label(text, true, KIND_COLORS.get(kind, Color.WHITE))
    l.custom_minimum_size.x = 224
    UIKit.ignore_mouse(l)
    h.add_child(l)
    p.add_child(h)
    _toasts.add_child(p)
    while _toasts.get_child_count() > MAX_TOASTS:
        var old := _toasts.get_child(0)
        _toasts.remove_child(old)
        old.queue_free()
    var tw := create_tween()
    tw.tween_interval(3.2)
    tw.tween_property(p, "modulate:a", 0.0, 0.6)
    tw.tween_callback(p.queue_free)
