extends Control
## Caixa de diálogo: faceset (placeholder), afinidade, escolhas, pular e presentear.

const CHARS_PER_SECOND := 70.0

var _panel: PanelContainer
var _face: ColorRect
var _face_letter: Label
var _face_tex: TextureRect
var _name: Label
var _affinity: Label
var _hearts: HBoxContainer
var _text: Label
var _choices: VBoxContainer
var _btn_next: Button
var _btn_gift: Button
var _btn_skip: Button
var _gift_panel: PanelContainer
var _gift_list: VBoxContainer
var _feedback: Label
var _typing: bool = false
var _tween: Tween
var _opened_frame: int = -1
var _npc_id: String = ""
var _has_choices: bool = false


func _ready() -> void:
    theme = UIKit.make_theme()
    UIKit.full_rect(self)
    UIKit.ignore_mouse(self)
    visible = false

    _panel = PanelContainer.new()
    _panel.theme_type_variation = "DialogPanel"
    _panel.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_WIDE)
    _panel.grow_vertical = Control.GROW_DIRECTION_BEGIN
    _panel.offset_left = 8
    _panel.offset_right = -8
    _panel.offset_bottom = -8
    _panel.custom_minimum_size.y = 110
    add_child(_panel)

    var row := HBoxContainer.new()
    row.add_theme_constant_override("separation", 8)
    _panel.add_child(row)

    _face = ColorRect.new()
    _face.custom_minimum_size = Vector2(48, 48)
    _face_letter = UIKit.label("?")
    _face_letter.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
    _face_letter.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
    _face_letter.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
    _face_letter.add_theme_font_size_override("font_size", 24)
    _face.add_child(_face_letter)
    _face_tex = TextureRect.new()
    UIKit.full_rect(_face_tex)
    _face_tex.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
    _face_tex.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
    _face.add_child(_face_tex)
    var face_col := VBoxContainer.new()
    face_col.add_child(_face)
    row.add_child(face_col)

    var col := VBoxContainer.new()
    col.size_flags_horizontal = Control.SIZE_EXPAND_FILL
    row.add_child(col)

    var head := HBoxContainer.new()
    _name = UIKit.label("", false, Color("ffe27a"))
    _name.size_flags_horizontal = Control.SIZE_EXPAND_FILL
    _affinity = UIKit.label("", false, Color("ff9ecb"))
    _hearts = HBoxContainer.new()
    _hearts.add_theme_constant_override("separation", 1)
    for i in 5:
        var h := TextureRect.new()
        h.custom_minimum_size = Vector2(9, 8)
        h.size_flags_vertical = Control.SIZE_SHRINK_CENTER
        _hearts.add_child(h)
    head.add_child(_name)
    head.add_child(_hearts)
    head.add_child(_affinity)
    col.add_child(head)

    _text = UIKit.label("", true)
    _text.custom_minimum_size = Vector2(480, 36)
    col.add_child(_text)

    _feedback = UIKit.label("", true, Color("9be59b"))
    col.add_child(_feedback)

    _choices = VBoxContainer.new()
    col.add_child(_choices)

    var foot := HBoxContainer.new()
    foot.alignment = BoxContainer.ALIGNMENT_END
    _btn_gift = UIKit.button("Presentear", _open_gift)
    _btn_skip = UIKit.button("Pular", func() -> void: Dialogue.skip())
    _btn_skip.icon = Assets.key_icon("x")
    _btn_next = UIKit.button("Continuar", _on_advance)
    _btn_next.icon = Assets.ui_icon("arrow")
    _btn_next.icon_alignment = HORIZONTAL_ALIGNMENT_RIGHT
    foot.add_child(_btn_gift)
    foot.add_child(_btn_skip)
    foot.add_child(_btn_next)
    col.add_child(foot)

    _gift_panel = UIKit.centered_panel(Vector2(240, 0))
    _gift_panel.visible = false
    var gv := VBoxContainer.new()
    gv.add_child(UIKit.label("Presentear com o quê?", false, Color("ffe27a")))
    _gift_list = VBoxContainer.new()
    gv.add_child(_gift_list)
    _gift_panel.add_child(gv)
    add_child(_gift_panel)

    Dialogue.line_changed.connect(_on_line)
    Dialogue.ended.connect(_on_ended)
    Dialogue.gift_result.connect(_on_gift_result)
    EventBus.affinity_changed.connect(_on_affinity_changed)


func _on_line(line: Dictionary) -> void:
    if not visible:
        _opened_frame = Engine.get_process_frames()
    visible = true
    _npc_id = str(line["npc_id"])
    var sp := str(line["speaker_id"])
    var c := Data.get_character(sp)
    _name.text = str(line["speaker_name"])
    _face.color = UIKit.color_from_hex(str(c.get("color", "#555566")), Color("555566"))
    _face_letter.text = str(line["speaker_name"]).substr(0, 1).to_upper()
    _face.visible = sp != "narrador"
    var face_id := "player" if sp == "player" else sp
    _face_tex.texture = PlayerProfile.face_texture(str(line.get("emotion", "neutro"))) if sp == "player" else Assets.face(face_id, str(line.get("emotion", "neutro")))
    _face_letter.visible = _face_tex.texture == null
    _feedback.text = ""
    _gift_panel.visible = false
    _update_affinity()
    _text.text = str(line["text"])
    _text.visible = _text.text != ""
    _start_typing()

    UIKit.clear(_choices)
    var choices: Array = line["choices"]
    _has_choices = not choices.is_empty()
    for ch in choices:
        var b := UIKit.button("%d. %s" % [int(ch["index"]) + 1, ch["text"]], Dialogue.choose.bind(int(ch["index"])))
        b.alignment = HORIZONTAL_ALIGNMENT_LEFT
        _choices.add_child(b)
    _btn_next.visible = not _has_choices
    _btn_next.text = "Encerrar" if line["is_last"] else "Continuar"
    _btn_gift.visible = _npc_id != "" and bool(Data.get_character(_npc_id).get("accepts_gifts", true))
    if _has_choices:
        UIKit.focus_later(_choices.get_child(0))
    else:
        UIKit.focus_later(_btn_next)


func _start_typing() -> void:
    if _tween:
        _tween.kill()
    _text.visible_ratio = 0.0
    _typing = true
    var dur := clampf(_text.text.length() / CHARS_PER_SECOND, 0.15, 2.5)
    _tween = create_tween()
    _tween.tween_property(_text, "visible_ratio", 1.0, dur)
    _tween.tween_callback(func() -> void: _typing = false)


func _finish_typing() -> void:
    if _tween:
        _tween.kill()
    _text.visible_ratio = 1.0
    _typing = false


func _on_advance() -> void:
    if _typing:
        _finish_typing()
    elif not _has_choices:
        Dialogue.advance()


func _on_ended(_id: String) -> void:
    visible = false
    _gift_panel.visible = false


func _update_affinity() -> void:
    _hearts.visible = _npc_id != ""
    if _npc_id == "":
        _affinity.text = ""
        return
    var v := Relations.get_affinity(_npc_id)
    _affinity.text = "%d %s" % [v, Relations.get_tier(v)]
    # 5 corações: cheio a cada 20 pontos; afinidade negativa mostra coração partido
    var full := clampi(v / 20, 0, 5)
    var half := v >= 0 and v % 20 >= 10 and full < 5
    for i in 5:
        var kind := "empty"
        if v < 0 and i == 0:
            kind = "broken"
        elif i < full:
            kind = "full"
        elif i == full and half:
            kind = "half"
        (_hearts.get_child(i) as TextureRect).texture = Assets.heart(kind)


func _on_affinity_changed(id: String, _v: int, _d: int) -> void:
    if visible and id == _npc_id:
        _update_affinity()
        if _d != 0:
            _heart_pop(_d > 0)


## Coração flutuante quando a afinidade muda (feedback do GDD 7.1: animação positiva).
func _heart_pop(positive: bool) -> void:
    var h := TextureRect.new()
    h.texture = Assets.heart("full" if positive else "broken")
    h.mouse_filter = Control.MOUSE_FILTER_IGNORE
    h.size = Vector2(9, 8)
    h.position = _hearts.global_position - global_position + Vector2(20, -4)
    add_child(h)
    var tw := create_tween().set_parallel(true)
    tw.tween_property(h, "position:y", h.position.y - 16.0, 0.9)
    tw.tween_property(h, "modulate:a", 0.0, 0.9)
    tw.chain().tween_callback(h.queue_free)


func _open_gift() -> void:
    UIKit.clear(_gift_list)
    for id in Inventory.list():
        var data := Data.get_item(id)
        if not data.get("giftable", true):
            continue
        _gift_list.add_child(UIKit.button("%s (x%d)" % [data["name"], Inventory.count(id)],
            func() -> void: _give(id)))
    var bribe := UIKit.button("%d tampinhas (suborno)" % Relations.BRIBE_AMOUNT, func() -> void:
        _gift_panel.visible = false
        Dialogue.gift_bribe())
    bribe.disabled = Inventory.tampinhas < Relations.BRIBE_AMOUNT
    _gift_list.add_child(bribe)
    _gift_list.add_child(UIKit.button("Cancelar", func() -> void: _gift_panel.visible = false))
    _gift_panel.visible = true
    UIKit.focus_later(_gift_list.get_child(0))


func _give(item_id: String) -> void:
    _gift_panel.visible = false
    Dialogue.gift_item(item_id)


func _on_gift_result(result: Dictionary) -> void:
    var txt := str(result.get("text", ""))
    if result.get("ok", false):
        txt += "  (afinidade %+d)" % int(result.get("delta", 0))
    _feedback.text = txt
    _feedback.add_theme_color_override("font_color", Color("9be59b") if int(result.get("delta", 0)) >= 0 else Color("ff8a80"))


func _unhandled_input(event: InputEvent) -> void:
    if not visible or not Dialogue.active or Engine.get_process_frames() == _opened_frame:
        return
    if _gift_panel.visible:
        if event.is_action_pressed("pause"):
            _gift_panel.visible = false
            get_viewport().set_input_as_handled()
        return
    if event.is_action_pressed("interact"):
        get_viewport().set_input_as_handled()
        _on_advance()
    elif event.is_action_pressed("dialogue_skip"):
        get_viewport().set_input_as_handled()
        Dialogue.skip()
    elif event is InputEventKey and event.pressed and not event.echo and _has_choices:
        var idx: int = event.keycode - KEY_1
        if idx >= 0 and idx < _choices.get_child_count():
            get_viewport().set_input_as_handled()
            Dialogue.choose(idx)
