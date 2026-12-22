extends Node
## Teste headless: colisão das paredes, mesa/atendente virados para a esquerda e funcionários na sala da direita.
##   godot --headless --path . res://tests/walls_and_office_test.tscn
## Sai com 0 se tudo passou, 1 se algo falhou. Usa a área de cadastro real e o jogador real.

var _fails: int = 0


func check(cond: bool, msg: String) -> void:
	print("  ok   " if cond else "  FAIL ", msg)
	if not cond:
		_fails += 1


func _frames(n: int) -> void:
	for i in n:
		await get_tree().physics_frame


func _blocked(p: PlayerController, from: Vector2, motion: Vector2) -> bool:
	p.teleport(from)
	await _frames(3)
	return p.test_move(p.global_transform, motion)


func _ready() -> void:
	await get_tree().process_frame
	GameState.new_game()
	GameState.pending_level = "res://scenes/onboarding/registration_area.tscn"
	var game: Node = load("res://scenes/game.tscn").instantiate()
	add_child(game)
	for i in 6:
		await get_tree().process_frame
	var level: Node = game.level
	var ent: Node = level.get_node("Entities")
	var p: PlayerController = game.player

	print("[colisão das paredes]")
	var walls: StaticBody2D = level.get_node("Paredes")
	check(walls.get_child_count() > 50 and walls.position == Vector2.ZERO, "nó Paredes tem %d formas e está na origem" % walls.get_child_count())
	check(await _blocked(p, Vector2(150, 120), Vector2(0, -40)), "parede norte (face azulejada) bloqueia")
	check(await _blocked(p, Vector2(300, 120), Vector2(0, -40)), "parede norte, trecho direito, bloqueia")
	check(await _blocked(p, Vector2(40, 480), Vector2(-40, 0)), "parede oeste bloqueia")
	check(await _blocked(p, Vector2(355, 220), Vector2(40, 0)), "parede leste bloqueia")
	check(await _blocked(p, Vector2(330, 180), Vector2(20, 0)) == false, "espaço aberto continua livre")
	check(await _blocked(p, Vector2(300, 90 + 4), Vector2(0, -30)), "escritório: parede norte bloqueia")
	check(await _blocked(p, Vector2(222, 420), Vector2(40, 0)), "parede que separa o saguão da sala bloqueia")
	check(await _blocked(p, Vector2(300, 300), Vector2(0, -40)), "parede em degraus acima da sala bloqueia")

	print("[porta da sala da direita]")
	p.teleport(Vector2(215, 331))
	await _frames(4)
	Input.action_press("move_right")
	await _frames(110)
	Input.action_release("move_right")
	check(p.global_position.x > 290.0, "o jogador entra na sala pela porta (x = %.0f)" % p.global_position.x)

	print("[mesa de cadastro e atendente virados para a esquerda]")
	var mesa: StaticBody2D = ent.get_node("MesaCadastro")
	var clerk: RegistrationClerk = ent.get_node("Atendente")
	var cadeira: Sprite2D = ent.get_node("CadeiraAtendente")
	var mesa_tex: Texture2D = (mesa.get_node("Sprite") as Sprite2D).texture
	check(mesa_tex.resource_path.ends_with("mesa_cadastro_esq.png"), "mesa usa a arte virada para a esquerda")
	check(clerk.facing == 1, "atendente olha para a esquerda (linha 1 do sprite)")
	check(clerk.global_position.x > mesa.global_position.x + 14.0, "atendente está no lado leste da mesa (olhando para o oeste)")
	check(cadeira.global_position.x > mesa.global_position.x + 14.0 and cadeira.texture.resource_path.ends_with("cadeira_lateral_esq.png"), "cadeira de lado atrás da atendente")
	check(absf(clerk.global_position.y - mesa.global_position.y) < 30.0, "atendente alinhada ao comprimento da mesa")
	p.teleport(Vector2(mesa.global_position.x - 22.0, mesa.global_position.y - 28.0))
	await _frames(4)
	var detector := p.get_node("InteractionDetector") as Area2D
	check(detector.overlaps_area(clerk), "do lado oeste da mesa o detector do jogador alcança a atendente")
	check(await _blocked(p, Vector2(mesa.global_position.x - 22.0, mesa.global_position.y - 28.0), Vector2(30, 0)), "a mesa bloqueia o jogador")

	print("[funcionários trabalhando na sala]")
	var workers: Array[OfficeWorker] = []
	for n in ent.get_children():
		if n is OfficeWorker:
			workers.append(n)
	check(workers.size() >= 4, "%d funcionários na sala" % workers.size())
	var all_ok := true
	var in_room := true
	for w in workers:
		if w.facing != 1 and w.facing != 2:
			all_ok = false
		if w.global_position.x < 257.0 or w.global_position.x > 367.0 or w.global_position.y < 281.0:
			in_room = false
		if w.get_child(0) is not Sprite2D:
			all_ok = false
	check(all_ok, "todos olham para o lado da mesa e têm cadeira desenhada atrás")
	check(in_room, "todos dentro da sala")
	var w0: OfficeWorker = workers[0]
	var seen := {}
	for i in 400:   # a animação de digitar tem intervalo aleatório: janela larga evita falso negativo
		await get_tree().process_frame
		seen[w0._sprite.frame] = true
	check(seen.size() >= 2, "funcionário anima (digita): %d frames diferentes" % seen.size())
	var desks := 0
	for n in ent.get_children():
		if str(n.name).begins_with("MesaE") or str(n.name).begins_with("MesaW"):
			desks += 1
	check(desks == workers.size(), "uma mesa por funcionário (%d)" % desks)
	var aisle_blocked := await _blocked(p, Vector2(314, 430), Vector2(30, 0))
	check(aisle_blocked, "mesa do lado leste bloqueia quem vem do corredor")
	check(await _blocked(p, Vector2(314, 430), Vector2(0, 30)) == false, "o corredor entre as fileiras está livre")

	print("[ninguém preso dentro de parede]")
	var space := p.get_world_2d().direct_space_state
	var embedded: Array[String] = []
	for n in ent.get_children():
		if n is AmbientStudent or n is NPC or n is RegistrationClerk:
			var q := PhysicsShapeQueryParameters2D.new()
			var rs := RectangleShape2D.new()
			rs.size = Vector2(10, 6)
			q.shape = rs
			q.transform = Transform2D(0.0, (n as Node2D).global_position + Vector2(0, -3))
			q.collision_mask = 1
			for h in space.intersect_shape(q, 8):
				var c := h["collider"] as Node
				if c != null and (c.name == "Paredes" or c.name == "Bounds"):
					embedded.append(str(n.name))
	check(embedded.is_empty(), "nenhum NPC dentro de parede" + ("" if embedded.is_empty() else ": " + ", ".join(embedded)))

	print("\nRESULTADO: ", "TUDO OK" if _fails == 0 else "%d FALHA(S)" % _fails)
	get_tree().quit(0 if _fails == 0 else 1)
