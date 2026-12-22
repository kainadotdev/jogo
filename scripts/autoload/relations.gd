extends Node
## Afinidade individual com NPCs, reputação (geral e por grupo) e suspeita.
##
## Regras do GDD: reputação serve de afinidade inicial para novos NPCs; subir afinidade
## NÃO muda a reputação automaticamente (isso é feito por efeitos explícitos no conteúdo).

const GROUPS: Array[String] = ["geral", "alunos", "professores", "funcionarios", "diretorias"]
const GROUP_LABELS := {"geral": "Geral", "alunos": "Alunos", "professores": "Professores",
    "funcionarios": "Funcionários", "diretorias": "Diretorias"}
const GIFT_DELTAS := {"love": 8, "like": 4, "neutral": 1, "dislike": -5}
const DEFAULT_REACTIONS := {
    "love": "Adorou o presente!", "like": "Gostou do presente.",
    "neutral": "Agradeceu, meio sem jeito.", "dislike": "Fez uma cara estranha... não gostou."}
const BRIBE_AMOUNT := 5

var affinity: Dictionary = {}
var reputation: Dictionary = {}
var suspicion: int = 0
var known: Dictionary = {}


func _ready() -> void:
    EventBus.day_changed.connect(func(_d: int) -> void: change_suspicion(-5, true))
    reset()


func reset() -> void:
    affinity = {}
    known = {}
    suspicion = 0
    reputation = {}
    for g in GROUPS:
        reputation[g] = 0
    EventBus.reputation_changed.emit()
    EventBus.suspicion_changed.emit(suspicion)


func get_reputation(group: String) -> int:
    return int(reputation.get(group, 0))


func get_affinity(id: String) -> int:
    if affinity.has(id):
        return int(affinity[id])
    return _initial_affinity(id)


func _initial_affinity(id: String) -> int:
    var c := Data.get_character(id)
    var group := str(c.get("group", "alunos"))
    return int(c.get("base_affinity", 0)) + int((get_reputation("geral") + get_reputation(group)) / 10)


func is_known(id: String) -> bool:
    return known.has(id)


## Primeiro contato: fixa a afinidade inicial (derivada da reputação) e registra o personagem.
func meet(id: String) -> void:
    if known.has(id) or Data.get_character(id).is_empty():
        return
    known[id] = true
    affinity[id] = _initial_affinity(id)
    GameState.set_flag("met_" + id)
    EventBus.affinity_changed.emit(id, int(affinity[id]), 0)


func change_affinity(id: String, amount: int) -> void:
    var old := get_affinity(id)
    var value := clampi(old + amount, -100, 100)
    affinity[id] = value
    if amount != 0:
        var name := str(Data.get_character(id).get("display_name", id))
        EventBus.toast.emit("%s: afinidade %+d" % [name, value - old], "affinity")
    EventBus.affinity_changed.emit(id, value, value - old)


func change_reputation(group: String, amount: int) -> void:
    reputation[group] = clampi(get_reputation(group) + amount, -100, 100)
    if group != "geral":
        reputation["geral"] = clampi(get_reputation("geral") + int(signf(amount)) * maxi(1, abs(amount) / 2), -100, 100)
    EventBus.toast.emit("Reputação (%s): %+d" % [GROUP_LABELS.get(group, group), amount], "rep")
    EventBus.reputation_changed.emit()


func change_suspicion(amount: int, silent: bool = false) -> void:
    var old := suspicion
    suspicion = clampi(suspicion + amount, 0, 100)
    if suspicion == old:
        return
    if not silent and abs(amount) >= 3:
        EventBus.toast.emit("Suspeita %+d" % (suspicion - old), "warn")
    EventBus.suspicion_changed.emit(suspicion)


func get_tier(value: int) -> String:
    if value < -20: return "Desconfiado"
    if value < 10: return "Neutro"
    if value < 30: return "Conhecido"
    if value < 60: return "Amigo"
    return "Confidente"


func get_suspicion_label() -> String:
    if suspicion < 20: return "Tranquilo"
    if suspicion < 40: return "Notado"
    if suspicion < 60: return "Vigiado"
    if suspicion < 80: return "Muito suspeito"
    return "Procurado"


## Resultado: {ok, delta, text}. Itens ainda precisam existir no inventário.
func give_gift(npc_id: String, item_id: String) -> Dictionary:
    var c := Data.get_character(npc_id)
    if c.is_empty() or not Inventory.remove_item(item_id):
        return {"ok": false, "delta": 0, "text": "Não foi possível presentear."}
    var kind := "neutral"
    if item_id in c.get("loves", []): kind = "love"
    elif item_id in c.get("likes", []): kind = "like"
    elif item_id in c.get("dislikes", []): kind = "dislike"
    var delta: int = GIFT_DELTAS[kind]
    change_affinity(npc_id, delta)
    var reactions: Dictionary = c.get("gift_reactions", {})
    return {"ok": true, "delta": delta, "kind": kind,
        "text": str(reactions.get(kind, DEFAULT_REACTIONS[kind]))}


## Suborno com tampinhas. Cada NPC reage conforme "bribe": accepts | refuses.
func give_bribe(npc_id: String, amount: int = BRIBE_AMOUNT) -> Dictionary:
    var c := Data.get_character(npc_id)
    if c.is_empty() or not Inventory.spend_tampinhas(amount):
        return {"ok": false, "delta": 0, "text": "Tampinhas insuficientes."}
    if str(c.get("bribe", "refuses")) == "accepts":
        change_affinity(npc_id, 2)
        change_suspicion(5)
        return {"ok": true, "delta": 2, "text": "Pegou as tampinhas discretamente. \"Não vi nada.\""}
    change_affinity(npc_id, -8)
    change_suspicion(3)
    return {"ok": true, "delta": -8, "text": "Ficou ofendido(a)! \"Isso é suborno!\""}


func serialize() -> Dictionary:
    return {"affinity": affinity, "reputation": reputation, "suspicion": suspicion, "known": known}


func deserialize(d: Dictionary) -> void:
    affinity = {}
    for k in d.get("affinity", {}):
        affinity[k] = int(d["affinity"][k])
    reputation = {}
    for g in GROUPS:
        reputation[g] = int(d.get("reputation", {}).get(g, 0))
    suspicion = int(d.get("suspicion", 0))
    known = d.get("known", {})
    EventBus.reputation_changed.emit()
    EventBus.suspicion_changed.emit(suspicion)
