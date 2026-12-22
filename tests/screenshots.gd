extends Node
## Captura telas reais para conferência visual (precisa de display/GL; use xvfb-run):
##   xvfb-run -a godot --path . res://tests/screenshots.tscn --rendering-driver opengl3
const OUT := "/tmp/shots/"


func shot(name: String) -> void:
    for i in 4:
        await get_tree().process_frame
    await RenderingServer.frame_post_draw
    get_viewport().get_texture().get_image().save_png(OUT + name + ".png")


func _ready() -> void:
    DirAccess.make_dir_recursive_absolute(OUT)
    var menu: Node = load("res://scenes/main_menu.tscn").instantiate()
    add_child(menu)
    await shot("01_menu")
    menu.queue_free()
    GameState.new_game()
    Inventory.add_tampinhas(23)
    var game: Node = load("res://scenes/game.tscn").instantiate()
    add_child(game)
    await get_tree().create_timer(0.5).timeout
    var player: PlayerController = game.player
    await shot("02_gameplay_spawn")
    player.teleport(Vector2(180, 300)); await get_tree().create_timer(0.4).timeout
    await shot("03_perto_do_mural")
    player.teleport(Vector2(90, 182)); await get_tree().create_timer(0.4).timeout
    await shot("04_perto_do_porteiro")
    Dialogue.start("porteiro_main", "porteiro")
    await get_tree().create_timer(1.6).timeout
    await shot("05_dialogo")
    Dialogue.advance(); Dialogue.advance(); Dialogue.advance()
    await get_tree().create_timer(1.6).timeout
    await shot("06_dialogo_escolhas")
    Dialogue.end()
    Inventory.add_item("rosquinha", 2); Inventory.add_item("caderno_de_anotacoes"); Inventory.add_item("cracha_temporario")
    Inventory.add_item("papel_rasgado"); Inventory.add_item("botton_verde"); Inventory.add_item("amostra_pedra")
    Clues.add_clue("c_aviso_mural"); Clues.add_clue("c_terra_recente"); Clues.add_clue("c_auditorio_interditado")
    Clues.connect_clues("c_terra_recente", "c_amostra_pedra", "azul")
    Clues.add_note("Perguntar ao porteiro sobre a terra")
    Relations.meet("kn"); Relations.change_affinity("kn", 22); Relations.meet("maria")
    Quests.complete_objective("q_auditorio", "falar_porteiro")
    Quests.start("q_botton_perdido")
    await get_tree().create_timer(0.5).timeout
    await shot("07_gameplay_hud_toasts")
    var gm: Control = game.get_node("UI/GameMenu")
    gm.open(0); await shot("08_pausa")
    gm.open(1); await shot("09_inventario")
    gm._tab_nodes[0]._select("papel_rasgado"); await shot("10_inventario_item")
    gm.open(2); await shot("11_missoes")
    gm.open(3); await shot("12_pistas")
    gm.open(4); await shot("13_perfil")
    gm.close()
    EventBus.request_shop.emit("cantina"); await shot("14_loja")
    game.get_node("UI/ShopScreen").close()
    EventBus.request_inspect.emit({"title": "Aviso no mural", "text": "AUDITÓRIO CENTRAL INTERDITADO PARA REFORMA. Ninguém assinou."})
    await shot("15_inspecao")
    game.get_node("UI/InspectPanel").close()
    Clock.set_time(1, 17, 59); Clock.advance(2)
    await get_tree().create_timer(2.4).timeout
    player.teleport(Vector2(560, 175)); await get_tree().create_timer(0.4).timeout
    await shot("16_noite_portao")
    get_tree().quit()
