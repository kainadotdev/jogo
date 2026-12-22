extends SceneTree
## Gera assets/ui/theme/dvd_theme.tres (tema pixel art 9-slice + fonte bitmap).
## Uso: godot --headless --path . --script res://tools/build_theme.gd

const T := "res://assets/ui/theme/"
const INK := Color("e8ecff")
const MUTED := Color("9aa3b5")


func sbt(file: String, margin: int, content_x: int = -1, content_y: int = -1) -> StyleBoxTexture:
    var s := StyleBoxTexture.new()
    s.texture = load(T + file + ".png")
    s.texture_margin_left = margin
    s.texture_margin_right = margin
    s.texture_margin_top = margin
    s.texture_margin_bottom = margin
    s.content_margin_left = content_x if content_x >= 0 else margin
    s.content_margin_right = content_x if content_x >= 0 else margin
    s.content_margin_top = content_y if content_y >= 0 else margin
    s.content_margin_bottom = content_y if content_y >= 0 else margin
    s.draw_center = true
    return s


func _init() -> void:
    var t := Theme.new()
    t.default_font = load("res://assets/ui/fonts/dvd_pixel.fnt")
    t.default_font_size = 11

    t.set_color("font_color", "Label", INK)
    t.set_constant("line_spacing", "Label", 0)

    # painéis
    t.set_stylebox("panel", "PanelContainer", sbt("panel_dark", 8, 8, 7))
    t.set_stylebox("panel", "Panel", sbt("panel_dark", 8))
    t.add_type("DialogPanel")
    t.set_type_variation("DialogPanel", "PanelContainer")
    t.set_stylebox("panel", "DialogPanel", sbt("panel_dialog", 10, 11, 9))

    # botões
    for type_name in ["Button", "OptionButton", "CheckButton"]:
        t.set_stylebox("normal", type_name, sbt("button_normal", 4, 8, 4))
        t.set_stylebox("hover", type_name, sbt("button_hover", 4, 8, 4))
        t.set_stylebox("pressed", type_name, sbt("button_pressed", 4, 8, 5))
        t.set_stylebox("disabled", type_name, sbt("button_disabled", 4, 8, 4))
        var focus := sbt("button_focus", 4, 8, 4)
        focus.draw_center = false
        t.set_stylebox("focus", type_name, focus)
        t.set_color("font_color", type_name, INK)
        t.set_color("font_hover_color", type_name, Color.WHITE)
        t.set_color("font_pressed_color", type_name, Color("ffe27a"))
        t.set_color("font_focus_color", type_name, Color.WHITE)
        t.set_color("font_disabled_color", type_name, Color("6b7087"))
        t.set_constant("h_separation", type_name, 4)
    # botão de slot de inventário
    t.add_type("SlotButton")
    t.set_type_variation("SlotButton", "Button")
    t.set_stylebox("normal", "SlotButton", sbt("slot_normal", 4, 3, 3))
    t.set_stylebox("hover", "SlotButton", sbt("slot_hover", 4, 3, 3))
    t.set_stylebox("pressed", "SlotButton", sbt("slot_selected", 4, 3, 3))
    t.set_stylebox("focus", "SlotButton", sbt("slot_selected", 4, 3, 3))

    # abas
    t.set_stylebox("tab_selected", "TabContainer", sbt("tab_selected", 4, 7, 3))
    t.set_stylebox("tab_unselected", "TabContainer", sbt("tab_unselected", 4, 7, 3))
    t.set_stylebox("tab_hovered", "TabContainer", sbt("tab_hover", 4, 7, 3))
    t.set_stylebox("tab_focus", "TabContainer", sbt("tab_selected", 4, 7, 3))
    t.set_stylebox("panel", "TabContainer", sbt("panel_dark", 8, 8, 7))
    t.set_color("font_selected_color", "TabContainer", Color("ffe27a"))
    t.set_color("font_unselected_color", "TabContainer", MUTED)
    t.set_color("font_hovered_color", "TabContainer", Color.WHITE)
    t.set_constant("side_margin", "TabContainer", 6)

    # campos de texto e listas
    t.set_stylebox("normal", "LineEdit", sbt("panel_inset", 4, 5, 3))
    var le_focus := sbt("inset_focus", 4, 5, 3)
    t.set_stylebox("focus", "LineEdit", le_focus)
    t.set_color("font_color", "LineEdit", INK)
    t.set_color("font_placeholder_color", "LineEdit", Color("6b7087"))
    t.set_color("caret_color", "LineEdit", Color("ffe27a"))
    t.set_stylebox("panel", "ItemList", sbt("panel_inset", 4, 4, 3))
    t.set_stylebox("focus", "ItemList", StyleBoxEmpty.new())
    var sel := sbt("list_selected", 2, 4, 2)
    t.set_stylebox("selected", "ItemList", sel)
    t.set_stylebox("selected_focus", "ItemList", sel)
    t.set_color("font_color", "ItemList", INK)
    t.set_color("font_selected_color", "ItemList", Color.WHITE)
    t.set_constant("v_separation", "ItemList", 2)
    t.set_constant("icon_margin", "ItemList", 4)
    t.set_stylebox("normal", "RichTextLabel", StyleBoxEmpty.new())
    t.set_color("default_color", "RichTextLabel", INK)
    t.set_stylebox("panel", "PopupMenu", sbt("panel_dark", 8, 6, 5))
    t.set_stylebox("hover", "PopupMenu", sbt("list_selected", 2, 4, 2))
    t.set_color("font_color", "PopupMenu", INK)

    # barras de rolagem
    for type_name in ["VScrollBar", "HScrollBar"]:
        var g := sbt("scroll_grabber", 3, 0, 0)
        t.set_stylebox("grabber", type_name, g)
        t.set_stylebox("grabber_pressed", type_name, sbt("scroll_grabber_hl", 3, 0, 0))
        t.set_stylebox("grabber_highlight", type_name, sbt("scroll_grabber_hl", 3, 0, 0))
        t.set_stylebox("scroll", type_name, sbt("scroll_track", 2, 0, 0))
        t.set_stylebox("scroll_focus", type_name, sbt("scroll_track", 2, 0, 0))

    var err := ResourceSaver.save(t, "res://assets/ui/theme/dvd_theme.tres")
    print("tema salvo: ", err == OK)
    quit(0 if err == OK else 1)
