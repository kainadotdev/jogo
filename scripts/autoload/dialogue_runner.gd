extends Node
## Executa diálogos em JSON (nós, escolhas condicionais, ramificações, efeitos).
## Não conhece UI: emite sinais que o DialogueBox escuta.
##
## Formato de nó:
##   "id": { "speaker": "<character_id|player|narrador>", "text": "...",
##           "effects": [..], "branch": [{"if": {..}, "next": "id"}],
##           "next": "id", "choices": [{"text": "...", "if": {..}, "effects": [..], "next": "id"}] }
## Um nó sem "text" é um roteador (só avalia branch/next).

signal line_changed(line: Dictionary)
signal gift_result(result: Dictionary)
signal ended(dialogue_id: String)

var active: bool = false
var dialogue_id: String = ""
var npc_id: String = ""
var pending_shop: String = ""
var _nodes: Dictionary = {}
var _node: Dictionary = {}
var _visible_choices: Array[Dictionary] = []


func reset() -> void:
    active = false
    pending_shop = ""
    _nodes = {}
    _node = {}
    _visible_choices = []


func start(id: String, npc: String = "") -> bool:
    if active:
        return false
    var d := Data.get_dialogue(id)
    if d.is_empty():
        push_error("Diálogo inexistente: " + id)
        return false
    dialogue_id = id
    npc_id = npc
    _nodes = d["nodes"]
    pending_shop = ""
    active = true
    GameState.set_mode(GameState.Mode.DIALOGUE)
    if npc != "":
        Relations.meet(npc)
    _enter("start")
    return true


func _enter(node_id: String, depth: int = 0) -> void:
    if node_id == "" or not _nodes.has(node_id) or depth > 30:
        end()
        return
    var node: Dictionary = _nodes[node_id]
    Rules.apply_all(node.get("effects", []))
    if not node.has("text"):  # roteador
        _enter(_resolve_next(node), depth + 1)
        return
    _node = node
    _visible_choices = []
    for c in node.get("choices", []):
        if Rules.check(c.get("if", {})):
            _visible_choices.append(c)
    _emit_line()


func _resolve_next(node: Dictionary) -> String:
    for b in node.get("branch", []):
        if Rules.check(b.get("if", {})):
            return str(b["next"])
    return str(node.get("next", ""))


func _emit_line() -> void:
    var sp := str(_node.get("speaker", "narrador"))
    var sp_name := ""
    match sp:
        "player": sp_name = GameState.player_name
        "narrador": sp_name = ""
        _: sp_name = str(Data.get_character(sp).get("display_name", sp))
    var choices: Array[Dictionary] = []
    for i in _visible_choices.size():
        choices.append({"index": i, "text": _fmt(str(_visible_choices[i]["text"]))})
    line_changed.emit({
        "speaker_id": sp, "speaker_name": sp_name, "emotion": str(_node.get("emotion", "neutro")),
        "text": _fmt(str(_node["text"])), "choices": choices,
        "is_last": choices.is_empty() and _resolve_next(_node) == "",
        "npc_id": npc_id,
    })


func _fmt(t: String) -> String:
    return t.replace("{player}", GameState.player_name)


func advance() -> void:
    if not active or not _visible_choices.is_empty():
        return
    _enter(_resolve_next(_node))


func choose(index: int) -> void:
    if not active or index < 0 or index >= _visible_choices.size():
        return
    var c := _visible_choices[index]
    Rules.apply_all(c.get("effects", []))
    _enter(str(c.get("next", "")))


## "Pular diálogo": avança o texto mas ainda executa efeitos; para em escolhas.
func skip() -> void:
    var guard := 0
    while active and _visible_choices.is_empty() and guard < 100:
        advance()
        guard += 1


func gift_item(item_id: String) -> void:
    if active and npc_id != "":
        gift_result.emit(Relations.give_gift(npc_id, item_id))


func gift_bribe() -> void:
    if active and npc_id != "":
        gift_result.emit(Relations.give_bribe(npc_id))


func end() -> void:
    if not active:
        return
    active = false
    var id := dialogue_id
    GameState.set_flag("dialogue_read_" + id)
    GameState.set_mode(GameState.Mode.EXPLORING)
    ended.emit(id)
    if pending_shop != "":
        var shop := pending_shop
        pending_shop = ""
        EventBus.request_shop.emit.call_deferred(shop)
