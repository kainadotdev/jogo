extends Control
## Tela inicial: ilustração do campus ao entardecer, logo e botões (Novo jogo, Continuar, Sair).
## (Configurações e Extras do GDD ainda não implementados — por isso não há botões para eles.)

var _continue: Button
var _info: Label


func _ready() -> void:
    theme = UIKit.make_theme()
    GameState.set_mode(GameState.Mode.MENU)
    UIKit.full_rect(self)
    var bg := TextureRect.new()
    bg.texture = load("res://assets/ui/menu_bg.png")
    bg.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
    bg.stretch_mode = TextureRect.STRETCH_SCALE
    UIKit.full_rect(bg)
    add_child(bg)

    var logo := TextureRect.new()
    logo.texture = load("res://assets/ui/logo_dvd.png")
    logo.set_anchors_and_offsets_preset(Control.PRESET_CENTER_TOP)
    logo.grow_horizontal = Control.GROW_DIRECTION_BOTH
    logo.position.y = 14
    add_child(logo)

    var panel := UIKit.centered_panel(Vector2(150, 0))
    panel.set_anchors_and_offsets_preset(Control.PRESET_CENTER_BOTTOM)
    panel.grow_horizontal = Control.GROW_DIRECTION_BOTH
    panel.grow_vertical = Control.GROW_DIRECTION_BEGIN
    panel.position.y -= 70
    var v := VBoxContainer.new()
    v.add_theme_constant_override("separation", 4)
    var new_btn := UIKit.button("Novo jogo", _on_new)
    v.add_child(new_btn)
    v.add_child(UIKit.button("Testar: introdução (cadastro)", _on_intro))
    _continue = UIKit.button("Continuar", _on_continue)
    _continue.disabled = not SaveSystem.has_save()
    v.add_child(_continue)
    v.add_child(UIKit.button("Sair", func() -> void: get_tree().quit()))
    _info = UIKit.label("", true, Color("ff8a80"))
    v.add_child(_info)
    panel.add_child(v)
    add_child(panel)
    new_btn.grab_focus()


func _on_new() -> void:
    GameState.new_game()
    get_tree().change_scene_to_file("res://scenes/game.tscn")


## Introdução: começa na calçada da portaria; a entrada pela esquerda leva ao saguão de cadastro.
func _on_intro() -> void:
    GameState.new_game()
    GameState.pending_level = "res://scenes/levels/portaria_exterior.tscn"
    get_tree().change_scene_to_file("res://scenes/game.tscn")


func _on_continue() -> void:
    if SaveSystem.load_game():
        get_tree().change_scene_to_file("res://scenes/game.tscn")
    else:
        _info.text = "Não foi possível carregar o save."
