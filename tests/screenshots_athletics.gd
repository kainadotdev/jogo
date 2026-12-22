extends Node
## Telas reais do minigame de atletismo (use xvfb-run; ver tests/screenshots.gd).
const OUT := "/tmp/shots/"


func shot(name: String) -> void:
    for i in 3:
        await get_tree().process_frame
    await RenderingServer.frame_post_draw
    get_viewport().get_texture().get_image().save_png(OUT + name + ".png")


func _ready() -> void:
    DirAccess.make_dir_recursive_absolute(OUT)
    GameState.new_game()
    Inventory.add_tampinhas(12)
    AthleticsManager.scene_changes_enabled = false
    var game: Node = load("res://scenes/game.tscn").instantiate()
    add_child(game)
    await get_tree().create_timer(0.4).timeout
    game.player.teleport(Vector2(715, 192)); await get_tree().create_timer(0.5).timeout
    await shot("a1_entrada_mapa")
    game.player.focus.interact(game.player)
    await get_tree().create_timer(1.8).timeout
    await shot("a2_confirmacao")
    Dialogue.choose(0)
    await get_tree().process_frame
    game.queue_free()
    await get_tree().create_timer(0.3).timeout
    var scene: RaceController = load(AthleticsManager.MINIGAME_SCENE).instantiate()
    add_child(scene)
    await get_tree().create_timer(0.5).timeout
    await shot("a3_intro")
    scene.begin_countdown()
    await get_tree().create_timer(0.5).timeout
    await shot("a4_contagem_3")
    await get_tree().create_timer(2.65).timeout
    await shot("a5_vai")
    var t := 0.0
    var n := 0
    while scene.state == RaceController.State.RUNNING and t < 40.0:
        scene.tap()
        await get_tree().create_timer(0.11).timeout
        t += 0.11
        n += 1
        if n == 30: await shot("a6_correndo_inicio")
        if n == 70: await shot("a7_correndo_meio")
    await get_tree().create_timer(0.35).timeout
    await shot("a8_chegada")
    await get_tree().create_timer(2.6).timeout
    await shot("a9_resultado")
    get_tree().quit()
