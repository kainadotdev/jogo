extends Node
## Pistas coletadas, anotações do jogador, conexões entre pistas e deduções.

const CONNECTION_COLORS := {
    "vermelho": Color("e0524d"), "azul": Color("4d8fe0"),
    "verde": Color("5cc26b"), "amarelo": Color("e6c84a"),
}
const TYPE_LABELS := {"objeto": "Objeto", "pessoa": "Pessoa", "local": "Local",
    "acontecimento": "Acontecimento", "anotacao": "Anotação"}

var collected: Array[String] = []
var notes: Dictionary = {}              # id -> texto
var connections: Array[Dictionary] = [] # {a, b, color}
var deductions_made: Array[String] = []
var _note_counter: int = 0


func reset() -> void:
    collected = []
    notes = {}
    connections = []
    deductions_made = []
    _note_counter = 0
    EventBus.clues_changed.emit()


func has_clue(id: String) -> bool:
    return collected.has(id) or notes.has(id)


func add_clue(id: String) -> bool:
    var data := Data.get_clue(id)
    if data.is_empty():
        push_error("Pista inexistente: " + id)
        return false
    if collected.has(id):
        return false
    collected.append(id)
    EventBus.toast.emit("Pista registrada: %s" % data["name"], "clue")
    EventBus.clue_added.emit(id)
    EventBus.clues_changed.emit()
    return true


## Retorna {id, name, type, description, source} para pistas e anotações.
func get_info(id: String) -> Dictionary:
    if notes.has(id):
        return {"id": id, "name": notes[id], "type": "anotacao",
            "description": notes[id], "source": "Anotação do jogador"}
    var c := Data.get_clue(id)
    if c.is_empty():
        return {}
    var desc := str(c.get("description", ""))
    for x in c.get("extra", []):
        if GameState.has_flag(str(x["flag"])):
            desc += "\n\n" + str(x["text"])
    return {"id": id, "name": c["name"], "type": c.get("type", "objeto"),
        "description": desc, "source": c.get("source", "")}


func list_ids(type_filter: String = "", search: String = "") -> Array[String]:
    var out: Array[String] = []
    var all: Array[String] = collected.duplicate()
    all.append_array(notes.keys())
    for id in all:
        var info := get_info(id)
        if type_filter != "" and info.get("type") != type_filter:
            continue
        if search != "" and not str(info["name"]).to_lower().contains(search.to_lower()):
            continue
        out.append(id)
    return out


func add_note(text: String) -> String:
    text = text.strip_edges()
    if text.is_empty():
        return ""
    _note_counter += 1
    var id := "nota_%d" % _note_counter
    notes[id] = text
    EventBus.clues_changed.emit()
    return id


func remove_note(id: String) -> void:
    if not notes.has(id):
        return
    notes.erase(id)
    connections = connections.filter(func(c: Dictionary) -> bool: return c["a"] != id and c["b"] != id)
    EventBus.clues_changed.emit()


func connection_exists(a: String, b: String) -> bool:
    for c in connections:
        if (c["a"] == a and c["b"] == b) or (c["a"] == b and c["b"] == a):
            return true
    return false


## Tenta ligar duas pistas. {ok, message, deduction}. Conexões erradas são permitidas
## (o jogador pode desfazê-las), mas não produzem consequências.
func connect_clues(a: String, b: String, color: String = "vermelho") -> Dictionary:
    if a == b or not has_clue(a) or not has_clue(b):
        return {"ok": false, "message": "Escolha duas pistas diferentes."}
    if connection_exists(a, b):
        return {"ok": false, "message": "Essas pistas já estão conectadas."}
    connections.append({"a": a, "b": b, "color": color})
    EventBus.clues_changed.emit()
    for d in Data.deductions:
        var match_pair: bool = (d["a"] == a and d["b"] == b) or (d["a"] == b and d["b"] == a)
        if match_pair and not deductions_made.has(d["id"]):
            deductions_made.append(d["id"])
            Rules.apply_all(d.get("effects", []))
            EventBus.toast.emit("Dedução: " + str(d["text"]), "deduction")
            EventBus.deduction_made.emit(d["id"])
            return {"ok": true, "message": str(d["text"]), "deduction": d["id"]}
    return {"ok": true, "message": "Conexão criada. Ainda não parece levar a lugar nenhum.", "deduction": ""}


func remove_connection(index: int) -> void:
    if index >= 0 and index < connections.size():
        connections.remove_at(index)
        EventBus.clues_changed.emit()


func serialize() -> Dictionary:
    return {"collected": collected, "notes": notes, "connections": connections,
        "deductions": deductions_made, "note_counter": _note_counter}


func deserialize(d: Dictionary) -> void:
    collected = []
    for id in d.get("collected", []):
        collected.append(str(id))
    notes = d.get("notes", {})
    connections = []
    for c in d.get("connections", []):
        connections.append(c)
    deductions_made = []
    for id in d.get("deductions", []):
        deductions_made.append(str(id))
    _note_counter = int(d.get("note_counter", 0))
    EventBus.clues_changed.emit()
