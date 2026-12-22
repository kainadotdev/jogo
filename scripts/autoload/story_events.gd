extends Node
## Eventos agendados por condição (data/events.json). Cada evento dispara uma única vez.


func _ready() -> void:
    EventBus.time_changed.connect(_check)


func reset() -> void:
    pass  # O estado fica em GameState.flags ("event_<id>").


func _check() -> void:
    if not GameState.is_exploring():
        return
    for e in Data.events:
        var flag := "event_" + str(e["id"])
        if GameState.has_flag(flag):
            continue
        if Rules.check(e.get("if", {})):
            GameState.set_flag(flag)
            if e.has("message"):
                EventBus.toast.emit(str(e["message"]), "event")
            Rules.apply_all(e.get("effects", []))
