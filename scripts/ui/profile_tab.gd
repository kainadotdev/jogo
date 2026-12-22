class_name ProfileTab
extends HBoxContainer
## Perfil do jogador (reputação/suspeita) e registro de personagens conhecidos (afinidade).

var _list: ItemList
var _detail: RichTextLabel
var _portrait: TextureRect
var _ids: Array[String] = []


func _ready() -> void:
    name = "Perfil"
    _list = ItemList.new()
    _list.custom_minimum_size.x = 170
    _list.item_selected.connect(_on_selected)
    _detail = RichTextLabel.new()
    _detail.bbcode_enabled = true
    _detail.size_flags_horizontal = Control.SIZE_EXPAND_FILL
    _portrait = TextureRect.new()
    _portrait.custom_minimum_size = Vector2(48, 48)
    _portrait.size_flags_vertical = Control.SIZE_SHRINK_BEGIN
    add_child(_list)
    add_child(_detail)
    add_child(_portrait)
    EventBus.affinity_changed.connect(func(_i: String, _v: int, _d: int) -> void: if is_visible_in_tree(): refresh())


func refresh() -> void:
    _list.clear()
    _ids = [""]
    _list.add_item("Você")
    for id in Relations.known:
        _ids.append(str(id))
        _list.add_item(str(Data.get_character(str(id)).get("display_name", id)))
    _list.select(0)
    _on_selected(0)


func _bar(value: int) -> String:
    var full := clampi(value / 20, 0, 5)
    var out := ""
    for i in 5:
        var kind := "empty"
        if value < 0 and i == 0:
            kind = "broken"
        elif i < full:
            kind = "full"
        out += "[img]res://assets/ui/hearts/heart_%s.png[/img] " % kind
    return out


func _on_selected(index: int) -> void:
    _portrait.texture = PlayerProfile.face_texture() if index == 0 else Assets.face(_ids[index])
    if index == 0:
        var t := "[color=#ffe27a]%s[/color]\nDiretoria: %s (provisório)\n\n[color=#ffe27a]Reputação[/color]\n" % [GameState.player_name, GameState.PLAYER_DIRECTORATE]
        for g in Relations.GROUPS:
            t += "%s: %d\n" % [Relations.GROUP_LABELS[g], Relations.get_reputation(g)]
        t += "\n[color=#ffe27a]Suspeita[/color]: %d/100 (%s)" % [Relations.suspicion, Relations.get_suspicion_label()]
        _detail.text = t
        return
    var id := _ids[index]
    var c := Data.get_character(id)
    var v := Relations.get_affinity(id)
    var t := "[color=#ffe27a]%s[/color]%s\n%s · %s\n" % [c["display_name"],
        " (nome provisório)" if c.get("name_status", "") == "provisional" else "",
        c.get("directorate", "—"), c.get("course", "")]
    t += "Afinidade: %d  %s %s\n\n" % [v, _bar(v), Relations.get_tier(v)]
    for p in c.get("profile", []):
        if v >= int(p["min"]):
            t += "• %s\n" % p["text"]
        else:
            t += "• [color=#777777]??? (aumente a afinidade)[/color]\n"
    _detail.text = t
