extends Node
## Ciclo de tempo: dia da semana, hora e período (manhã/tarde/noite).
## O tempo só corre enquanto o jogador está explorando.

const WEEKDAYS: Array[String] = ["Segunda", "Terça", "Quarta", "Quinta", "Sexta", "Sábado", "Domingo"]
const PERIOD_LABELS := {"manha": "Manhã", "tarde": "Tarde", "noite": "Noite"}
const START_MINUTES := 8 * 60

## Minutos de jogo por segundo real (1.0 = um dia escolar de 6h dura ~6 min reais).
@export var minutes_per_second: float = 1.0

var day: int = 1
var minutes: int = START_MINUTES
var _acc: float = 0.0
var _last_period: String = ""


func _ready() -> void:
    reset()


func reset() -> void:
    day = 1
    minutes = START_MINUTES
    _acc = 0.0
    _last_period = get_period()
    EventBus.time_changed.emit()


func _process(delta: float) -> void:
    if not GameState.is_exploring():
        return
    _acc += delta * minutes_per_second
    if _acc >= 1.0:
        var whole := int(_acc)
        _acc -= whole
        advance(whole)


func advance(mins: int) -> void:
    for i in mins:
        minutes += 1
        if minutes >= 1440:
            minutes = 0
            day += 1
            EventBus.day_changed.emit(day)
        var p := get_period()
        if p != _last_period:
            _last_period = p
            EventBus.period_changed.emit(p)
        EventBus.time_changed.emit()


func set_time(new_day: int, hour: int, minute: int = 0) -> void:
    day = new_day
    minutes = hour * 60 + minute
    _last_period = get_period()
    EventBus.time_changed.emit()


func get_period() -> String:
    if minutes >= 360 and minutes < 720:
        return "manha"
    if minutes >= 720 and minutes < 1080:
        return "tarde"
    return "noite"


func period_label() -> String:
    return PERIOD_LABELS[get_period()]


func weekday_label() -> String:
    return WEEKDAYS[(day - 1) % 7]


func time_string() -> String:
    return "%02d:%02d" % [minutes / 60, minutes % 60]


func serialize() -> Dictionary:
    return {"day": day, "minutes": minutes}


func deserialize(d: Dictionary) -> void:
    day = int(d.get("day", 1))
    minutes = int(d.get("minutes", START_MINUTES))
    _acc = 0.0
    _last_period = get_period()
    EventBus.time_changed.emit()
