class_name CluesTab
extends HBoxContainer
## Quadro de pistas (versão em lista): filtrar, inspecionar, anotar e CONECTAR pistas.
## Conexões corretas disparam deduções (efeitos em data/clues.json). O quadro livre
## com pinos arrastáveis do GDD está pendente (depende de arte/UX).

const TYPE_FILTERS := [["", "Todas"], ["objeto", "Objetos"], ["pessoa", "Pessoas"],
    ["local", "Locais"], ["acontecimento", "Acontecimentos"], ["anotacao", "Anotações"]]

var _filter: String = ""
var _search: LineEdit
var _list: ItemList
var _ids: Array[String] = []
var _detail: RichTextLabel
var _a: String = ""
var _b: String = ""
var _ab_label: Label
var _color: OptionButton
var _message: Label
var _note_edit: LineEdit
var _btn_del_note: Button
var _conn_list: ItemList


func _ready() -> void:
    name = "Pistas"
    var left := VBoxContainer.new()
    left.custom_minimum_size.x = 200
    var opt := OptionButton.new()
    for f in TYPE_FILTERS:
        opt.add_item(f[1])
    opt.item_selected.connect(func(i: int) -> void:
        _filter = TYPE_FILTERS[i][0]
        refresh())
    _search = LineEdit.new()
    _search.placeholder_text = "Buscar..."
    _search.text_changed.connect(func(_t: String) -> void: refresh())
    _list = ItemList.new()
    _list.size_flags_vertical = Control.SIZE_EXPAND_FILL
    _list.item_selected.connect(_on_selected)
    left.add_child(opt)
    left.add_child(_search)
    left.add_child(_list)
    left.add_child(UIKit.label("Anotações", false, Color("ffe27a")))
    _note_edit = LineEdit.new()
    _note_edit.placeholder_text = "Nova anotação..."
    left.add_child(_note_edit)
    var nrow := HBoxContainer.new()
    nrow.add_child(UIKit.button("Anotar", _add_note))
    _btn_del_note = UIKit.button("Apagar", _del_note)
    nrow.add_child(_btn_del_note)
    left.add_child(nrow)
    add_child(left)

    var scroll := ScrollContainer.new()
    scroll.size_flags_horizontal = Control.SIZE_EXPAND_FILL
    var right := VBoxContainer.new()
    right.size_flags_horizontal = Control.SIZE_EXPAND_FILL
    _detail = RichTextLabel.new()
    _detail.bbcode_enabled = true
    _detail.fit_content = true
    _detail.custom_minimum_size.y = 60
    right.add_child(_detail)

    var mark := HBoxContainer.new()
    mark.add_child(UIKit.button("Marcar como A", func() -> void: _mark(true)))
    mark.add_child(UIKit.button("Marcar como B", func() -> void: _mark(false)))
    right.add_child(mark)
    _ab_label = UIKit.label("A: —   B: —", true, UIKit.COLOR_MUTED)
    right.add_child(_ab_label)
    var conn := HBoxContainer.new()
    _color = OptionButton.new()
    for c in Clues.CONNECTION_COLORS:
        _color.add_item(str(c).capitalize())
    conn.add_child(_color)
    conn.add_child(UIKit.button("Conectar A <-> B", _connect))
    right.add_child(conn)
    _message = UIKit.label("", true, Color("c9a7ff"))
    right.add_child(_message)

    right.add_child(UIKit.label("Conexões", false, Color("ffe27a")))
    _conn_list = ItemList.new()
    _conn_list.custom_minimum_size.y = 56
    right.add_child(_conn_list)
    right.add_child(UIKit.button("Desfazer conexão selecionada", _undo))

    scroll.add_child(right)
    add_child(scroll)
    EventBus.clues_changed.connect(func() -> void: if is_visible_in_tree(): refresh())


func refresh() -> void:
    _list.clear()
    _ids = Clues.list_ids(_filter, _search.text)
    for id in _ids:
        var info := Clues.get_info(id)
        _list.add_item(str(info["name"]), Assets.clue_icon(str(info["type"])))
    _conn_list.clear()
    for c in Clues.connections:
        _conn_list.add_item("%s <-> %s" % [Clues.get_info(c["a"]).get("name", "?"), Clues.get_info(c["b"]).get("name", "?")],
            UIKit.swatch(Clues.CONNECTION_COLORS.get(c["color"], Color.WHITE)))
    if not Clues.has_clue(_a): _a = ""
    if not Clues.has_clue(_b): _b = ""
    _update_ab()
    _btn_del_note.disabled = true
    _detail.text = "[color=#9aa3b5]Nenhuma pista encontrada ainda.[/color]" if _ids.is_empty() else "[color=#9aa3b5]Selecione uma pista.[/color]"


func _selected_id() -> String:
    var sel := _list.get_selected_items()
    return _ids[sel[0]] if not sel.is_empty() else ""


func _on_selected(index: int) -> void:
    var id := _ids[index]
    var info := Clues.get_info(id)
    _detail.text = "[color=#ffe27a]%s[/color] - %s\n[color=#9aa3b5]%s[/color]\n%s" % [info["name"],
        Clues.TYPE_LABELS.get(info["type"], ""), info.get("source", ""), info["description"]]
    _btn_del_note.disabled = not Clues.notes.has(id)


func _mark(is_a: bool) -> void:
    var id := _selected_id()
    if id == "":
        return
    if is_a: _a = id
    else: _b = id
    _update_ab()


func _update_ab() -> void:
    _ab_label.text = "A: %s   B: %s" % [Clues.get_info(_a).get("name", "—") if _a != "" else "—",
        Clues.get_info(_b).get("name", "—") if _b != "" else "—"]


func _connect() -> void:
    var color_name: String = Clues.CONNECTION_COLORS.keys()[_color.selected]
    var r := Clues.connect_clues(_a, _b, color_name)
    _message.text = str(r["message"])


func _undo() -> void:
    var sel := _conn_list.get_selected_items()
    if not sel.is_empty():
        Clues.remove_connection(sel[0])
        _message.text = "Conexão desfeita."


func _add_note() -> void:
    if Clues.add_note(_note_edit.text) != "":
        _note_edit.text = ""


func _del_note() -> void:
    var id := _selected_id()
    if Clues.notes.has(id):
        Clues.remove_note(id)
