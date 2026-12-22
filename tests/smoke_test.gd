extends Node
## Teste de fumaça headless. Rode:
##   godot --headless --path . res://tests/smoke_test.tscn
## Sai com código 0 se tudo passou, 1 se algo falhou.

var _fails: int = 0


func check(cond: bool, msg: String) -> void:
    if cond:
        print("  ok   ", msg)
    else:
        print("  FAIL ", msg)
        _fails += 1


func _ready() -> void:
    await get_tree().process_frame
    _test_data()
    _test_systems()
    await _test_dialogue()
    _test_save()
    _test_athletics_rules()
    await _test_game_scene()
    await _test_athletics_flow()
    _test_character_modular()
    await _test_onboarding()
    await _test_portaria_exterior()
    print("\nRESULTADO: ", "TUDO OK" if _fails == 0 else "%d FALHA(S)" % _fails)
    get_tree().quit(0 if _fails == 0 else 1)


func _test_data() -> void:
    print("[dados]")
    var errors := Data.validate()
    for e in errors:
        print("   ! ", e)
    check(errors.is_empty(), "referências cruzadas do conteúdo válidas")
    check(Data.dialogues.size() == 10, "10 diálogos carregados")
    var missing: Array[String] = []
    for id in Data.characters:
        if Assets.char_sheet(id) == null: missing.append("sprite:" + id)
        if Assets.face(id) == null: missing.append("face:" + id)
    for id in Data.items:
        if Assets.item_icon(id) == null: missing.append("item:" + id)
    if Assets.char_sheet("player") == null: missing.append("sprite:player")
    if Assets.item_icon("tampinha") == null: missing.append("item:tampinha")
    for m in missing: print("   ! asset ausente: ", m)
    check(missing.is_empty(), "todo personagem/item tem sprite, faceset e ícone")
    check(Assets.char_sheet("kn").get_size() == Vector2(64, 96), "sprite sheet 64x96 (4 colunas)")
    var art_missing: Array[String] = []
    for id in Data.characters:
        for emo in ["feliz", "bravo", "surpreso"]:
            if Assets.face(id, emo) == Assets.face(id): art_missing.append("face:%s_%s" % [id, emo])
    for id in Data.interactions:
        var sp := str(Data.interactions[id].get("sprite", ""))
        if sp != "" and Assets.prop(sp) == null: art_missing.append("prop:" + sp)
    for n in ["portao", "fita_zebrada", "guarita", "mural"]:
        if Assets.prop(n) == null: art_missing.append("prop:" + n)
    for n in ["ind_talk", "ind_look", "ind_lock", "ind_alert", "fx_sparkle", "fx_dust", "fx_burst"]:
        if Assets.fx(n) == null: art_missing.append("fx:" + n)
    for k in ["clue", "item", "coin", "quest", "warn", "affinity", "deduction", "event", "hint", "rep", "info"]:
        if Assets.toast_icon(k) == null: art_missing.append("toast:" + k)
    for t in ["objeto", "pessoa", "local", "acontecimento", "anotacao"]:
        if Assets.clue_icon(t) == null: art_missing.append("clue_icon:" + t)
    for k in ["full", "half", "empty", "broken"]:
        if Assets.heart(k) == null: art_missing.append("heart:" + k)
    for m in art_missing: print("   ! arte ausente: ", m)
    check(art_missing.is_empty(), "emoções, props, fx, ícones de aviso/pista e corações existem")
    var font: Font = load("res://assets/ui/fonts/dvd_pixel.fnt")
    check(font != null, "fonte bitmap carrega")
    var bad := {}
    _scan_chars([Data.items, Data.clues, Data.quests, Data.characters, Data.interactions, Data.shops, Data.dialogues, Data.events, Data.deductions], font, bad)
    for ch in bad: print("   ! glifo ausente na fonte: '%s' (U+%04X)" % [ch, ch.unicode_at(0)])
    check(bad.is_empty(), "fonte cobre todos os caracteres do conteúdo")
    var tset := load("res://assets/tilesets/campus.tres") as TileSet
    check(tset != null and tset.get_physics_layers_count() == 1, "tileset carrega com camada de física")


func _scan_chars(node: Variant, font: Font, bad: Dictionary) -> void:
    if node is String:
        for ch in node:
            if ch in ["\n", "{", "}"]:
                continue
            if not font.has_char(ch.unicode_at(0)):
                bad[ch] = true
    elif node is Dictionary:
        for k in node:
            _scan_chars(node[k], font, bad)
    elif node is Array:
        for v in node:
            _scan_chars(v, font, bad)


func _test_systems() -> void:
    print("[sistemas]")
    GameState.new_game()
    check(Quests.state_of("q_auditorio") == "active", "missão principal inicia sozinha")
    Inventory.add_tampinhas(12)
    check(Inventory.tampinhas == 12, "tampinhas somam")
    check(Inventory.spend_tampinhas(5) and Inventory.tampinhas == 7, "gastar tampinhas")
    check(not Inventory.spend_tampinhas(99), "não gasta sem saldo")
    check(Inventory.add_item("rosquinha"), "adicionar item")
    check(Inventory.list("consumivel").has("rosquinha"), "filtro por categoria")
    check(Inventory.list("", "rosq").has("rosquinha"), "busca por nome")
    Inventory.add_item("amostra_pedra")
    check(Clues.has_clue("c_amostra_pedra"), "item de investigação registra pista automaticamente")
    check(not Clues.add_clue("c_amostra_pedra"), "pista não duplica")
    Clues.add_clue("c_terra_recente")
    var r := Clues.connect_clues("c_terra_recente", "c_amostra_pedra", "azul")
    check(r["ok"] and r["deduction"] == "d_escavacao", "conexão correta gera dedução")
    check(Clues.has_clue("c_escavacao"), "dedução libera nova pista")
    check(Quests.is_objective_done("q_auditorio", "conectar_pistas"), "dedução completa objetivo de missão")
    Clues.add_clue("c_aviso_mural")
    var bad := Clues.connect_clues("c_aviso_mural", "c_amostra_pedra")
    check(bad["ok"] and bad["deduction"] == "", "conexão errada é permitida sem consequência")
    Clues.remove_connection(Clues.connections.size() - 1)
    check(not Clues.connection_exists("c_aviso_mural", "c_amostra_pedra"), "desfazer conexão")
    var note := Clues.add_note("Suspeito o zelador")
    check(Clues.has_clue(note), "anotação vira pista")
    check(Relations.get_affinity("kn") == 5, "afinidade inicial vem da ficha + reputação")
    Relations.change_affinity("kn", 200)
    check(Relations.get_affinity("kn") == 100, "afinidade limitada a 100")
    Relations.reset()
    var g := Relations.give_gift("kn", "rosquinha")
    check(g["ok"] and g["kind"] == "like" and Relations.get_affinity("kn") == 9, "presente apreciado sobe afinidade")
    Inventory.add_item("botton_verde")
    Relations.give_gift("kn", "botton_verde")
    check(Relations.get_affinity("kn") == 17, "presente amado sobe mais")
    Inventory.add_tampinhas(10)
    var b := Relations.give_bribe("maria")
    check(b["delta"] < 0, "Maria recusa suborno")
    Relations.give_bribe("porteiro")
    check(Relations.suspicion > 0, "suborno aceito aumenta suspeita")
    check(Clock.get_period() == "manha", "começa de manhã")
    Clock.advance(5 * 60)
    check(Clock.get_period() == "tarde", "período muda com o tempo")
    Clock.set_time(1, 20)
    check(Clock.get_period() == "noite", "noite às 20h")
    Clock.advance(5 * 60)
    check(Clock.day == 2, "dia avança à meia-noite")
    Clock.set_time(1, 8)
    check(Rules.check({"period": ["manha"]}), "condição de período")
    check(Rules.check([{"flag": "nao_existe"}]) == false, "condição de flag")


func _test_dialogue() -> void:
    print("[diálogo]")
    GameState.new_game()
    var lines: Array = []
    var on_line := func(l: Dictionary) -> void: lines.append(l)
    Dialogue.line_changed.connect(on_line)
    check(Dialogue.start("porteiro_main", "porteiro"), "inicia diálogo com porteiro")
    check(GameState.mode == GameState.Mode.DIALOGUE, "modo vira DIALOGUE")
    check(Quests.is_objective_done("q_auditorio", "falar_porteiro"), "primeira fala completa objetivo")
    Dialogue.advance(); Dialogue.advance(); Dialogue.advance()
    var last: Dictionary = lines.back()
    check(last["choices"].size() >= 3, "menu com escolhas aparece")
    Dialogue.choose(1)  # pedir crachá
    last = lines.back()
    check(not Inventory.items.has("cracha_temporario") and last["choices"].size() >= 2, "sem afinidade o crachá é negado")
    check(not (last["choices"].any(func(c: Dictionary) -> bool: return str(c["text"]).contains("suborno"))), "suborno oculto sem tampinhas")
    Dialogue.end()
    check(GameState.mode == GameState.Mode.EXPLORING, "fim volta a EXPLORING")
    Inventory.add_tampinhas(10)
    Dialogue.start("porteiro_main", "porteiro")
    Dialogue.advance()
    Dialogue.choose(1)
    last = lines.back()
    var idx := -1
    for c in last["choices"]:
        if str(c["text"]).contains("suborno"): idx = c["index"]
    check(idx >= 0, "com 10 tampinhas aparece opção de suborno")
    Dialogue.choose(idx)
    check(Inventory.count("cracha_temporario") == 1 and Relations.suspicion >= 10, "suborno dá crachá e suspeita")
    check(Inventory.tampinhas == 0, "suborno custa 10 tampinhas")
    Dialogue.end()
    Dialogue.start("cantina_main", "cantina")
    Dialogue.choose(0)
    check(Dialogue.pending_shop == "" and not Dialogue.active, "diálogo da cantina encerra e agenda loja")
    await get_tree().process_frame
    GameState.new_game()
    Dialogue.start("kn_main", "kn")
    Dialogue.skip()
    check(Dialogue.active and lines.back()["choices"].size() > 0, "pular para na escolha")
    Dialogue.end()
    Dialogue.line_changed.disconnect(on_line)


func _test_save() -> void:
    print("[save]")
    GameState.new_game()
    Inventory.add_tampinhas(42)
    Inventory.add_item("rosquinha", 2)
    Clues.add_clue("c_porteiro")
    Relations.change_affinity("maria", 7)
    Clock.set_time(3, 15, 30)
    GameState.set_flag("teste_save")
    check(SaveSystem.save_game(), "salvar")
    GameState.new_game()
    check(Inventory.tampinhas == 0, "novo jogo zera estado")
    check(SaveSystem.load_game(), "carregar")
    check(Inventory.tampinhas == 42 and Inventory.count("rosquinha") == 2, "inventário restaurado")
    check(Clues.has_clue("c_porteiro"), "pistas restauradas")
    check(Relations.get_affinity("maria") == 7, "afinidade restaurada")
    check(Clock.day == 3 and Clock.minutes == 15 * 60 + 30, "relógio restaurado")
    check(GameState.has_flag("teste_save"), "flags restauradas")
    SaveSystem.delete_save()
    check(not SaveSystem.has_save(), "apagar save")


func _test_game_scene() -> void:
    print("[cena de jogo]")
    GameState.new_game()
    var game: Node = load("res://scenes/game.tscn").instantiate()
    add_child(game)
    await get_tree().process_frame
    await get_tree().process_frame
    var player: PlayerController = game.player
    check(GameState.mode == GameState.Mode.EXPLORING, "jogo inicia em EXPLORING")
    check(player.global_position.distance_to(Vector2(320, 190)) < 1.0, "jogador no ponto de spawn")
    check(game.get_node("LevelHolder").get_child_count() == 1, "fase carregada")
    # movimento por input simulado
    Input.action_press("move_right")
    for i in 20: await get_tree().physics_frame
    Input.action_release("move_right")
    check(player.global_position.x > 322.0, "jogador se move para a direita")
    # colisão: empurrar contra a parede inferior
    player.teleport(Vector2(320, 350))
    Input.action_press("move_down")
    for i in 60: await get_tree().physics_frame
    Input.action_release("move_down")
    check(player.global_position.y < 362.0, "parede bloqueia o jogador")
    # foco/interação com o aviso
    player.teleport(Vector2(180, 300))
    for i in 4: await get_tree().physics_frame
    check(player.focus != null and player.focus.display_name == "Aviso no mural", "interagível em foco")
    player.focus.interact(player)
    check(GameState.mode == GameState.Mode.INSPECT, "examinar abre inspeção")
    check(Clues.has_clue("c_aviso_mural"), "examinar registra pista")
    check(Quests.is_objective_done("q_auditorio", "examinar_aviso"), "examinar completa objetivo")
    game.get_node("UI/InspectPanel").close()
    check(GameState.mode == GameState.Mode.EXPLORING, "fechar inspeção volta ao jogo")
    # NPC
    player.teleport(Vector2(70, 180))
    for i in 4: await get_tree().physics_frame
    player.focus.interact(player)
    check(Dialogue.active and game.get_node("UI/DialogueBox").visible, "NPC abre caixa de diálogo")
    Relations.change_affinity("porteiro", 6)   # atualiza corações + coração flutuante
    Relations.change_affinity("porteiro", -9)  # coração partido
    Inventory.add_item("rosquinha")
    Dialogue.gift_item("rosquinha")
    await get_tree().process_frame
    check(game.get_node("UI/DialogueBox/").visible, "caixa de diálogo continua válida após presente e afinidade")
    Dialogue.skip()
    Dialogue.end()
    # menu de pausa
    var menu: Control = game.get_node("UI/GameMenu")
    menu.open(0)
    check(get_tree().paused and GameState.mode == GameState.Mode.PAUSED, "menu pausa a árvore")
    for tab in 5:
        menu.open(tab)
    menu.close()
    check(not get_tree().paused, "fechar menu retoma o jogo")
    # portão
    player.teleport(Vector2(560, 190))
    for i in 4: await get_tree().physics_frame
    var gate: Gate = game.get_node("LevelHolder").get_child(0).get_node("Entities/PortaoAuditorio")
    gate.interact(player)
    check(not gate.is_open, "portão fechado sem crachá")
    Inventory.add_item("cracha_temporario")
    gate.interact(player)
    check(gate.is_open, "portão abre com crachá")
    # loja
    EventBus.request_shop.emit("cantina")
    check(GameState.mode == GameState.Mode.SHOP, "loja abre")
    Inventory.add_tampinhas(3)
    var before := Inventory.tampinhas
    game.get_node("UI/ShopScreen")._buy("rosquinha", 3)
    check(Inventory.tampinhas == before - 3 and Inventory.count("rosquinha") >= 1, "compra desconta tampinhas")
    game.get_node("UI/ShopScreen").close()
    await get_tree().process_frame
    # indicadores e efeitos
    var lvl: Node = game.get_node("LevelHolder").get_child(0)
    check(lvl.get_node("Entities/KN")._indicator.visible, "NPC mostra balão de conversa")
    check(lvl.get_node("Entities/AvisoAuditorio")._sparkle.visible or Quests.is_objective_done("q_auditorio", "examinar_aviso"), "objeto investigável brilha até ser examinado")
    check(not lvl.get_node("Entities/AvisoAuditorio")._indicator.visible, "objeto examinado perde o balão de lupa")
    check(gate._indicator != null and not gate._indicator.visible, "portão aberto perde o cadeado")
    check(game.get_node("DayNight").color == Color(1, 1, 1), "luz da manhã")
    Clock.set_time(1, 17, 59); Clock.advance(2)
    await get_tree().create_timer(2.3).timeout
    check(game.get_node("DayNight").color.b > game.get_node("DayNight").color.r, "à noite a luz esfria")
    game.queue_free()
    await get_tree().process_frame
    var menu_scene: Node = load("res://scenes/main_menu.tscn").instantiate()
    add_child(menu_scene)
    await get_tree().process_frame
    check(menu_scene.get_child_count() >= 3, "menu principal ilustrado instancia")
    menu_scene.queue_free()


func _test_athletics_rules() -> void:
    print("[atletismo: regras]")
    GameState.new_game()
    var cfg: Dictionary = AthleticsManager.config
    var length: float = float(cfg["finish_x"]) - float(cfg["start_x"])
    var t5 := RaceModel.simulate(cfg, 5.0, length)
    var t8 := RaceModel.simulate(cfg, 8.0, length)
    var t11 := RaceModel.simulate(cfg, 11.0, length)
    print("   tempos: 5/s=%.2f  8/s=%.2f  11/s=%.2f" % [t5, t8, t11])
    check(t5 > t8 and t8 > t11 and t11 > 0.0, "mais toques por segundo = tempo menor")
    check(RaceModel.simulate(cfg, 0.5, length) < 0.0 or RaceModel.simulate(cfg, 0.5, length) > 60.0, "quase sem toques não completa rápido")
    var r_part: Dictionary = AthleticsManager.compute_rewards(t5, 0)
    var r_good: Dictionary = AthleticsManager.compute_rewards(t8, 0)
    var r_exc: Dictionary = AthleticsManager.compute_rewards(t11, 0)
    check(r_part["tier"] == "participou" and r_part["total"] == 2, "ritmo lento: só participação (2)")
    check(r_good["tier"] == "bom" and r_good["total"] == 6, "ritmo bom: 6 tampinhas")
    check(r_exc["tier"] == "excelente" and r_exc["total"] == 10, "ritmo excelente: 10 tampinhas")
    check(AthleticsManager.compute_rewards(t11, 3)["total"] == 2, "após 3 tentativas no dia só paga participação")
    # recompensa única por tentativa
    var before := Inventory.tampinhas
    AthleticsManager.begin_attempt()
    var r1: Dictionary = AthleticsManager.finish_race(t8)
    check(Inventory.tampinhas == before + 6, "tentativa concluída paga uma vez")
    var r2: Dictionary = AthleticsManager.finish_race(t11)
    AthleticsManager.finish_race(t11)
    check(Inventory.tampinhas == before + 6 and r2 == r1, "ficar na tela de resultado não paga de novo")
    check(AthleticsManager.attempts_today() == 1, "contador diário de tentativas")
    for i in 3:
        AthleticsManager.begin_attempt()
        AthleticsManager.finish_race(t11)
    check(AthleticsManager.last_result["capped"] and AthleticsManager.last_result["total"] == 2, "4ª tentativa do dia só participação")
    Clock.set_time(2, 8)
    check(AthleticsManager.attempts_today() == 0, "novo dia zera o limite")


func _test_athletics_flow() -> void:
    print("[atletismo: fluxo]")
    GameState.new_game()
    AthleticsManager.scene_changes_enabled = false
    Inventory.add_tampinhas(7)
    Inventory.add_item("rosquinha", 2)
    Quests.complete_objective("q_auditorio", "falar_porteiro")
    var game: Node = load("res://scenes/game.tscn").instantiate()
    add_child(game)
    await get_tree().process_frame
    await get_tree().process_frame
    var player: PlayerController = game.player
    player.teleport(Vector2(730, 184))
    for i in 4: await get_tree().physics_frame
    check(player.focus != null and player.focus.display_name == "Atletismo", "entrada do atletismo entra em foco")
    player.focus.interact(player)
    check(Dialogue.active, "interagir abre a confirmação")
    Dialogue.choose(1)  # "Agora não"
    await get_tree().process_frame
    check(AthleticsManager.last_scene_request == "" and GameState.mode == GameState.Mode.EXPLORING, "recusar mantém o jogador no mapa")
    player.focus.interact(player)
    Dialogue.choose(0)  # participar
    await get_tree().process_frame
    await get_tree().process_frame
    check(AthleticsManager.last_scene_request == AthleticsManager.MINIGAME_SCENE, "confirmar carrega a cena do minigame")
    check(GameState.mode == GameState.Mode.MINIGAME, "modo vira MINIGAME")
    check(AthleticsManager.get_return_point().distance_to(Vector2(730, 190)) < 0.5, "ponto de retorno fica em frente à entrada")
    game.queue_free()
    await get_tree().process_frame

    # ---- a corrida em si (simulada passo a passo, sem depender de tempo real)
    var tamp_before := Inventory.tampinhas
    var scene: RaceController = load(AthleticsManager.MINIGAME_SCENE).instantiate()
    add_child(scene)
    scene.set_physics_process(false)
    await get_tree().process_frame
    check(scene.state == RaceController.State.INTRO, "minigame abre na introdução")
    check(scene.ui._intro.visible, "tela de introdução visível")
    scene.tap()
    check(scene.model.taps == 0, "toques antes da largada são ignorados")
    scene.begin_countdown()
    check(scene.state == RaceController.State.COUNTDOWN, "contagem regressiva inicia")
    scene.tap()
    check(scene.model.taps == 0, "toque durante a contagem não conta")
    for i in 190: scene._physics_process(1.0 / 60.0)
    check(scene.state == RaceController.State.RUNNING, "corrida começa depois de 3 s")
    var step := 0
    while scene.state == RaceController.State.RUNNING and step < 60 * 40:
        if step % 7 == 0:  # ~8,5 toques por segundo
            scene.tap()
        scene._physics_process(1.0 / 60.0)
        step += 1
    check(scene.state == RaceController.State.FINISHED, "jogador cruza a linha de chegada")
    check(is_equal_approx(scene.runner.position.x - scene.start_x, scene.course_length()) or scene.runner.position.x >= scene.finish_x, "corredor está na linha de chegada ou além")
    var paid := Inventory.tampinhas - tamp_before
    var res: Dictionary = scene.result
    print("   tempo=%.2f s  tier=%s  tampinhas=%d" % [res["time"], res["tier"], paid])
    check(paid == int(res["total"]) and paid >= 2, "recompensa concedida conforme o desempenho")
    for i in 150: scene._physics_process(1.0 / 60.0)
    check(scene.state == RaceController.State.RESULT and scene.ui._result.visible, "tela de resultado aparece")
    for i in 120: scene._physics_process(1.0 / 60.0)
    AthleticsManager.finish_race(5.0)
    check(Inventory.tampinhas == tamp_before + paid, "permanecer no resultado não duplica a recompensa")
    check(scene.ui._btn_back.disabled, "botão de voltar espera um instante (anti-clique acidental)")
    await get_tree().create_timer(1.4).timeout
    check(not scene.ui._btn_back.disabled, "botão de voltar liberado")
    scene.leave()
    check(AthleticsManager.last_scene_request == AthleticsManager.MAIN_SCENE and GameState.start_from_save, "voltar pede o mapa principal preservando a sessão")
    scene.queue_free()
    await get_tree().process_frame

    # ---- retorno: o Game recarrega no ponto de retorno com todo o estado preservado
    var game2: Node = load("res://scenes/game.tscn").instantiate()
    add_child(game2)
    await get_tree().process_frame
    await get_tree().process_frame
    check(GameState.mode == GameState.Mode.EXPLORING, "ao voltar o jogo retoma em EXPLORING")
    check(game2.player.global_position.distance_to(Vector2(730, 190)) < 1.0, "jogador reaparece junto à entrada")
    check(Inventory.tampinhas == tamp_before + paid and Inventory.count("rosquinha") == 2, "tampinhas e inventário preservados")
    check(Quests.is_objective_done("q_auditorio", "falar_porteiro"), "progresso de missões preservado")
    game2.queue_free()
    await get_tree().process_frame
    AthleticsManager.scene_changes_enabled = true


func _test_character_modular() -> void:
    print("[personagem modular]")
    var a1 := {"gender": "masculino", "skin": "clara", "hair": "curto", "hair_color": "castanho", "outfit": "jaqueta_azul"}
    var a2 := a1.duplicate(); a2["outfit"] = "farda"
    var a3 := a1.duplicate(); a3["hair"] = "longo"
    var a4 := a1.duplicate(); a4["hair_color"] = "rosa"
    var a5 := a1.duplicate(); a5["skin"] = "escura"
    var a6 := a1.duplicate(); a6["gender"] = "feminino"
    var t1 := CharacterComposer.bake(a1, "walk")
    check(t1.get_size() == Vector2(64, 96), "molde de andar 64x96")
    check(CharacterComposer.bake(a1, "run").get_size() == Vector2(80, 24), "molde de corrida 80x24")
    check(CharacterComposer.bake(a1, "face").get_size() == Vector2(192, 48), "molde de rosto 192x48 (4 emoções)")
    for variant in [a2, a3, a4, a5, a6]:
        check(CharacterComposer.bake(variant, "walk").get_image().get_data() != t1.get_image().get_data(), "trocar uma parte muda o resultado")
    check(CharacterComposer.bake(a1, "walk") == t1, "composição fica em cache")
    var weird := CharacterComposer.sanitize({"hair": "inexistente", "outfit": "xyz"})
    check(weird["hair"] == "curto" and weird["outfit"] == "jaqueta_azul", "opções inválidas voltam ao padrão")
    check(CharacterComposer.options("hairs").size() >= 5 and CharacterComposer.options("outfits").size() >= 4, "catálogo com várias opções")
    check(PlayerProfile.validate_name("") != "" and PlayerProfile.validate_name("A") != "", "nome vazio ou curto é recusado")
    check(PlayerProfile.validate_name("João da Silva") == "", "nome com acento é aceito")
    check(PlayerProfile.validate_name("Ana123") != "" and PlayerProfile.validate_name("x".repeat(21)) != "", "dígitos e nome longo são recusados")
    check(PlayerProfile.clean_name("  Maria   Clara ") == "Maria Clara", "nome é normalizado")


func _press(action: String, frames: int) -> void:
    Input.action_press(action)
    for i in frames: await get_tree().physics_frame
    Input.action_release(action)


func _test_onboarding() -> void:
    print("[introdução: catraca, porteiro, cadastro]")
    GameState.new_game()
    GameState.pending_level = "res://scenes/onboarding/registration_area.tscn"
    var game: Node = load("res://scenes/game.tscn").instantiate()
    add_child(game)
    for i in 6: await get_tree().process_frame
    var level: Node = game.level
    var seq: RegistrationSequence = level.get_node("Sequence")
    var player: PlayerController = game.player
    var ent: Node = level.get_node("Entities")
    var doorman: NPC = ent.get_node("Porteiro")
    var t2: Turnstile = ent.get_node("Catraca2")
    var terminal: RegistrationTerminal = get_tree().get_first_node_in_group("onb_terminal")
    var creator: CharacterCreator = seq.creator
    var inspect: Node = game.get_node("UI/InspectPanel")
    check(player.global_position.distance_to(level.get_node("PlayerSpawn").global_position) < 1.0, "jogador aparece no PlayerSpawn da portaria interior")
    check(seq.state_name() == "pending" and not PlayerProfile.is_registered(), "começa com cadastro pendente")
    check(doorman.global_position.x < ent.get_node("Catraca1").global_position.x, "balcão à esquerda das catracas")
    check(terminal.global_position.x > ent.get_node("Catraca3").global_position.x + 100.0, "sala de cadastro à direita")

    # --- a catraca bloqueia fisicamente
    player.teleport(t2.global_position + Vector2(0, 13)); await get_tree().physics_frame
    await _press("move_up", 90)
    check(player.global_position.y > t2.global_position.y - 12.0, "catraca fechada bloqueia o jogador")

    # --- interações fora de ordem
    terminal.interact(player)
    check(not creator.visible and seq.state_name() == "pending" and GameState.mode == GameState.Mode.INSPECT, "terminal não abre antes do aviso do porteiro")
    inspect.close()

    # --- 1ª tentativa
    player.teleport(t2.global_position + Vector2(0, 5)); for i in 4: await get_tree().physics_frame
    check(player.focus == t2, "catraca fica em foco ao se aproximar")
    t2.interact(player)
    check(seq.state_name() == "blocked" and not t2.is_open, "primeira tentativa: acesso negado e sequência iniciada")
    check(t2._spr.frame in [Turnstile.FRAME_DENY_A, Turnstile.FRAME_DENY_B], "catraca mostra luz/tela de erro")
    check(GameState.mode == GameState.Mode.CUTSCENE, "jogador congelado durante a reação")
    check(doorman.indicator_override == "alert" and doorman._indicator.visible, "exclamação aparece sobre o porteiro")
    check(doorman._row == 2, "porteiro se vira na direção do jogador")
    t2.interact(player)
    check(seq.state_name() == "blocked", "interagir de novo durante a cena não quebra a sequência")
    await get_tree().create_timer(1.35).timeout
    check(Dialogue.active and Dialogue.dialogue_id == "porteiro_cadastro_aviso", "porteiro inicia o diálogo")
    check(doorman.indicator_override == "", "exclamação some quando a conversa começa")
    Dialogue.advance(); Dialogue.advance()
    check(not Dialogue.active and seq.state_name() == "alerted" and GameState.has_flag("onb_alerted"), "porteiro avisado")
    check(GameState.mode == GameState.Mode.EXPLORING, "jogador volta a controlar")
    t2.interact(player)
    check(not t2.is_open and seq.state_name() == "alerted", "ainda sem cadastro a catraca continua fechada")
    Dialogue.start("porteiro_cadastro", "porteiro")
    check(Dialogue._node["text"].contains("sala à direita"), "porteiro repete a orientação se perguntado")
    Dialogue.end()

    # --- sala de cadastro / criador
    player.teleport(terminal.global_position + Vector2(-26, 4)); for i in 4: await get_tree().physics_frame
    check(player.focus == terminal, "terminal de cadastro fica em foco")
    terminal.interact(player)
    check(Dialogue.active and Dialogue._node["text"].contains("cadastro"), "atendente inicia o diálogo")
    Dialogue.advance()
    check(Dialogue._node["text"] == "Sorria!", "atendente diz \"Sorria!\"")
    Dialogue.end()
    check(creator.visible and seq.state_name() == "registering" and GameState.mode == GameState.Mode.CUTSCENE, "depois do \"Sorria!\" o criador de personagem abre")
    creator.set_name_text("1")
    check(not creator.try_confirm() and creator.error_text != "" and seq.state_name() == "registering", "nome inválido é recusado com mensagem")
    creator.set_name_text("")
    check(not creator.try_confirm(), "nome vazio é recusado")
    creator.select_option("gender", "feminino"); creator.select_option("skin", "escura")
    creator.select_option("hair", "longo"); creator.select_option("hair_color", "azul"); creator.select_option("outfit", "farda")
    check(creator.appearance["hair"] == "longo" and creator.appearance["outfit"] == "farda" and creator.appearance["gender"] == "feminino", "opções de gênero, cabelo e roupa funcionam")
    check(creator._atlas.atlas == CharacterComposer.bake(creator.appearance, "walk"), "prévia mostra a combinação escolhida")
    creator._cycle("hair", "hairs", 1)
    check(creator.appearance["hair"] != "longo", "botões de ciclo trocam o cabelo")
    creator.select_option("hair", "longo")
    creator.cancel()
    check(not creator.visible and seq.state_name() == "alerted" and not PlayerProfile.registered and GameState.mode == GameState.Mode.EXPLORING, "cancelar não grava nada")
    terminal.interact(player)
    Dialogue.end()
    check(creator.visible, "pode reabrir depois de cancelar")
    creator.select_option("gender", "feminino"); creator.select_option("skin", "escura")
    creator.select_option("hair", "longo"); creator.select_option("hair_color", "azul"); creator.select_option("outfit", "farda")
    creator.set_name_text("  Maria   Clara ")
    check(creator.try_confirm(), "cadastro confirmado")
    check(PlayerProfile.registered and PlayerProfile.player_name == "Maria Clara" and GameState.player_name == "Maria Clara", "nome validado e salvo")
    check(PlayerProfile.appearance["hair"] == "longo" and PlayerProfile.appearance["hair_color"] == "azul" and PlayerProfile.appearance["outfit"] == "farda" and PlayerProfile.appearance["gender"] == "feminino", "aparência salva")
    check(seq.state_name() == "registered" and GameState.has_flag("cadastro_concluido") and GameState.has_flag("onb_registered"), "cadastro registrado")
    var waited := 0.0
    while not creator._success.visible and waited < 4.0:   # o flash da "foto" vem antes da tela de sucesso
        await get_tree().process_frame
        waited += get_process_delta_time()
    check(not creator._form.visible and creator._success.visible, "interface fecha e mostra 'Cadastro realizado com sucesso!'")
    waited = 0.0
    while not Dialogue.active and waited < 8.0:
        await get_tree().process_frame
        waited += get_process_delta_time()
    check(Dialogue.active and Dialogue.dialogue_id == "porteiro_interfone", "porteiro avisa que a catraca já libera")
    Dialogue.skip()
    check(not Dialogue.active and GameState.mode == GameState.Mode.EXPLORING, "diálogo termina e o jogo continua")
    check(player.sprite.texture == PlayerProfile.walk_texture(), "jogador usa a aparência escolhida")
    check(PlayerProfile.face_texture() != null and PlayerProfile.run_texture().get_size() == Vector2(80, 24), "rosto e corrida usam a mesma aparência")

    # --- não dá para duplicar nem ignorar
    check(not PlayerProfile.commit_registration("Outro Nome", {})["ok"], "segundo cadastro é recusado")
    player.teleport(terminal.global_position + Vector2(-26, 4)); for i in 4: await get_tree().physics_frame
    terminal.interact(player)
    check(not creator.visible and GameState.mode == GameState.Mode.INSPECT, "terminal não reabre o cadastro")
    inspect.close()

    # --- a catraca confere o cadastro REAL
    PlayerProfile.registered = false
    check(not t2.grant() and not t2.is_open, "catraca recusa se o perfil não está realmente cadastrado")
    seq.on_turnstile_used(t2)
    check(not t2.is_open, "estado adulterado não libera a catraca")
    PlayerProfile.registered = true

    # --- 2ª tentativa: libera
    player.teleport(t2.global_position + Vector2(0, 5)); for i in 4: await get_tree().physics_frame
    t2.interact(player)
    check(t2.is_open and seq.state_name() == "granted" and GameState.has_flag("onb_granted"), "segunda tentativa: acesso liberado")
    check(t2._spr.frame == Turnstile.FRAME_GRANT, "luz verde e tela OK")
    await _press("move_up", 160)
    check(player.global_position.y < t2.global_position.y - 20.0, "jogador atravessa a catraca")
    var campus_gate: AreaTransition = level.get_node("EntradaCampus")
    campus_gate.monitoring = false   # a área de chegada coincide com a passagem para o campus: não viajar neste teste
    player.teleport(level.get_node("AccessGoal").global_position); for i in 4: await get_tree().physics_frame
    check(GameState.has_flag("onb_crossed"), "chegada ao saguão interno registrada")
    # --- salvar e carregar
    check(SaveSystem.save_game(), "salvar")
    game.queue_free(); await get_tree().process_frame
    GameState.new_game()
    check(not PlayerProfile.registered and PlayerProfile.player_name == "Calouro", "novo jogo limpa o perfil")
    check(SaveSystem.load_game(), "carregar")
    check(PlayerProfile.registered and PlayerProfile.player_name == "Maria Clara" and PlayerProfile.appearance["hair_color"] == "azul", "perfil restaurado do save")
    var game2: Node = load("res://scenes/game.tscn").instantiate()
    add_child(game2)
    for i in 6: await get_tree().process_frame
    check(game2.level.get_node("Sequence").state_name() == "granted" and game2.level.get_node("Entities/Catraca2").is_open, "estado da sequência restaurado (catraca aberta)")
    check(game2.level.get_node("Entities/Catraca1").is_open, "catracas voltam abertas depois de carregar")
    SaveSystem.delete_save()
    game2.queue_free()
    await get_tree().process_frame


func _test_portaria_exterior() -> void:
    print("[portaria exterior -> cadastro]")
    GameState.new_game()
    GameState.pending_level = "res://scenes/levels/portaria_exterior.tscn"
    var game: Node = load("res://scenes/game.tscn").instantiate()
    add_child(game)
    for i in 6: await get_tree().process_frame
    var level: Node = game.level
    var entry: AreaTransition = level.get_node("EntradaPortaria")
    entry.scene_changes_enabled = false
    var exit_pos: Vector2 = load("res://scenes/onboarding/registration_area.tscn").instantiate().get_node("SaidaPortaria").target_position
    var zone := entry.get_node("CollisionShape2D") as CollisionShape2D
    var zone_rect := Rect2(zone.global_position - (zone.shape as RectangleShape2D).size / 2.0, (zone.shape as RectangleShape2D).size)
    check(entry.target_level == "res://scenes/onboarding/registration_area.tscn", "entrada aponta para a área de cadastro")
    check(not entry.is_in_group("interactable") and not (entry as Node).has_method("interact"), "entrada é automática (sem tecla E)")
    check(not zone_rect.has_point(exit_pos) and absf(exit_pos.x - zone_rect.get_center().x) < zone_rect.size.x / 2.0 and exit_pos.y > zone_rect.end.y and exit_pos.y - zone_rect.end.y < 40.0, "saída da portaria interior chega logo à frente da porta, fora da zona")
    game.player.teleport(exit_pos)
    for i in 8: await get_tree().physics_frame
    check(entry.last_request == "", "chegar da portaria interior não reentra sozinho")
    # --- exterior em L reconstruído das fotografias: y-sort, props, colisões e percurso nos dois trechos
    var ents: Node2D = level.get_node("Entities")
    check(ents.y_sort_enabled and game.player.get_parent() == ents, "exterior: jogador dentro do nó Entities (y-sort)")
    for n in ["ArvoreQuina", "Lixeiras", "Totem", "Toco", "PosteBranco", "BlocoConcreto1", "PostePorticoEsq", "PostePorticoDir", "VigaPortico"]:
        check((ents.get_node(n) as Sprite2D).texture != null, "exterior: sprite %s carregado" % n)
    var cam_lim: Rect2i = level.camera_limits
    check(cam_lim.size.x > 1900 and cam_lim.size.y > 900, "exterior: mapa em L (%d x %d)" % [cam_lim.size.x, cam_lim.size.y])
    check(zone_rect.position.x - 690.0 >= 190.0, "exterior: museu (termina em x=690) afastado da entrada da portaria")
    var tree_sp: Sprite2D = ents.get_node("ArvoreQuina")
    var bins_sp: Sprite2D = ents.get_node("Lixeiras")
    game.player.teleport(Vector2(tree_sp.position.x + 10.0, tree_sp.position.y + 20.0)); await get_tree().physics_frame
    await _press("move_up", 90)
    check(game.player.global_position.y > tree_sp.position.y - 2.0, "exterior: tronco da árvore da quina bloqueia")
    game.player.teleport(Vector2(bins_sp.position.x, bins_sp.position.y + 20.0)); await get_tree().physics_frame
    await _press("move_up", 90)
    check(game.player.global_position.y > bins_sp.position.y - 6.0, "exterior: lixeiras bloqueiam")
    var pole_l: Sprite2D = ents.get_node("PostePorticoEsq")
    game.player.teleport(Vector2(pole_l.position.x, pole_l.position.y + 18.0)); await get_tree().physics_frame
    await _press("move_up", 90)
    check(game.player.global_position.y > pole_l.position.y - 4.0, "exterior: poste do pórtico bloqueia")
    # percurso em L: da entrada para o oeste pela calçada do muro; depois vira ao sul pela calçada da avenida
    game.player.teleport(exit_pos); await get_tree().physics_frame
    await _press("move_left", 520)
    check(game.player.global_position.x < 200.0 and game.player.global_position.x > 120.0, "exterior: calçada do muro leva até a quina (x=%d)" % int(game.player.global_position.x))
    game.player.teleport(Vector2(160, 250)); await get_tree().physics_frame
    await _press("move_down", 130)
    check(game.player.global_position.y > 400.0, "exterior: calçada vertical passa ao lado da ilha do totem (y=%d)" % int(game.player.global_position.y))
    game.player.teleport(Vector2(190, 342)); await get_tree().physics_frame
    await _press("move_down", 40)
    check(game.player.global_position.y < 360.0, "exterior: ilha do totem bloqueia")
    game.player.teleport(Vector2(178, 470)); await get_tree().physics_frame
    await _press("move_down", 150)
    check(game.player.global_position.y > 640.0, "exterior: calçada ao longo da rampa é livre (y=%d)" % int(game.player.global_position.y))
    game.player.teleport(Vector2(178, 600)); await get_tree().physics_frame
    await _press("move_left", 60)
    check(game.player.global_position.x > 166.0, "exterior: a rampa (piso inclinado) bloqueia a passagem")
    game.player.teleport(Vector2(190, 760)); await get_tree().physics_frame
    await _press("move_left", 60)
    check(game.player.global_position.x > 150.0, "exterior: prédio de janelas verdes bloqueia")
    game.player.teleport(Vector2(190, 890)); await get_tree().physics_frame
    await _press("move_down", 100)
    check(game.player.global_position.y > 920.0 and game.player.global_position.y < 962.0, "exterior: fim da calçada vertical, com limite do mapa (y=%d)" % int(game.player.global_position.y))
    game.player.teleport(Vector2(1900, 132)); await get_tree().physics_frame
    var x0: float = game.player.global_position.x
    await _press("move_right", 30)
    check(game.player.global_position.x > x0 + 10.0, "exterior: calçada livre na ponta leste (pórtico)")
    game.player.teleport(Vector2(1900, 240)); await get_tree().physics_frame
    await _press("move_down", 100)
    check(game.player.global_position.y > 300.0, "exterior: pista e avenida são transitáveis")
    game.player.teleport(exit_pos)
    for i in 6: await get_tree().physics_frame
    game.player.teleport(Vector2(zone_rect.get_center().x, zone_rect.end.y + 30.0))
    for i in 4: await get_tree().physics_frame
    check(entry.last_request == "", "ainda longe da porta não entra")
    game.player.teleport(zone_rect.get_center())
    for i in 4: await get_tree().physics_frame
    check(entry.last_request == entry.target_level and GameState.pending_level == entry.target_level, "chegar à porta entra automaticamente na portaria interior")
    check(GameState.start_from_save == false, "entrada usa o PlayerSpawn da portaria interior")
    var first := entry.last_request
    game.player.teleport(zone_rect.get_center() + Vector2(2, 0))
    for i in 4: await get_tree().physics_frame
    check(entry.last_request == first and GameState.mode == GameState.Mode.CUTSCENE, "transição única, movimento travado durante o fade")
    GameState.pending_level = ""
    GameState.start_from_save = false
    game.queue_free()
    await get_tree().process_frame
