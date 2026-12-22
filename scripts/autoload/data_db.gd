extends Node
## Carrega todo o conteúdo orientado a dados (data/*.json) e valida referências cruzadas.

const DATA_DIR := "res://data/"

var items: Dictionary = {}
var clues: Dictionary = {}
var quests: Dictionary = {}
var characters: Dictionary = {}
var interactions: Dictionary = {}
var shops: Dictionary = {}
var dialogues: Dictionary = {}
var deductions: Array = []
var events: Array = []


func _ready() -> void:
    items = _index(_load_json("items.json"), "items")
    clues = _index(_load_json("clues.json"), "clues")
    quests = _index(_load_json("quests.json"), "quests")
    characters = _index(_load_json("characters.json"), "characters")
    interactions = _index(_load_json("interactions.json"), "interactions")
    shops = _index(_load_json("shops.json"), "shops")
    var ded: Variant = _load_json("clues.json")
    deductions = ded.get("deductions", []) if ded is Dictionary else []
    var ev: Variant = _load_json("events.json")
    events = ev.get("events", []) if ev is Dictionary else []
    _load_dialogues()


func get_item(id: String) -> Dictionary:
    return items.get(id, {})

func get_clue(id: String) -> Dictionary:
    return clues.get(id, {})

func get_quest(id: String) -> Dictionary:
    return quests.get(id, {})

func get_character(id: String) -> Dictionary:
    return characters.get(id, {})

func get_interaction(id: String) -> Dictionary:
    return interactions.get(id, {})

func get_shop(id: String) -> Dictionary:
    return shops.get(id, {})

func get_dialogue(id: String) -> Dictionary:
    return dialogues.get(id, {})


func _load_json(file_name: String) -> Variant:
    var path := DATA_DIR + file_name
    if not FileAccess.file_exists(path):
        push_error("Arquivo de dados ausente: " + path)
        return null
    var text := FileAccess.get_file_as_string(path)
    var parsed: Variant = JSON.parse_string(text)
    if parsed == null:
        push_error("JSON inválido: " + path)
    return parsed


func _index(raw: Variant, key: String) -> Dictionary:
    var out: Dictionary = {}
    if raw is Dictionary and raw.has(key):
        for entry in raw[key]:
            out[str(entry["id"])] = entry
    return out


func _load_dialogues() -> void:
    dialogues = {}
    var dir := DirAccess.open(DATA_DIR + "dialogues")
    if dir == null:
        push_error("Pasta de diálogos ausente")
        return
    for file_name in dir.get_files():
        if file_name.ends_with(".json"):
            var d: Variant = _load_json("dialogues/" + file_name)
            if d is Dictionary and d.has("id"):
                dialogues[str(d["id"])] = d


## Verifica referências cruzadas do conteúdo. Retorna lista de problemas (vazia = ok).
func validate() -> Array[String]:
    var errors: Array[String] = []
    for id in items:
        var it: Dictionary = items[id]
        if it.has("clue_id") and not clues.has(it["clue_id"]):
            errors.append("item %s: clue_id inexistente %s" % [id, it["clue_id"]])
        _check_effects(errors, it.get("use_effects", []), "item " + id)
    for id in clues:
        if clues[id].has("extra"):
            for x in clues[id]["extra"]:
                if not x.has("flag") or not x.has("text"):
                    errors.append("clue %s: extra inválido" % id)
    for d in deductions:
        for k in ["a", "b"]:
            if not clues.has(d[k]):
                errors.append("dedução %s: pista inexistente %s" % [d["id"], d[k]])
        _check_effects(errors, d.get("effects", []), "dedução " + str(d["id"]))
    for id in quests:
        var q: Dictionary = quests[id]
        if not q.has("objectives") or q["objectives"].is_empty():
            errors.append("quest %s sem objetivos" % id)
        _check_effects(errors, q.get("rewards", {}).get("effects", []), "quest " + id)
    for id in interactions:
        var i: Dictionary = interactions[id]
        _check_effects(errors, i.get("effects", []), "interação " + id)
        _check_cond(errors, i.get("if", {}), "interação " + id)
    for id in interactions:
        var sp := str(interactions[id].get("sprite", ""))
        if sp != "" and not ResourceLoader.exists("res://assets/props/%s.png" % sp):
            errors.append("interação %s: sprite inexistente %s" % [id, sp])
    for id in shops:
        for s in shops[id].get("stock", []):
            if not items.has(s["item_id"]):
                errors.append("loja %s: item inexistente %s" % [id, s["item_id"]])
            elif "investigacao" in items[s["item_id"]].get("categories", []):
                errors.append("loja %s vende item de investigação %s (proibido pelo GDD)" % [id, s["item_id"]])
    for id in characters:
        var c: Dictionary = characters[id]
        for k in ["loves", "likes", "dislikes"]:
            for item_id in c.get(k, []):
                if not items.has(item_id):
                    errors.append("personagem %s: item inexistente %s" % [id, item_id])
    for e in events:
        _check_effects(errors, e.get("effects", []), "evento " + str(e["id"]))
    for id in dialogues:
        _validate_dialogue(errors, dialogues[id])
    return errors


func _validate_dialogue(errors: Array[String], d: Dictionary) -> void:
    var nodes: Dictionary = d.get("nodes", {})
    var did := str(d["id"])
    if not nodes.has("start"):
        errors.append("diálogo %s sem nó 'start'" % did)
    for nid in nodes:
        var n: Dictionary = nodes[nid]
        var where := "diálogo %s/%s" % [did, nid]
        var targets: Array = []
        if n.has("next") and str(n["next"]) != "":
            targets.append(n["next"])
        for b in n.get("branch", []):
            targets.append(b["next"])
            _check_cond(errors, b.get("if", {}), where)
        for c in n.get("choices", []):
            if c.has("next") and str(c["next"]) != "":
                targets.append(c["next"])
            _check_effects(errors, c.get("effects", []), where)
            _check_cond(errors, c.get("if", {}), where)
        for t in targets:
            if not nodes.has(t):
                errors.append("%s: destino inexistente '%s'" % [where, t])
        _check_effects(errors, n.get("effects", []), where)
        var sp := str(n.get("speaker", ""))
        if sp != "" and sp != "player" and sp != "narrador" and not characters.has(sp):
            errors.append("%s: speaker desconhecido '%s'" % [where, sp])


func _check_effects(errors: Array[String], effects: Array, where: String) -> void:
    for e in effects:
        var t := str(e.get("type", ""))
        if not Rules.EFFECT_TYPES.has(t):
            errors.append("%s: efeito desconhecido '%s'" % [where, t])
            continue
        match t:
            "add_clue":
                if not clues.has(e.get("id", "")): errors.append("%s: pista inexistente %s" % [where, e.get("id")])
            "give_item", "remove_item":
                if not items.has(e.get("id", "")): errors.append("%s: item inexistente %s" % [where, e.get("id")])
            "start_quest", "complete_quest":
                if not quests.has(e.get("id", "")): errors.append("%s: quest inexistente %s" % [where, e.get("id")])
            "complete_objective":
                var q: Dictionary = quests.get(e.get("quest", ""), {})
                if q.is_empty():
                    errors.append("%s: quest inexistente %s" % [where, e.get("quest")])
                else:
                    var ok := false
                    for o in q["objectives"]:
                        if o["id"] == e.get("objective"): ok = true
                    if not ok: errors.append("%s: objetivo inexistente %s/%s" % [where, e.get("quest"), e.get("objective")])
            "affinity":
                if not characters.has(e.get("id", "")): errors.append("%s: personagem inexistente %s" % [where, e.get("id")])
            "start_minigame":
                if str(e.get("id", "")) != "athletics": errors.append("%s: minigame desconhecido %s" % [where, e.get("id")])
            "open_shop":
                if not shops.has(e.get("id", "")): errors.append("%s: loja inexistente %s" % [where, e.get("id")])


func _check_cond(errors: Array[String], cond: Variant, where: String) -> void:
    var list: Array = cond if cond is Array else [cond]
    for c in list:
        if not (c is Dictionary):
            continue
        for k in c:
            if not Rules.CONDITION_KEYS.has(k):
                errors.append("%s: condição desconhecida '%s'" % [where, k])
        if c.has("has_item") and not items.has(c["has_item"]):
            errors.append("%s: item inexistente %s" % [where, c["has_item"]])
        if c.has("has_clue") and not clues.has(c["has_clue"]):
            errors.append("%s: pista inexistente %s" % [where, c["has_clue"]])
