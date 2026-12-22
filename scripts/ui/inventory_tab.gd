class_name InventoryTab
extends HBoxContainer
## Aba de inventário: categorias, busca por nome, grade de 5 slots por linha, usar/inspecionar/excluir.

const CATEGORIES := [["", "Todos"], ["consumivel", "Consumíveis"], ["missao", "Itens de missão"],
    ["colecionavel", "Colecionáveis"], ["investigacao", "Investigação"]]
const CATEGORY_NAMES := {"consumivel": "Consumível", "missao": "Missão",
    "colecionavel": "Colecionável", "investigacao": "Investigação"}

var _category: String = ""
var _search: LineEdit
var _filter: OptionButton
var _grid: GridContainer
var _coins: Label
var _selected: String = ""
var _d_icon: TextureRect
var _d_name: Label
var _d_cats: Label
var _d_desc: Label
var _b_use: Button
var _b_inspect: Button
var _b_drop: Button


func _ready() -> void:
    name = "Inventário"
    var left := VBoxContainer.new()
    left.size_flags_horizontal = Control.SIZE_EXPAND_FILL
    var top := HBoxContainer.new()
    _filter = OptionButton.new()
    for c in CATEGORIES:
        _filter.add_item(c[1])
    _filter.item_selected.connect(func(i: int) -> void:
        _category = CATEGORIES[i][0]
        refresh())
    _search = LineEdit.new()
    _search.placeholder_text = "Buscar por nome..."
    _search.size_flags_horizontal = Control.SIZE_EXPAND_FILL
    _search.text_changed.connect(func(_t: String) -> void: refresh())
    top.add_child(_filter)
    top.add_child(_search)
    left.add_child(top)
    _coins = UIKit.label("", false, Color("f2c94c"))
    left.add_child(_coins)
    var scroll := ScrollContainer.new()
    scroll.size_flags_vertical = Control.SIZE_EXPAND_FILL
    scroll.size_flags_horizontal = Control.SIZE_EXPAND_FILL
    _grid = GridContainer.new()
    _grid.columns = 5
    scroll.add_child(_grid)
    left.add_child(scroll)
    add_child(left)

    var right := VBoxContainer.new()
    right.custom_minimum_size.x = 180
    _d_icon = TextureRect.new()
    _d_icon.custom_minimum_size = Vector2(32, 32)
    _d_icon.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
    _d_icon.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
    _d_name = UIKit.label("Selecione um item", true, Color("ffe27a"))
    _d_cats = UIKit.label("", true, UIKit.COLOR_MUTED)
    _d_desc = UIKit.label("", true)
    _b_use = UIKit.button("Usar", _use)
    _b_inspect = UIKit.button("Inspecionar", _inspect)
    _b_drop = UIKit.button("Excluir", _drop)
    for n in [_d_icon, _d_name, _d_cats, _d_desc, _b_use, _b_inspect, _b_drop]:
        right.add_child(n)
    add_child(right)
    EventBus.inventory_changed.connect(func() -> void: if is_visible_in_tree(): refresh())
    EventBus.tampinhas_changed.connect(func(_t: int) -> void: if is_visible_in_tree(): refresh())


func refresh() -> void:
    _coins.text = "Tampinhas: %d" % Inventory.tampinhas
    UIKit.clear(_grid)
    var ids := Inventory.list(_category, _search.text)
    for id in ids:
        var qty := Inventory.count(id)
        var b := Button.new()
        b.text = str(Data.get_item(id)["name"]) + ("\nx%d" % qty if qty > 1 else "")
        b.theme_type_variation = "SlotButton"
        b.custom_minimum_size = Vector2(66, 66)
        b.icon = Assets.item_icon(id)
        b.icon_alignment = HORIZONTAL_ALIGNMENT_CENTER
        b.vertical_icon_alignment = VERTICAL_ALIGNMENT_TOP
        b.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
        b.clip_text = false
        b.pressed.connect(func() -> void: _select(id))
        _grid.add_child(b)
    if _selected != "" and Inventory.count(_selected) <= 0:
        _selected = ""
    _show_details()


func _select(id: String) -> void:
    _selected = id
    _show_details()


func _show_details() -> void:
    var has := _selected != ""
    _b_use.visible = has and Inventory.can_use(_selected)
    _b_inspect.visible = has and "investigacao" in Data.get_item(_selected).get("categories", [])
    _b_drop.visible = has
    if not has:
        _d_icon.texture = null
        _d_name.text = "Selecione um item"
        _d_cats.text = ""
        _d_desc.text = ""
        return
    var d := Data.get_item(_selected)
    _d_icon.texture = Assets.item_icon(_selected)
    _d_name.text = str(d["name"])
    var cats: Array[String] = []
    for c in d.get("categories", []):
        cats.append(CATEGORY_NAMES.get(c, c))
    _d_cats.text = ", ".join(cats)
    _d_desc.text = str(d.get("description", ""))


func _use() -> void:
    Inventory.use_item(_selected)


func _drop() -> void:
    Inventory.discard_item(_selected)


func _inspect() -> void:
    var d := Data.get_item(_selected)
    var text := str(d.get("description", ""))
    if d.has("clue_id"):
        text = str(Clues.get_info(str(d["clue_id"])).get("description", text))
    EventBus.request_inspect.emit({"title": d["name"], "text": text, "keep_mode": true})
