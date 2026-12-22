class_name RaceModel
extends RefCounted
## Modelo puro da corrida (sem nós, fácil de testar): cada toque dá um impulso que diminui perto da
## velocidade máxima; o atrito freia continuamente. Unidades: pixels e segundos.

var max_speed: float = 170.0
var tap_gain: float = 15.0
var drag_base: float = 5.0
var drag_lin: float = 0.30

var speed: float = 0.0
var distance: float = 0.0
var time: float = 0.0
var taps: int = 0


func configure(cfg: Dictionary) -> void:
    max_speed = float(cfg.get("max_speed", max_speed))
    tap_gain = float(cfg.get("tap_gain", tap_gain))
    drag_base = float(cfg.get("drag_base", drag_base))
    drag_lin = float(cfg.get("drag_lin", drag_lin))


func reset() -> void:
    speed = 0.0
    distance = 0.0
    time = 0.0
    taps = 0


func tap() -> void:
    taps += 1
    speed += tap_gain * (1.0 - speed / max_speed)


## Avança a simulação. Retorna o tempo exato de chegada quando cruza `length`, ou -1.0 se ainda corre.
func advance(delta: float, length: float) -> float:
    speed = maxf(0.0, speed - (drag_base + drag_lin * speed) * delta)
    var step := speed * delta
    if step > 0.0 and distance + step >= length:
        var t := time + delta * ((length - distance) / step)
        distance = length
        time = t
        return t
    distance += step
    time += delta
    return -1.0


## Simula um jogador que toca `taps_per_second` vezes por segundo (usado em testes e calibragem).
static func simulate(cfg: Dictionary, taps_per_second: float, length: float) -> float:
    var m := RaceModel.new()
    m.configure(cfg.get("model", {}))
    var dt := 1.0 / 120.0
    var next_tap := 0.0
    var t := 0.0
    while t < 120.0:
        while next_tap <= t:
            m.tap()
            next_tap += 1.0 / taps_per_second
        var done := m.advance(dt, length)
        if done >= 0.0:
            return done
        t += dt
    return -1.0
