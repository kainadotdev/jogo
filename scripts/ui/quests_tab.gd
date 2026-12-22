class_name QuestsTab
extends TabContainer
## Aba de missões: Principal, Secundárias e Histórico, com checklist de objetivos e recompensas.

const PAGES := [["Principal", "principal", "active"], ["Secundárias", "secundaria", "active"], ["Histórico", "", "completed"]]

var _lists: Array[ItemList] = []
var _details: Array[RichTextLabel] = []
var _track_buttons: Array[Button] = []
var _ids: Array = [[], [], []]


func _ready() -> void:
    name = "Missões"
    for i in PAGES.size():
        var page := HBoxContainer.new()
        page.name = PAGES[i][0]
        var list := ItemList.new()
        list.custom_minimum_size.x = 170
        list.item_selected.connect(_on_selected.bind(i))
        var right := VBoxContainer.new()
        right.size_flags_horizontal = Control.SIZE_EXPAND_FILL
        var detail := RichTextLabel.new()
        detail.bbcode_enabled = true
        detail.size_flags_vertical = Control.SIZE_EXPAND_FILL
        var track := UIKit.button("Rastrear missão", _track.bind(i))
        track.visible = PAGES[i][2] == "active"
        right.add_child(detail)
        right.add_child(track)
        page.add_child(list)
        page.add_child(right)
        add_child(page)
        _lists.append(list)
        _details.append(detail)
        _track_buttons.append(track)
    EventBus.quest_changed.connect(func(_q: String) -> void: if is_visible_in_tree(): refresh())


func refresh() -> void:
    for i in PAGES.size():
        _lists[i].clear()
        _ids[i] = Quests.list_ids(PAGES[i][1], PAGES[i][2])
        for id in _ids[i]:
            var star: Texture2D = Assets.ui_icon("star") if id == Quests.tracked else null
            _lists[i].add_item(str(Data.get_quest(id)["title"]), star)
        _details[i].text = "[color=#9aa3b5]Nenhuma missão aqui.[/color]" if _ids[i].is_empty() else "[color=#9aa3b5]Selecione uma missão.[/color]"
        _track_buttons[i].disabled = true
        if not _ids[i].is_empty():
            _lists[i].select(0)
            _on_selected(0, i)


func _on_selected(index: int, page: int) -> void:
    var id: String = _ids[page][index]
    var q := Data.get_quest(id)
    var t := "[color=#ffe27a]%s[/color]\n%s\n\n[color=#ffe27a]Objetivos[/color]\n" % [q["title"], q.get("description", "")]
    for o in q["objectives"]:
        var done := Quests.is_objective_done(id, o["id"])
        t += "[img]res://assets/ui/icons/%s.png[/img] %s%s\n" % ["check_on" if done else "check_off", o["text"], " (opcional)" if o.get("optional", false) else ""]
    var r: Dictionary = q.get("rewards", {})
    var parts: Array[String] = []
    if r.has("tampinhas"):
        parts.append("%d tampinhas" % int(r["tampinhas"]))
    for it in r.get("items", []):
        parts.append(str(Data.get_item(str(it["id"])).get("name", it["id"])))
    if not parts.is_empty():
        t += "\n[color=#ffe27a]Recompensas:[/color] " + ", ".join(parts)
    _details[page].text = t
    _track_buttons[page].disabled = Quests.state_of(id) != "active"


func _track(page: int) -> void:
    var sel := _lists[page].get_selected_items()
    if sel.is_empty():
        return
    Quests.track(_ids[page][sel[0]])
    refresh()
