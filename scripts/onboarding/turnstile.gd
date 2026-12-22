class_name Turnstile
extends Interactable
## Catraca tripé da portaria (IFRN CNAT). Estados visuais do corpo: espera, negado (LED vermelho piscando +
## tela "X" + som) e liberado (LED verde + tela "OK" + passagem livre).
## Quando liberada, o jogador EMPURRA a catraca ao entrar na faixa: os três braços (um único eixo) giram juntos
## 120 graus, com aceleração e desaceleração, e param na nova posição (ver `spin()`).
## A catraca NÃO decide sozinha: avisa o RegistrationSequence (`used`), mas também confere o cadastro
## real (PlayerProfile.is_registered()) antes de liberar.
## Estrutura: Turnstile (Area2D, zona de uso) -> Frame (StaticBody2D: corpo e poste) e Blocker (StaticBody2D: braço).
## Visual (criado em código): braços atrás do corpo -> corpo fixo (`_spr`) -> braços na frente + cubo.
## Arte: tools/art/turnstile.py (assets/onboarding/catraca_estados, catraca_braco_tras, catraca_braco_frente).

signal used(turnstile: Turnstile)
## Alguém terminou de atravessar: os braços completaram os 120 graus. direction: 1 = sentido normal
## (de baixo para cima na tela), -1 = sentido contrário.
signal passed(turnstile: Turnstile, direction: int)

const FRAME_IDLE := 0
const FRAME_DENY_A := 1
const FRAME_DENY_B := 2
const FRAME_GRANT := 3

## Mecanismo giratório: cada spritesheet tem ARM_FRAMES frames de 41x41 cobrindo 120 graus.
const ARM_FRAMES := 24
const ARM_CENTER := Vector2(20, 20)          # pixel do cubo dentro de cada frame do mecanismo
const HUB_PIXEL := Vector2(9, 23)            # pixel do cubo dentro do frame do corpo (32x40)
const BODY_ORIGIN := Vector2(-16, -40)       # canto do frame do corpo em relação ao nó (pés)
const SPIN_SECONDS := 0.85
## Faixa de passagem (x -7..12, igual ao vão entre o corpo e o poste). Começa antes do braço, dos dois lados,
## para o braço já ter saído da frente quando o jogador chega nele.
const PASS_ZONE := Rect2(-7, -52, 19, 74)
const ARM_LINE_Y := -17.0                    # altura do braço no nó

var is_open: bool = false
var is_spinning: bool = false
var pass_count: int = 0
var _spr: Sprite2D
var _arms_back: Sprite2D
var _arms_front: Sprite2D
var _pass_zone: Area2D
var _audio: AudioStreamPlayer
var _audio_spin: AudioStreamPlayer
var _blink: Tween
var _spin: Tween


func _ready() -> void:
	display_name = "Catraca"
	prompt = "Passar"
	debug_visual = false
	add_to_group("onb_turnstile")
	var tex := Assets.onboarding("catraca_estados")
	if tex != null:
		_spr = Sprite2D.new()
		_spr.texture = tex
		_spr.hframes = 4
		_spr.centered = false
		_spr.offset = BODY_ORIGIN
		_arms_back = _make_arms("catraca_braco_tras")
		_arms_front = _make_arms("catraca_braco_frente")
		var order: Array[Sprite2D] = []
		if _arms_back != null:
			order.append(_arms_back)
		order.append(_spr)
		if _arms_front != null:
			order.append(_arms_front)
		for i in order.size():
			add_child(order[i])
			move_child(order[i], i)
	_audio = AudioStreamPlayer.new()
	add_child(_audio)
	_audio_spin = AudioStreamPlayer.new()
	_audio_spin.volume_db = -3.0
	add_child(_audio_spin)
	_build_pass_zone()
	set_physics_process(false)
	super()


## Camada do mecanismo: mesma spritesheet de 24 frames, alinhada para o cubo cair no cubo do corpo.
func _make_arms(sheet: String) -> Sprite2D:
	var tex := Assets.onboarding(sheet)
	if tex == null:
		return null
	var s := Sprite2D.new()
	s.texture = tex
	s.hframes = ARM_FRAMES
	s.centered = false
	s.offset = BODY_ORIGIN + HUB_PIXEL - ARM_CENTER
	return s


func _build_pass_zone() -> void:
	_pass_zone = Area2D.new()
	_pass_zone.name = "PassZone"
	_pass_zone.collision_layer = 0
	_pass_zone.collision_mask = 2            # camada "jogador"
	_pass_zone.monitorable = false
	var shape := RectangleShape2D.new()
	shape.size = PASS_ZONE.size
	var cs := CollisionShape2D.new()
	cs.shape = shape
	cs.position = PASS_ZONE.get_center()
	_pass_zone.add_child(cs)
	add_child(_pass_zone)


func interact(_player: Node) -> void:
	if not is_open:
		used.emit(self)


func _play(sfx: String) -> void:
	var s := Assets.sfx(sfx)
	if s != null and _audio != null:
		_audio.stream = s
		_audio.play()


## Acesso negado: luz vermelha piscando, "X" na tela, som de erro e mensagem.
func deny() -> void:
	if is_open:
		return
	_play("acesso_negado")
	EventBus.toast.emit("ACESSO NEGADO - cadastro não encontrado", "warn")
	if _spr == null:
		return
	if _blink != null:
		_blink.kill()
	_spr.frame = FRAME_DENY_A
	_blink = create_tween()
	for i in 3:
		_blink.tween_callback(func() -> void: _spr.frame = FRAME_DENY_A)
		_blink.tween_interval(0.22)
		_blink.tween_callback(func() -> void: _spr.frame = FRAME_DENY_B)
		_blink.tween_interval(0.22)
	_blink.tween_callback(func() -> void: _spr.frame = FRAME_IDLE)


## Acesso autorizado. Só abre se o cadastro existir de verdade.
func grant() -> bool:
	if not PlayerProfile.is_registered():
		deny()
		return false
	set_open(true)
	_play("acesso_liberado")
	EventBus.toast.emit("ACESSO AUTORIZADO - bem-vindo(a), %s!" % PlayerProfile.player_name, "quest")
	return true


func set_open(value: bool) -> void:
	is_open = value
	if _blink != null:
		_blink.kill()
	if _spr != null:
		_spr.frame = FRAME_GRANT if value else FRAME_IDLE
	var blocker := get_node_or_null("Blocker/CollisionShape2D") as CollisionShape2D
	if blocker != null:
		blocker.set_deferred("disabled", value)
	set_physics_process(value)             # só observa a faixa enquanto liberada
	if not value and not is_spinning:
		_set_arm_frame(0)
	set_focused(false)
	refresh_visuals()


func can_interact() -> bool:
	return not is_open and super()


# ---- passagem: os 3 braços giram juntos 120 graus -----------------------------------------------
func _physics_process(_delta: float) -> void:
	if not is_open or is_spinning or _pass_zone == null:
		return
	for body in _pass_zone.get_overlapping_bodies():
		var pc := body as PlayerController
		if pc == null:
			continue
		var dir := _push_direction(pc)
		if dir != 0:
			spin(dir)
			return


## 1 = vem de baixo e anda para cima (empurra o braço para a frente); -1 = o contrário; 0 = só está parado/ao lado.
func _push_direction(pc: PlayerController) -> int:
	var rel_y := pc.global_position.y - (global_position.y + ARM_LINE_Y)
	if rel_y > 0.0 and pc.velocity.y < -1.0:
		return 1
	if rel_y <= 0.0 and pc.velocity.y > 1.0:
		return -1
	return 0


## Gira o conjunto dos três braços 120 graus em torno do eixo único (sentido 1 ou -1), com aceleração e
## desaceleração, e os deixa parados na nova posição (3 braços idênticos: a pose final é igual à inicial).
## Só gira se a catraca estiver liberada e parada. Também pode ser chamado direto (ex.: NPC atravessando).
func spin(direction: int = 1) -> bool:
	if not is_open or is_spinning:
		return false
	direction = 1 if direction >= 0 else -1
	is_spinning = true
	if _audio_spin != null:
		var s := Assets.sfx("catraca_giro")
		if s != null:
			_audio_spin.stream = s
			_audio_spin.play()
	if _spin != null:
		_spin.kill()
	_spin = create_tween()
	_spin.tween_method(_set_arm_progress.bind(direction), 0.0, 1.0, SPIN_SECONDS) \
		.set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT)
	_spin.tween_callback(_finish_spin.bind(direction))
	return true


func _set_arm_progress(p: float, direction: int) -> void:
	var k := int(round(p * ARM_FRAMES)) % ARM_FRAMES
	if direction < 0:
		k = (ARM_FRAMES - k) % ARM_FRAMES
	_set_arm_frame(k)


## As duas camadas sempre usam o mesmo frame: os braços nunca se separam nem somem.
func _set_arm_frame(k: int) -> void:
	if _arms_back != null:
		_arms_back.frame = k
	if _arms_front != null:
		_arms_front.frame = k


func _finish_spin(direction: int) -> void:
	_set_arm_frame(0)
	is_spinning = false
	pass_count += 1
	passed.emit(self, direction)
