class_name UIKit
extends RefCounted
## Helpers para montar interface por código com visual consistente.

const FONT_SIZE := 12
const COLOR_PANEL := Color(0.09, 0.10, 0.14, 0.96)
const COLOR_BORDER := Color(0.45, 0.55, 0.75)
const COLOR_DIM := Color(0, 0, 0, 0.6)
const COLOR_MUTED := Color(0.7, 0.72, 0.8)

static var _theme: Theme = null


static func make_theme() -> Theme:
    if _theme == null:
        _theme = load("res://assets/ui/theme/dvd_theme.tres") as Theme
    return _theme


static func label(text: String = "", wrap: bool = false, color: Color = Color.WHITE) -> Label:
    var l := Label.new()
    l.text = text
    l.add_theme_color_override("font_color", color)
    if wrap:
        l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
        l.custom_minimum_size.x = 120
    return l


static func button(text: String, callback: Callable = Callable()) -> Button:
    var b := Button.new()
    b.text = text
    if callback.is_valid():
        b.pressed.connect(callback)
    return b


static func clear(container: Node) -> void:
    for c in container.get_children():
        container.remove_child(c)
        c.queue_free()


static func ignore_mouse(node: Control) -> void:
    node.mouse_filter = Control.MOUSE_FILTER_IGNORE


static func full_rect(c: Control) -> void:
    c.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)


static func dim_background() -> ColorRect:
    var r := ColorRect.new()
    r.color = COLOR_DIM
    full_rect(r)
    return r


static func centered_panel(size: Vector2) -> PanelContainer:
    var p := PanelContainer.new()
    p.custom_minimum_size = size
    p.set_anchors_and_offsets_preset(Control.PRESET_CENTER)
    p.grow_horizontal = Control.GROW_DIRECTION_BOTH
    p.grow_vertical = Control.GROW_DIRECTION_BOTH
    return p


static func color_from_hex(hex: String, fallback: Color = Color.GRAY) -> Color:
    return Color(hex) if Color.html_is_valid(hex) else fallback


static func focus_later(c: Control) -> void:
    _do_focus.bind(c).call_deferred()


static func _do_focus(c: Control) -> void:
    if is_instance_valid(c) and c.is_inside_tree() and c.is_visible_in_tree():
        c.grab_focus()


static var _swatches: Dictionary = {}


## Quadradinho colorido 8x8 (legenda das conexões do quadro de pistas).
static func swatch(c: Color, size: int = 8) -> Texture2D:
    var key := "%s_%d" % [c.to_html(), size]
    if not _swatches.has(key):
        var img := Image.create(size, size, false, Image.FORMAT_RGBA8)
        img.fill(Color("1b1b26"))
        img.fill_rect(Rect2i(1, 1, size - 2, size - 2), c)
        _swatches[key] = ImageTexture.create_from_image(img)
    return _swatches[key]
