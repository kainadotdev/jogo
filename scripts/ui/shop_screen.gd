extends Control
## Lojinha (cantina). Compra com tampinhas. Itens de investigação nunca são vendidos.

var _shop_id: String = ""
var _title: Label
var _coins: Label
var _list: VBoxContainer
var _opened_frame: int = -1


func _ready() -> void:
    theme = UIKit.make_theme()
    UIKit.full_rect(self)
    visible = false
    add_child(UIKit.dim_background())
    var panel := UIKit.centered_panel(Vector2(400, 200))
    var v := VBoxContainer.new()
    var head := HBoxContainer.new()
    _title = UIKit.label("", false, Color("ffe27a"))
    _title.size_flags_horizontal = Control.SIZE_EXPAND_FILL
    _coins = UIKit.label("", false, Color("f2c94c"))
    _coins.size_flags_vertical = Control.SIZE_SHRINK_CENTER
    head.add_child(_title)
    head.add_child(_coins)
    v.add_child(head)
    _list = VBoxContainer.new()
    v.add_child(_list)
    v.add_child(UIKit.button("Sair da loja [Esc]", close))
    panel.add_child(v)
    add_child(panel)
    EventBus.request_shop.connect(open)
    EventBus.tampinhas_changed.connect(func(_t: int) -> void: if visible: _rebuild())
    EventBus.inventory_changed.connect(func() -> void: if visible: _rebuild())


func open(shop_id: String) -> void:
    var shop := Data.get_shop(shop_id)
    if shop.is_empty():
        return
    _shop_id = shop_id
    _title.text = str(shop["name"])
    _opened_frame = Engine.get_process_frames()
    GameState.set_mode(GameState.Mode.SHOP)
    visible = true
    _rebuild()


func _rebuild() -> void:
    _coins.text = "Tampinhas: %d" % Inventory.tampinhas
    UIKit.clear(_list)
    for s in Data.get_shop(_shop_id).get("stock", []):
        var item := Data.get_item(str(s["item_id"]))
        var price := int(s.get("price", item.get("price", 1)))
        var row := HBoxContainer.new()
        var icon := TextureRect.new()
        icon.texture = Assets.item_icon(str(s["item_id"]))
        icon.custom_minimum_size = Vector2(28, 28)
        icon.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
        icon.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
        row.add_child(icon)
        var info := VBoxContainer.new()
        info.size_flags_horizontal = Control.SIZE_EXPAND_FILL
        info.add_child(UIKit.label("%s (você tem %d)" % [item["name"], Inventory.count(str(s["item_id"]))]))
        info.add_child(UIKit.label(str(item.get("description", "")), true, UIKit.COLOR_MUTED))
        row.add_child(info)
        var buy := UIKit.button("Comprar %d" % price, func() -> void: _buy(str(s["item_id"]), price))
        buy.icon = Assets.item_icon("tampinha")
        buy.disabled = Inventory.tampinhas < price
        row.add_child(buy)
        _list.add_child(row)
    if _list.get_child_count() > 0:
        UIKit.focus_later((_list.get_child(0).get_child(2) as Control))


func _buy(item_id: String, price: int) -> void:
    if Inventory.spend_tampinhas(price):
        Inventory.add_item(item_id)


func close() -> void:
    if not visible:
        return
    visible = false
    GameState.set_mode(GameState.Mode.EXPLORING)


func _unhandled_input(event: InputEvent) -> void:
    if visible and Engine.get_process_frames() != _opened_frame and event.is_action_pressed("pause"):
        get_viewport().set_input_as_handled()
        close()
