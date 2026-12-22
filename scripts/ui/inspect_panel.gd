extends Control
## Tela de inspeção: mostra título e descrição de um objeto/item.
## Obs.: o GDD prevê rotação (frente/verso) e zoom; isso depende de arte e está pendente.

var _panel: PanelContainer
var _title: Label
var _body: Label
var _close: Button
var _pushed_mode: bool = false
var _opened_frame: int = -1


func _ready() -> void:
    theme = UIKit.make_theme()
    UIKit.full_rect(self)
    visible = false
    add_child(UIKit.dim_background())
    _panel = UIKit.centered_panel(Vector2(380, 150))
    var v := VBoxContainer.new()
    _title = UIKit.label("", false, Color("ffe27a"))
    _title.add_theme_font_size_override("font_size", 14)
    _body = UIKit.label("", true)
    _body.custom_minimum_size = Vector2(360, 70)
    _close = UIKit.button("Fechar [E]", close)
    v.add_child(_title)
    v.add_child(_body)
    v.add_child(_close)
    _panel.add_child(v)
    add_child(_panel)
    EventBus.request_inspect.connect(open)


func open(data: Dictionary) -> void:
    _title.text = str(data.get("title", ""))
    _body.text = str(data.get("text", ""))
    _opened_frame = Engine.get_process_frames()
    _pushed_mode = not data.get("keep_mode", false)
    if _pushed_mode:
        GameState.set_mode(GameState.Mode.INSPECT)
    visible = true
    UIKit.focus_later(_close)


func close() -> void:
    if not visible:
        return
    visible = false
    if _pushed_mode:
        GameState.set_mode(GameState.Mode.EXPLORING)


func _unhandled_input(event: InputEvent) -> void:
    if not visible or Engine.get_process_frames() == _opened_frame:
        return
    if event.is_action_pressed("interact") or event.is_action_pressed("pause"):
        get_viewport().set_input_as_handled()
        close()
