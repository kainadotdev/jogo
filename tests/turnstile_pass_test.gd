extends Node
## Teste headless da animação de passagem da catraca. Rode:
##   godot --headless --path . res://tests/turnstile_pass_test.tscn
## Sai com código 0 se tudo passou, 1 se algo falhou. Usa a área de cadastro real e o jogador real.

var _fails: int = 0
var _passed_events: Array = []


func check(cond: bool, msg: String) -> void:
	if cond:
		print("  ok   ", msg)
	else:
		print("  FAIL ", msg)
		_fails += 1


func _hold(action: String, frames: int) -> void:
	Input.action_press(action)
	for i in frames:
		await get_tree().physics_frame
	Input.action_release(action)


## Frame do mecanismo no instante t (interpolação linear entre as amostras [tempo, frame]).
func _frame_at(samples: Array, t: float) -> float:
	if samples.is_empty():
		return 0.0
	if t <= samples[0][0]:
		return float(samples[0][1])
	for i in range(1, samples.size()):
		if samples[i][0] >= t:
			var a: Array = samples[i - 1]
			var b: Array = samples[i]
			var u := (t - float(a[0])) / maxf(float(b[0]) - float(a[0]), 0.0001)
			return lerpf(float(a[1]), float(b[1]), u)
	return float(samples.back()[1])


func _lane_start(t: Turnstile, dy: float) -> Vector2:
	return Vector2(t.global_position.x + 2.5, t.global_position.y + dy)


func _ready() -> void:
	await get_tree().process_frame
	GameState.new_game()
	GameState.pending_level = "res://scenes/onboarding/registration_area.tscn"
	var game: Node = load("res://scenes/game.tscn").instantiate()
	add_child(game)
	for i in 6:
		await get_tree().process_frame
	var ent: Node = game.level.get_node("Entities")
	var player: PlayerController = game.player
	var t2: Turnstile = ent.get_node("Catraca2")
	var t3: Turnstile = ent.get_node("Catraca3")
	var t4: Turnstile = ent.get_node("Catraca4")
	t2.passed.connect(func(t: Turnstile, d: int) -> void: _passed_events.append([t, d]))

	print("[catraca: arte na escala do jogo]")
	var body_tex := t2._spr.texture
	check(body_tex.get_width() == 32 * 4 and body_tex.get_height() == 40, "corpo: 4 frames de 32x40 (mesma escala da catraca original)")
	check(t2._arms_back != null and t2._arms_front != null, "mecanismo tem camada de trás e da frente")
	check(t2._arms_back.hframes == Turnstile.ARM_FRAMES and t2._arms_front.hframes == Turnstile.ARM_FRAMES, "as duas camadas têm os mesmos 24 frames")
	check(t2.get_child(0) == t2._arms_back and t2.get_child(1) == t2._spr and t2.get_child(2) == t2._arms_front, "ordem de desenho: braços atrás, corpo fixo, braços na frente")
	check(t2._arms_back.offset == t2._arms_front.offset, "as duas camadas giram em torno do mesmo eixo")
	var hub_in_body := t2._spr.offset + Turnstile.HUB_PIXEL
	var hub_in_arms := t2._arms_front.offset + Turnstile.ARM_CENTER
	check(hub_in_body == hub_in_arms, "o cubo do mecanismo cai exatamente no cubo do corpo")

	print("[catraca fechada não gira]")
	player.teleport(_lane_start(t3, 22)); for i in 4: await get_tree().physics_frame
	await _hold("move_up", 60)
	check(not t3.is_open and not t3.is_spinning and t3.pass_count == 0, "fechada: não gira")
	check(player.global_position.y > t3.global_position.y - 10.0, "fechada: o braço bloqueia o jogador")

	print("[liberada: o jogador empurra e os 3 braços giram juntos]")
	PlayerProfile.registered = true
	check(t2.grant() and t2.is_open, "catraca liberada pelo cadastro real")
	check(t2._arms_front.frame == 0 and t2._arms_back.frame == 0, "antes de passar: braços na posição de repouso")
	player.teleport(_lane_start(t2, 22)); for i in 4: await get_tree().physics_frame
	await get_tree().create_timer(0.3).timeout
	check(not t2.is_spinning, "parado dentro da faixa: não gira sozinho")

	var frames_seen: Array[int] = []
	var samples: Array = []                    # [segundos desde o início do giro, frame]
	var in_sync := true
	var t_start := Time.get_ticks_msec()
	Input.action_press("move_up")
	var guard := 0
	var seen_spin := false
	var t_spin_start := 0
	var t_spin_end := 0
	while guard < 400:
		await get_tree().physics_frame
		guard += 1
		if t2.is_spinning:
			if not seen_spin:
				seen_spin = true
				t_spin_start = Time.get_ticks_msec()
			frames_seen.append(t2._arms_front.frame)
			samples.append([(Time.get_ticks_msec() - t_spin_start) / 1000.0, t2._arms_front.frame])
			if t2._arms_front.frame != t2._arms_back.frame:
				in_sync = false
		elif seen_spin:
			t_spin_end = Time.get_ticks_msec()
			break
	Input.action_release("move_up")
	check(seen_spin, "ao empurrar a catraca liberada, a animação começa")
	check(in_sync, "as duas camadas sempre no mesmo frame (braços nunca se separam)")
	while frames_seen.size() > 1 and frames_seen.back() == 0:
		frames_seen.pop_back()                 # o último passo volta ao frame 0 = nova pose de repouso (120 graus)
	var mono := true
	for i in range(1, frames_seen.size()):
		if frames_seen[i] < frames_seen[i - 1]:
			mono = false
	check(mono and frames_seen.max() >= 20, "frames só avançam até quase 120 graus (máx. %d de %d)" % [frames_seen.max(), Turnstile.ARM_FRAMES - 1])
	var total := Turnstile.SPIN_SECONDS
	var early := _frame_at(samples, 0.2 * total) - _frame_at(samples, 0.0)
	var mid := _frame_at(samples, 0.6 * total) - _frame_at(samples, 0.4 * total)
	check(mid > early * 2.0, "aceleração e desaceleração: meio é mais rápido que o início (início +%.1f, meio +%.1f frames)" % [early, mid])
	var dur := (t_spin_end - t_spin_start) / 1000.0
	check(absf(dur - Turnstile.SPIN_SECONDS) < 0.25, "duração do giro ~%.2fs (medido %.2fs)" % [Turnstile.SPIN_SECONDS, dur])
	check(t2._arms_front.frame == 0 and t2._arms_back.frame == 0 and not t2.is_spinning, "depois do giro os braços ficam parados (pose final)")
	check(t2.pass_count == 1 and _passed_events.size() == 1 and _passed_events[0][1] == 1, "sinal `passed` emitido uma vez, sentido +1")
	await _hold("move_up", 40)
	check(player.global_position.y < t2.global_position.y - 25.0, "o jogador atravessa a catraca")
	check(t2.pass_count == 1, "uma única passagem (não reinicia sozinha)")

	print("[sentido contrário]")
	player.teleport(_lane_start(t2, -44)); for i in 4: await get_tree().physics_frame
	await get_tree().create_timer(0.2).timeout
	check(not t2.is_spinning, "do outro lado, parado: não gira")
	Input.action_press("move_down")
	var rev_frames: Array[int] = []
	guard = 0
	while guard < 400:
		await get_tree().physics_frame
		guard += 1
		if t2.is_spinning:
			rev_frames.append(t2._arms_front.frame)
		elif not rev_frames.is_empty():
			break
	Input.action_release("move_down")
	var dec := true
	for i in range(1, rev_frames.size()):
		if rev_frames[i] > rev_frames[i - 1] and not (rev_frames[i - 1] == 0):
			dec = false
	check(not rev_frames.is_empty() and dec and t2.pass_count == 2 and _passed_events.back()[1] == -1, "vindo do lado contrário gira no sentido oposto")

	print("[chamada direta e demais catracas]")
	check(not t3.spin(1), "spin() recusa se a catraca está fechada")
	t4.set_open(true)
	check(t4.spin(1) and t4.is_spinning and not t4.spin(1), "spin() direto funciona e não reinicia no meio do giro")
	await get_tree().create_timer(Turnstile.SPIN_SECONDS + 0.2).timeout
	check(not t4.is_spinning and t4.pass_count == 1 and t4._arms_front.frame == 0, "catraca 4 completou o giro e parou")

	print("\nRESULTADO: ", "TUDO OK" if _fails == 0 else "%d FALHA(S)" % _fails)
	get_tree().quit(0 if _fails == 0 else 1)
