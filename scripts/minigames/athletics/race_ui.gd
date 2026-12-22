extends Control
## Interface do teste de atletismo: introdução, contagem, tempo/progresso/velocidade, chegada e resultado.

const COUNT_TEXTURES := {3: "count_3", 2: "count_2", 1: "count_1", 0: "count_go"}
const TIER_TITLES := {"excelente": "Excelente!", "bom": "Bom tempo!", "participou": "Prova concluída"}
const TIER_MEDALS := {"excelente": "medal_ouro", "bom": "medal_prata", "participou": "medal_bronze"}
const RESULT_INPUT_DELAY := 1.2   # evita que quem ainda está apertando ESPAÇO saia sem ver o resultado

var _ctrl: RaceController
var _time: Label
var _dist: Label
var _bar: TextureProgressBar
var _marker: TextureRect
var _speed_bar: TextureProgressBar
var _speed_label: Label
var _prompt: HBoxContainer
var _center: TextureRect
var _intro: PanelContainer
var _intro_info: Label
var _btn_start: Button
var _result: PanelContainer
var _res_medal: TextureRect
var _res_title: Label
var _res_lines: VBoxContainer
var _res_total: Label
var _btn_back: Button
var _hud: Control
var _blink: float = 0.0
var _result_at: float = -1.0

const BAR_W := 160.0


func _icon(tex: Texture2D, size: Vector2) -> TextureRect:
    var t := TextureRect.new()
    t.texture = tex
    t.custom_minimum_size = size
    t.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
    t.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
    t.mouse_filter = Control.MOUSE_FILTER_IGNORE
    return t


func _ready() -> void:
    theme = UIKit.make_theme()
    UIKit.full_rect(self)
    UIKit.ignore_mouse(self)
    _build_hud()
    _build_center()
    _build_intro()
    _build_result()


func _build_hud() -> void:
    _hud = Control.new()
    UIKit.full_rect(_hud)
    UIKit.ignore_mouse(_hud)
    add_child(_hud)
    # topo: tempo + barra de progresso com marcador
    var top := PanelContainer.new()
    UIKit.ignore_mouse(top)
    top.set_anchors_and_offsets_preset(Control.PRESET_CENTER_TOP)
    top.grow_horizontal = Control.GROW_DIRECTION_BOTH
    top.position.y = 4
    var v := VBoxContainer.new()
    v.add_theme_constant_override("separation", 3)
    var row := HBoxContainer.new()
    row.alignment = BoxContainer.ALIGNMENT_CENTER
    row.add_theme_constant_override("separation", 4)
    row.add_child(_icon(Assets.athl("stopwatch"), Vector2(12, 12)))
    _time = UIKit.label("00.00 s", false, Color("ffe27a"))
    row.add_child(_time)
    v.add_child(row)
    var holder := Control.new()
    holder.custom_minimum_size = Vector2(164, 22)
    _bar = TextureProgressBar.new()
    _bar.texture_under = Assets.athl("bar_under")
    _bar.texture_progress = Assets.athl("bar_fill")
    _bar.texture_progress_offset = Vector2(2, 2)
    _bar.position = Vector2(0, 10)
    _bar.max_value = 100.0
    holder.add_child(_bar)
    _marker = _icon(Assets.athl("marker"), Vector2(12, 12))
    _marker.position = Vector2(-4, -1)
    holder.add_child(_marker)
    v.add_child(holder)
    _dist = UIKit.label("0 / 100 m", false, Color.WHITE)
    _dist.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
    v.add_child(_dist)
    top.add_child(v)
    _hud.add_child(top)
    # esquerda-baixo: velocidade
    var sp := PanelContainer.new()
    UIKit.ignore_mouse(sp)
    sp.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_LEFT)
    sp.grow_vertical = Control.GROW_DIRECTION_BEGIN
    sp.position = Vector2(6, -6)
    var sv := VBoxContainer.new()
    sv.add_child(UIKit.label("Velocidade", false, UIKit.COLOR_MUTED))
    _speed_bar = TextureProgressBar.new()
    _speed_bar.texture_under = Assets.athl("speed_under")
    _speed_bar.texture_progress = Assets.athl("speed_fill")
    _speed_bar.texture_progress_offset = Vector2(2, 2)
    _speed_bar.max_value = 100.0
    sv.add_child(_speed_bar)
    _speed_label = UIKit.label("0.0 m/s")
    sv.add_child(_speed_label)
    sp.add_child(sv)
    _hud.add_child(sp)
    # centro-baixo: dica de toque
    _prompt = HBoxContainer.new()
    _prompt.add_theme_constant_override("separation", 5)
    UIKit.ignore_mouse(_prompt)
    _prompt.add_child(_icon(Assets.key_icon("space"), Vector2(34, 15)))
    _prompt.add_child(UIKit.label("aperte rápido!", false, Color.WHITE))
    _prompt.set_anchors_and_offsets_preset(Control.PRESET_CENTER_BOTTOM)
    _prompt.grow_horizontal = Control.GROW_DIRECTION_BOTH
    _prompt.grow_vertical = Control.GROW_DIRECTION_BEGIN
    _prompt.position.y = -14
    _prompt.visible = false
    _hud.add_child(_prompt)
    _hud.visible = false


func _build_center() -> void:
    _center = TextureRect.new()
    UIKit.ignore_mouse(_center)
    _center.stretch_mode = TextureRect.STRETCH_KEEP
    _center.visible = false
    add_child(_center)


func _build_intro() -> void:
    _intro = UIKit.centered_panel(Vector2(360, 0))
    _intro.theme_type_variation = "DialogPanel"
    var v := VBoxContainer.new()
    v.add_theme_constant_override("separation", 5)
    var title := UIKit.label("Teste de Atletismo", false, Color("ffe27a"))
    title.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
    v.add_child(title)
    _intro_info = UIKit.label("", true)
    _intro_info.custom_minimum_size.x = 330
    v.add_child(_intro_info)
    _btn_start = UIKit.button("Iniciar corrida  [ESPAÇO]", func() -> void: _ctrl.begin_countdown())
    v.add_child(_btn_start)
    v.add_child(UIKit.button("Voltar ao mapa  [Esc]", func() -> void: _ctrl.leave()))
    _intro.add_child(v)
    add_child(_intro)


func _build_result() -> void:
    _result = UIKit.centered_panel(Vector2(300, 0))
    _result.theme_type_variation = "DialogPanel"
    _result.visible = false
    var v := VBoxContainer.new()
    v.add_theme_constant_override("separation", 4)
    var head := HBoxContainer.new()
    head.alignment = BoxContainer.ALIGNMENT_CENTER
    head.add_theme_constant_override("separation", 6)
    _res_medal = _icon(null, Vector2(16, 16))
    _res_title = UIKit.label("", false, Color("ffe27a"))
    head.add_child(_res_medal)
    head.add_child(_res_title)
    v.add_child(head)
    _res_lines = VBoxContainer.new()
    v.add_child(_res_lines)
    var total_row := HBoxContainer.new()
    total_row.alignment = BoxContainer.ALIGNMENT_CENTER
    total_row.add_theme_constant_override("separation", 4)
    total_row.add_child(_icon(Assets.item_icon("tampinha"), Vector2(16, 16)))
    _res_total = UIKit.label("", false, Color("f2c94c"))
    total_row.add_child(_res_total)
    v.add_child(total_row)
    _btn_back = UIKit.button("Voltar ao mapa", func() -> void: _ctrl.leave())
    v.add_child(_btn_back)
    _result.add_child(v)
    add_child(_result)


func setup(ctrl: RaceController) -> void:
    _ctrl = ctrl
    ctrl.state_changed.connect(_on_state)
    ctrl.countdown_tick.connect(_on_tick)
    ctrl.race_finished.connect(_on_finished)
    var cfg := ctrl.cfg
    var th: Dictionary = cfg["thresholds_s"]
    var rw: Dictionary = cfg["rewards"]
    var left: int = int(cfg["full_reward_attempts_per_day"]) - AthleticsManager.attempts_today()
    var info := "Corrida de %d m. Aperte ESPAÇO (ou E) repetidamente para ganhar velocidade e chegue o mais rápido possível.\n\n" % int(cfg["distance_m"])
    info += "Bom tempo: até %s s   Excelente: até %s s\n" % [_fmt_dec(float(th["good"])), _fmt_dec(float(th["excellent"]))]
    info += "Recompensa: %d a %d tampinhas." % [int(rw["participation"]), int(rw["participation"]) + int(rw["good"]) + int(rw["excellent"])]
    if left <= 0:
        info += "\nHoje você já correu %d vezes: só a recompensa de participação é paga." % int(cfg["full_reward_attempts_per_day"])
    _intro_info.text = info
    _on_state(int(ctrl.state))


func _fmt_dec(v: float) -> String:
    return ("%.1f" % v).replace(".", ",")


func _on_state(s: int) -> void:
    _intro.visible = s == RaceController.State.INTRO
    _hud.visible = s != RaceController.State.INTRO
    _prompt.visible = s == RaceController.State.RUNNING
    _result.visible = s == RaceController.State.RESULT
    if s == RaceController.State.INTRO:
        UIKit.focus_later(_btn_start)
    elif s == RaceController.State.RESULT:
        _fill_result(_ctrl.result)
        _btn_back.disabled = true
        _result_at = Time.get_ticks_msec() / 1000.0 + RESULT_INPUT_DELAY


func _on_tick(value: int) -> void:
    _show_center(Assets.athl(COUNT_TEXTURES[value]), 0.9 if value > 0 else 0.7)


func _show_center(tex: Texture2D, seconds: float) -> void:
    _center.texture = tex
    _center.visible = true
    _center.size = tex.get_size()
    _center.position = (Vector2(640, 360) - _center.size) / 2.0 - Vector2(0, 20)
    _center.pivot_offset = _center.size / 2.0
    _center.modulate.a = 1.0
    _center.scale = Vector2(1.5, 1.5)
    var tw := create_tween()
    tw.tween_property(_center, "scale", Vector2.ONE, 0.18)
    tw.tween_interval(maxf(0.0, seconds - 0.5))
    tw.tween_property(_center, "modulate:a", 0.0, 0.3)
    tw.tween_callback(func() -> void: _center.visible = false)


func _on_finished(_result_data: Dictionary) -> void:
    _show_center(Assets.athl("banner_chegada"), 1.8)
    _prompt.visible = false


func on_tap() -> void:
    _blink = 0.0
    _prompt.scale = Vector2(1.08, 1.08)
    create_tween().tween_property(_prompt, "scale", Vector2.ONE, 0.08)


func _process(delta: float) -> void:
    if _ctrl == null:
        return
    var m := _ctrl.model
    var shown_time := m.time if _ctrl.state >= RaceController.State.RUNNING else 0.0
    if _ctrl.state >= RaceController.State.FINISHED and not _ctrl.result.is_empty():
        shown_time = float(_ctrl.result["time"])
    _time.text = "%05.2f s" % shown_time
    var p := _ctrl.progress()
    _bar.value = p * 100.0
    _marker.position.x = -4.0 + BAR_W * p
    _dist.text = "%d / %d m" % [int(m.distance / _ctrl.px_per_m), int(_ctrl.cfg["distance_m"])]
    _speed_bar.value = clampf(m.speed / m.max_speed, 0.0, 1.0) * 100.0
    _speed_label.text = "%.1f m/s" % (m.speed / _ctrl.px_per_m)
    if _ctrl.state == RaceController.State.RUNNING:
        _blink += delta
        _prompt.modulate.a = 1.0 if int(_blink * 3.0) % 2 == 0 or m.speed > 30.0 else 0.5
    if _btn_back.disabled and _result_at > 0.0 and Time.get_ticks_msec() / 1000.0 >= _result_at:
        _btn_back.disabled = false
        UIKit.focus_later(_btn_back)


func _fill_result(r: Dictionary) -> void:
    if r.is_empty():
        return
    UIKit.clear(_res_lines)
    _res_medal.texture = Assets.athl(TIER_MEDALS[r["tier"]])
    _res_title.text = TIER_TITLES[r["tier"]]
    _res_lines.add_child(UIKit.label("Tempo: %05.2f s" % float(r["time"]), false, Color.WHITE))
    _res_lines.add_child(UIKit.label("Participação  +%d" % int(r["base"])))
    if int(r["good"]) > 0:
        _res_lines.add_child(UIKit.label("Bom tempo  +%d" % int(r["good"])))
    if int(r["excellent"]) > 0:
        _res_lines.add_child(UIKit.label("Excelente  +%d" % int(r["excellent"])))
    if bool(r["capped"]):
        _res_lines.add_child(UIKit.label("Limite diário de bônus atingido. Volte amanhã!", true, Color("ff8a80")))
    _res_total.text = "Você recebeu %d tampinhas (total: %d)" % [int(r["total"]), int(r["tampinhas_after"])]


func _unhandled_input(event: InputEvent) -> void:
    if _result.visible and not _btn_back.disabled and event.is_action_pressed("ui_cancel"):
        get_viewport().set_input_as_handled()
        _ctrl.leave()
