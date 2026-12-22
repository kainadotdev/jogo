extends Node
## Missões principais e secundárias, objetivos, recompensas e dicas graduais.

var states: Dictionary = {}   # id -> {"state": "active"|"completed", "done": [objective ids]}
var tracked: String = ""
var _hint_level: Dictionary = {}


func reset() -> void:
    states = {}
    tracked = ""
    _hint_level = {}
    EventBus.tracked_quest_changed.emit()


func start_auto_quests() -> void:
    for id in Data.quests:
        if Data.quests[id].get("auto_start", false):
            start(id)


func state_of(id: String) -> String:
    return str(states.get(id, {}).get("state", "none"))


func is_objective_done(q: String, o: String) -> bool:
    return o in states.get(q, {}).get("done", [])


func start(id: String) -> bool:
    var data := Data.get_quest(id)
    if data.is_empty() or states.has(id):
        return false
    states[id] = {"state": "active", "done": []}
    EventBus.toast.emit("Nova missão: %s" % data["title"], "quest")
    if tracked == "" or data.get("type", "") == "principal":
        track(id)
    EventBus.quest_changed.emit(id)
    return true


func track(id: String) -> void:
    if state_of(id) != "active":
        return
    tracked = id
    EventBus.tracked_quest_changed.emit()


func complete_objective(q: String, o: String) -> void:
    if state_of(q) != "active" or is_objective_done(q, o):
        return
    var data := Data.get_quest(q)
    states[q]["done"].append(o)
    for obj in data["objectives"]:
        if obj["id"] == o:
            EventBus.toast.emit("Objetivo concluído: %s" % obj["text"], "quest")
    EventBus.quest_changed.emit(q)
    EventBus.tracked_quest_changed.emit()
    _check_completion(q)


func _check_completion(q: String) -> void:
    for obj in Data.get_quest(q)["objectives"]:
        if not obj.get("optional", false) and not is_objective_done(q, obj["id"]):
            return
    complete(q)


func complete(q: String) -> void:
    if state_of(q) != "active":
        return
    var data := Data.get_quest(q)
    states[q]["state"] = "completed"
    EventBus.toast.emit("Missão concluída: %s" % data["title"], "quest")
    var rewards: Dictionary = data.get("rewards", {})
    if rewards.has("tampinhas"):
        Inventory.add_tampinhas(int(rewards["tampinhas"]))
    for it in rewards.get("items", []):
        Inventory.add_item(str(it["id"]), int(it.get("qty", 1)))
    Rules.apply_all(rewards.get("effects", []))
    if tracked == q:
        tracked = ""
        for other in states:
            if state_of(other) == "active":
                tracked = other
                break
    EventBus.quest_changed.emit(q)
    EventBus.tracked_quest_changed.emit()


func list_ids(kind: String, state: String) -> Array[String]:
    var out: Array[String] = []
    for id in states:
        if state_of(id) == state and (kind == "" or Data.get_quest(id).get("type") == kind):
            out.append(id)
    return out


func current_objective(q: String) -> Dictionary:
    for obj in Data.get_quest(q).get("objectives", []):
        if not is_objective_done(q, obj["id"]) and not obj.get("optional", false):
            return obj
    return {}


## Dica gradual (item "Caderno de anotações"): dá dica do objetivo atual da missão rastreada.
func show_hint() -> void:
    if tracked == "":
        EventBus.toast.emit("Você não tem nenhuma missão rastreada.", "info")
        return
    var obj := current_objective(tracked)
    var hint := str(obj.get("hint", ""))
    if hint == "":
        EventBus.toast.emit("O caderno não tem dicas para isso.", "info")
    else:
        EventBus.toast.emit("Caderno: " + hint, "hint")


func serialize() -> Dictionary:
    return {"states": states, "tracked": tracked}


func deserialize(d: Dictionary) -> void:
    states = d.get("states", {})
    tracked = str(d.get("tracked", ""))
    EventBus.tracked_quest_changed.emit()
