extends Node
## Motor de condições e efeitos. Todo conteúdo (diálogos, interações, missões...) usa
## o mesmo vocabulário em JSON, então um único lugar define o que é possível.

const CONDITION_KEYS: Array[String] = [
    "flag", "not_flag", "has_item", "not_has_item", "has_clue", "not_has_clue",
    "affinity_min", "affinity_max", "tampinhas_min", "quest_state", "objective_done",
    "period", "day_min", "suspicion_min", "suspicion_max", "reputation_min",
    "reputation_max", "deduction",
]

const EFFECT_TYPES: Array[String] = [
    "add_clue", "give_item", "remove_item", "tampinhas", "affinity", "reputation",
    "suspicion", "set_flag", "start_quest", "complete_objective", "complete_quest",
    "toast", "open_shop", "show_hint", "advance_time", "start_minigame",
]


## Aceita um Dictionary (todas as chaves precisam valer) ou Array de Dictionaries (E lógico).
func check(cond: Variant) -> bool:
    if cond == null:
        return true
    if cond is Array:
        for c in cond:
            if not check(c):
                return false
        return true
    if not (cond is Dictionary):
        return true
    for key in cond:
        if not _check_key(str(key), cond[key]):
            return false
    return true


func _check_key(key: String, v: Variant) -> bool:
    match key:
        "flag": return GameState.has_flag(str(v))
        "not_flag": return not GameState.has_flag(str(v))
        "has_item": return Inventory.count(str(v)) > 0
        "not_has_item": return Inventory.count(str(v)) == 0
        "has_clue": return Clues.has_clue(str(v))
        "not_has_clue": return not Clues.has_clue(str(v))
        "affinity_min": return Relations.get_affinity(str(v["id"])) >= int(v["value"])
        "affinity_max": return Relations.get_affinity(str(v["id"])) <= int(v["value"])
        "tampinhas_min": return Inventory.tampinhas >= int(v)
        "quest_state": return Quests.state_of(str(v["id"])) == str(v["state"])
        "objective_done": return Quests.is_objective_done(str(v["quest"]), str(v["objective"]))
        "period": return Clock.get_period() in v
        "day_min": return Clock.day >= int(v)
        "suspicion_min": return Relations.suspicion >= int(v)
        "suspicion_max": return Relations.suspicion <= int(v)
        "reputation_min": return Relations.get_reputation(str(v["group"])) >= int(v["value"])
        "reputation_max": return Relations.get_reputation(str(v["group"])) <= int(v["value"])
        "deduction": return Clues.deductions_made.has(str(v))
    push_warning("Condição desconhecida: " + key)
    return true


func apply_all(effects: Variant) -> void:
    if effects is Array:
        for e in effects:
            apply(e)


func apply(e: Dictionary) -> void:
    match str(e.get("type", "")):
        "add_clue": Clues.add_clue(str(e["id"]))
        "give_item": Inventory.add_item(str(e["id"]), int(e.get("qty", 1)))
        "remove_item": Inventory.remove_item(str(e["id"]), int(e.get("qty", 1)))
        "tampinhas": Inventory.add_tampinhas(int(e["amount"]))
        "affinity": Relations.change_affinity(str(e["id"]), int(e["amount"]))
        "reputation": Relations.change_reputation(str(e["group"]), int(e["amount"]))
        "suspicion": Relations.change_suspicion(int(e["amount"]))
        "set_flag": GameState.set_flag(str(e["flag"]), e.get("value", true))
        "start_quest": Quests.start(str(e["id"]))
        "complete_objective": Quests.complete_objective(str(e["quest"]), str(e["objective"]))
        "complete_quest": Quests.complete(str(e["id"]))
        "toast": EventBus.toast.emit(str(e["text"]), str(e.get("kind", "info")))
        "open_shop": Dialogue.pending_shop = str(e["id"])
        "show_hint": Quests.show_hint()
        "advance_time": Clock.advance(int(e["minutes"]))
        "start_minigame": AthleticsManager.queue_start()
        _: push_warning("Efeito desconhecido: " + str(e))


## Texto humano para "por que está bloqueado" (cadeado do GDD: informa o requisito).
func describe(cond: Variant) -> String:
    var parts: Array[String] = []
    var list: Array = cond if cond is Array else [cond]
    for c in list:
        if not (c is Dictionary):
            continue
        for key in c:
            var v: Variant = c[key]
            match key:
                "has_item": parts.append("item: " + str(Data.get_item(str(v)).get("name", v)))
                "has_clue": parts.append("pista: " + str(Data.get_clue(str(v)).get("name", v)))
                "affinity_min": parts.append("afinidade com %s ≥ %d" % [Data.get_character(str(v["id"])).get("display_name", v["id"]), int(v["value"])])
                "period": parts.append("horário: " + ", ".join(v))
                "tampinhas_min": parts.append("%d tampinhas" % int(v))
                "flag": parts.append("progresso na história")
                "day_min": parts.append("dia %d" % int(v))
                _: parts.append(key)
    return "Requer " + "; ".join(parts) + "." if not parts.is_empty() else "Bloqueado."
