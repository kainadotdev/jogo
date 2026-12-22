class_name RaceController
extends Node2D
## Controla o teste de atletismo: introdução -> contagem -> corrida -> chegada -> resultado.
## O jogador aperta "race_tap" (ESPAÇO ou E) repetidamente; cada toque dá um impulso (RaceModel).

signal state_changed(state: int)
signal countdown_tick(value: int)   # 3, 2, 1 e 0 (= VAI!)
signal race_finished(result: Dictionary)

enum State { INTRO, COUNTDOWN, RUNNING, FINISHED, RESULT }

const COUNTDOWN_SECONDS := 3.0
const FINISH_HOLD_SECONDS := 2.0
const RUNOUT_DECEL := 160.0

var state: State = State.INTRO
var model := RaceModel.new()
var cfg: Dictionary = {}
var start_x: float = 100.0
var finish_x: float = 1380.0
var lane_y: float = 184.0
var px_per_m: float = 12.8
var result: Dictionary = {}

var _cd: float = 0.0
var _last_tick: int = -1
var _anim: float = 0.0
var _dust: float = 0.0
var _runout: float = 0.0
var _hold: float = 0.0
var _cheer: float = 0.0

@onready var runner: Node2D = $Props/Runner
@onready var sprite: Sprite2D = $Props/Runner/Sprite
@onready var shadow: Sprite2D = $Props/Runner/Shadow
@onready var camera: Camera2D = $Camera2D
@onready var ui: Control = $UI/RaceUI


func _ready() -> void:
    cfg = AthleticsManager.config
    start_x = float(cfg["start_x"])
    finish_x = float(cfg["finish_x"])
    lane_y = float(cfg["lane_y"])
    px_per_m = float(cfg["px_per_m"])
    model.configure(cfg["model"])
    GameState.set_mode(GameState.Mode.MINIGAME)
    runner.position = Vector2(start_x, lane_y)
    sprite.texture = PlayerProfile.run_texture()  # aparência escolhida no cadastro
    sprite.hframes = 5
    sprite.frame = 0  # agachado na largada
    shadow.texture = Assets.shadow()
    _update_camera()
    ui.setup(self)
    state_changed.emit(state)


func course_length() -> float:
    return finish_x - start_x


func progress() -> float:
    return clampf(model.distance / course_length(), 0.0, 1.0)


# ---- entrada do jogador ---------------------------------------------------------------------
func _unhandled_input(event: InputEvent) -> void:
    if event.is_action_pressed("race_tap") and not event.is_echo():
        match state:
            State.INTRO:
                begin_countdown()
            State.RUNNING:
                tap()
    elif event.is_action_pressed("pause") and state == State.INTRO:
        leave()


func tap() -> void:
    if state == State.RUNNING:
        model.tap()
        ui.on_tap()


func begin_countdown() -> void:
    if state != State.INTRO:
        return
    _cd = COUNTDOWN_SECONDS
    _last_tick = -1
    _set_state(State.COUNTDOWN)


func leave() -> void:
    AthleticsManager.return_to_map()


func _set_state(s: State) -> void:
    state = s
    state_changed.emit(int(s))


# ---- simulação ------------------------------------------------------------------------------
func _physics_process(delta: float) -> void:
    match state:
        State.COUNTDOWN:
            _cd -= delta
            var n := ceili(_cd)
            if n != _last_tick:
                _last_tick = n
                if n > 0:
                    countdown_tick.emit(n)
            if _cd <= 0.0:
                _start_running()
        State.RUNNING:
            var t := model.advance(delta, course_length())
            runner.position.x = start_x + model.distance
            _animate_run(delta)
            if t >= 0.0:
                _finish(t)
        State.FINISHED:
            _runout = maxf(0.0, _runout - RUNOUT_DECEL * delta)
            model.speed = _runout  # medidor de velocidade desacelera depois da chegada
            runner.position.x += _runout * delta
            _animate_cheer(delta)
            _hold -= delta
            if _hold <= 0.0:
                _set_state(State.RESULT)


func _process(_delta: float) -> void:
    _update_camera()


func _update_camera() -> void:
    camera.position = Vector2(runner.position.x + 80.0, lane_y)  # câmera com zoom 1,5: corredor no terço esquerdo


func _start_running() -> void:
    model.reset()
    AthleticsManager.begin_attempt()
    countdown_tick.emit(0)
    _set_state(State.RUNNING)


func _finish(t: float) -> void:
    _runout = maxf(model.speed, 70.0)
    _hold = FINISH_HOLD_SECONDS
    result = AthleticsManager.finish_race(t)  # recompensa paga uma única vez
    sprite.texture = PlayerProfile.walk_texture()  # comemoração: frames de frente do jogador
    sprite.hframes = 4
    sprite.vframes = 4
    race_finished.emit(result)
    _set_state(State.FINISHED)


func _animate_run(delta: float) -> void:
    var fraction := clampf(model.speed / model.max_speed, 0.0, 1.0)
    _anim += delta * lerpf(5.0, 16.0, fraction)
    sprite.frame = 1 + int(_anim) % 4 if model.speed > 4.0 else 2
    _dust -= delta
    if model.speed > 50.0 and _dust <= 0.0:
        _dust = lerpf(0.22, 0.09, fraction)
        Fx.spawn("fx_dust", 3, 10.0, runner.global_position + Vector2(-8, -2), $Props, -1)


func _animate_cheer(delta: float) -> void:
    _cheer += delta
    var up := int(_cheer * 4.0) % 2
    sprite.frame = 1 + up  # linha "baixo", frames de andar A/B
    sprite.position.y = -12.0 - (2.0 if up == 1 and _runout <= 0.0 else 0.0)
