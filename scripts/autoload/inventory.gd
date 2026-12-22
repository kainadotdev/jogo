extends Node
## Inventário de itens e tampinhas (moeda do jogo).

var items: Dictionary = {}   # id -> quantidade
var tampinhas: int = 0


func reset() -> void:
    items = {}
    tampinhas = 0
    EventBus.inventory_changed.emit()
    EventBus.tampinhas_changed.emit(tampinhas)


func count(id: String) -> int:
    return int(items.get(id, 0))


func add_item(id: String, qty: int = 1) -> bool:
    var data := Data.get_item(id)
    if data.is_empty():
        push_error("Item inexistente: " + id)
        return false
    items[id] = count(id) + qty
    EventBus.inventory_changed.emit()
    EventBus.toast.emit("Item obtido: %s" % data["name"], "item")
    if data.has("clue_id"):
        Clues.add_clue(str(data["clue_id"]))
    return true


func remove_item(id: String, qty: int = 1) -> bool:
    if count(id) < qty:
        return false
    items[id] = count(id) - qty
    if items[id] <= 0:
        items.erase(id)
    EventBus.inventory_changed.emit()
    return true


func add_tampinhas(amount: int) -> void:
    tampinhas = maxi(0, tampinhas + amount)
    EventBus.tampinhas_changed.emit(tampinhas)
    if amount > 0:
        EventBus.toast.emit("+%d tampinhas" % amount, "coin")
    elif amount < 0:
        EventBus.toast.emit("%d tampinhas" % amount, "coin")


func spend_tampinhas(amount: int) -> bool:
    if tampinhas < amount:
        return false
    tampinhas -= amount
    EventBus.tampinhas_changed.emit(tampinhas)
    return true


func can_use(id: String) -> bool:
    return not Data.get_item(id).get("use_effects", []).is_empty()


func use_item(id: String) -> bool:
    if count(id) <= 0 or not can_use(id):
        return false
    var data := Data.get_item(id)
    Rules.apply_all(data["use_effects"])
    if data.get("consumable", true):
        remove_item(id)
    return true


func discard_item(id: String) -> bool:
    if not Data.get_item(id).get("discardable", true):
        EventBus.toast.emit("Este item não pode ser descartado.", "warn")
        return false
    return remove_item(id)


## Lista ids de itens, filtrando por categoria ("" = todas) e por nome.
func list(category: String = "", search: String = "") -> Array[String]:
    var out: Array[String] = []
    for id in items:
        var data := Data.get_item(id)
        if category != "" and not (category in data.get("categories", [])):
            continue
        if search != "" and not str(data["name"]).to_lower().contains(search.to_lower()):
            continue
        out.append(id)
    out.sort()
    return out


func serialize() -> Dictionary:
    return {"items": items, "tampinhas": tampinhas}


func deserialize(d: Dictionary) -> void:
    items = {}
    for k in d.get("items", {}):
        items[k] = int(d["items"][k])
    tampinhas = int(d.get("tampinhas", 0))
    EventBus.inventory_changed.emit()
    EventBus.tampinhas_changed.emit(tampinhas)
