extends Node
## Telas reais da introdução (xvfb-run; ver tests/screenshots.gd).
const OUT := "/tmp/shots/"


func shot(name: String) -> void:
    for i in 3:
        await get_tree().process_frame
    await RenderingServer.frame_post_draw
    get_viewport().get_texture().get_image().save_png(OUT + name + ".png")


func _ready() -> void:
    DirAccess.make_dir_recursive_absolute(OUT)
    GameState.new_game()
    GameState.pending_level = "res://scenes/onboarding/registration_area.tscn"
    var game: Node = load("res://scenes/game.tscn").instantiate()
    add_child(game)
    await get_tree().create_timer(0.6).timeout
    await shot("o1_inicio")
    var ent: Node = game.level.get_node("Entities")
    var t2: Turnstile = ent.get_node("Catraca2")
    game.player.teleport(Vector2(256, 206)); await get_tree().create_timer(0.4).timeout
    t2.interact(game.player)
    await get_tree().create_timer(0.5).timeout
    await shot("o2_negado_exclamacao")
    await get_tree().create_timer(1.2).timeout
    await shot("o3_dialogo_porteiro")
    Dialogue.advance(); Dialogue.advance()
    var terminal: RegistrationTerminal = get_tree().get_first_node_in_group("onb_terminal")
    game.player.teleport(Vector2(552, 258)); await get_tree().create_timer(0.4).timeout
    terminal.interact(game.player)
    await get_tree().create_timer(0.4).timeout
    var cr: CharacterCreator = game.level.get_node("Sequence").creator
    cr.set_name_text("Maria Clara")
    cr.select_option("gender", "feminino"); cr.select_option("hair", "longo"); cr.select_option("hair_color", "azul"); cr.select_option("outfit", "farda")
    await shot("o4_criador")
    cr.try_confirm()
    await get_tree().create_timer(0.5).timeout
    await shot("o5_sucesso")
    await get_tree().create_timer(2.0).timeout
    await shot("o6_interfone")
    Dialogue.skip()
    game.player.teleport(Vector2(256, 206)); await get_tree().create_timer(0.4).timeout
    t2.interact(game.player)
    await get_tree().create_timer(0.6).timeout
    await shot("o7_liberado")
    get_tree().quit()
