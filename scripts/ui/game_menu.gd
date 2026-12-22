extends Control
## Menu de pausa com abas: Pausa, Inventário, Missões, Pistas (quadro) e Perfil.
## Atalhos: Esc, I, J, C, P. O jogo fica congelado enquanto o menu está aberto.

const SHORTCUTS := {"menu_inventory": 1, "menu_quests": 2, "menu_clues": 3, "menu_profile": 4}

var _tabs: TabContainer
var _pause_tab: VBoxContainer
var _status: Label
var _confirm_row: HBoxContainer
var _tab_nodes: Array = []


func _ready() -> void:
    theme = UIKit.make_theme()
    UIKit.full_rect(self)
    visible = false
    add_child(UIKit.dim_background())
    var panel := UIKit.centered_panel(Vector2(624, 340))
    _tabs = TabContainer.new()
    _tabs.custom_minimum_size = Vector2(604, 320)
    panel.add_child(_tabs)
    add_child(panel)

    _build_pause_tab()
    _tabs.add_child(_pause_tab)
    for tab in [InventoryTab.new(), QuestsTab.new(), CluesTab.new(), ProfileTab.new()]:
        _tab_nodes.append(tab)
        _tabs.add_child(tab)
    for i in 5:  # ícones das abas
        var icon_name: String = ["", "backpack", "quest", "clue_objeto", "clue_pessoa"][i]
        if icon_name != "":
            _tabs.set_tab_icon(i, Assets.ui_icon(icon_name))
    _tabs.tab_changed.connect(_on_tab_changed)


func _build_pause_tab() -> void:
    _pause_tab = VBoxContainer.new()
    _pause_tab.name = "Pausa"
    _pause_tab.add_theme_constant_override("separation", 6)
    _pause_tab.add_child(UIKit.label("JOGO PAUSADO", false, Color("ffe27a")))
    _pause_tab.add_child(UIKit.button("Continuar", close))
    _pause_tab.add_child(UIKit.button("Salvar jogo", _on_save))
    _pause_tab.add_child(UIKit.button("Voltar ao menu inicial", _ask_exit))
    _confirm_row = HBoxContainer.new()
    _confirm_row.visible = false
    _confirm_row.add_child(UIKit.label("Salvar e sair?"))
    _confirm_row.add_child(UIKit.button("Sim", _exit_to_menu))
    _confirm_row.add_child(UIKit.button("Não", func() -> void: _confirm_row.visible = false))
    _pause_tab.add_child(_confirm_row)
    _status = UIKit.label("", false, Color("9be59b"))
    _pause_tab.add_child(_status)


func open(tab: int = 0) -> void:
    GameState.set_mode(GameState.Mode.PAUSED)
    visible = true
    _confirm_row.visible = false
    _status.text = ""
    _tabs.current_tab = tab
    _on_tab_changed(tab)


func close() -> void:
    if not visible:
        return
    visible = false
    GameState.set_mode(GameState.Mode.EXPLORING)


func _on_tab_changed(index: int) -> void:
    if index >= 1 and index - 1 < _tab_nodes.size():
        _tab_nodes[index - 1].refresh()


func _on_save() -> void:
    _status.text = "Jogo salvo." if SaveSystem.save_game() else "ERRO ao salvar!"


func _ask_exit() -> void:
    _confirm_row.visible = true


func _exit_to_menu() -> void:
    SaveSystem.save_game()
    visible = false
    GameState.session_started = false
    GameState.set_mode(GameState.Mode.MENU)
    get_tree().change_scene_to_file("res://scenes/main_menu.tscn")


func _unhandled_input(event: InputEvent) -> void:
    if event.is_action_pressed("pause"):
        if visible:
            get_viewport().set_input_as_handled()
            close()
        elif GameState.is_exploring():
            get_viewport().set_input_as_handled()
            open(0)
        return
    for action in SHORTCUTS:
        if event.is_action_pressed(action):
            var tab: int = SHORTCUTS[action]
            if visible and _tabs.current_tab == tab:
                get_viewport().set_input_as_handled()
                close()
            elif visible or GameState.is_exploring():
                get_viewport().set_input_as_handled()
                open(tab)
            return
