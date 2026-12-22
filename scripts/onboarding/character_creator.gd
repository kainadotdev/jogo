class_name CharacterCreator
extends Control
## Interface de criação do personagem: nome, gênero, tom de pele, cabelo (+cor) e roupa, com prévia
## ao vivo (corpo + rosto) montada pelo CharacterComposer. As opções vêm de data/character_parts.json,
## então novas opções aparecem sozinhas. Não grava nada: emite `confirmed` e o RegistrationSequence
## salva via PlayerProfile.

signal confirmed(player_name: String, appearance: Dictionary)
signal cancelled
signal success_finished

const ROWS: Array[int] = [0, 1, 3, 2]   # frente, esquerda, costas, direita
const SINGLE_CHOICE := {"gender": "genders", "skin": "skins", "hair_color": "hair_colors"}
const CYCLE_CHOICE := {"hair": "hairs", "outfit": "outfits"}

var appearance: Dictionary = {}
var error_text: String = ""

var _form: PanelContainer
var _success: PanelContainer
var _name_edit: LineEdit
var _err: Label
var _preview: TextureRect
var _face: TextureRect
var _buttons: Dictionary = {}      # chave -> {id: Button}
var _value_labels: Dictionary = {}  # chave -> Label (cabelo/roupa)
var _row_index: int = 0
var _anim: float = 0.0
var _atlas := AtlasTexture.new()
var _face_atlas := AtlasTexture.new()


func _ready() -> void:
    theme = UIKit.make_theme()
    UIKit.full_rect(self)
    visible = false
    add_child(UIKit.dim_background())
    _build_form()
    _build_success()
    appearance = CharacterComposer.defaults()


func _label(text: String, color: Color = Color("ffe27a")) -> Label:
    return UIKit.label(text, false, color)


func _build_form() -> void:
    _form = UIKit.centered_panel(Vector2(560, 300))
    _form.theme_type_variation = "DialogPanel"
    var root := VBoxContainer.new()
    root.add_theme_constant_override("separation", 5)
    root.add_child(_label("Cadastro de Estudante"))
    root.add_child(UIKit.label("Preencha seus dados para acessar o campus.", false, UIKit.COLOR_MUTED))
    var body := HBoxContainer.new()
    body.add_theme_constant_override("separation", 12)
    root.add_child(body)

    # ---- prévia
    var left := VBoxContainer.new()
    left.add_theme_constant_override("separation", 4)
    var frame := PanelContainer.new()
    _preview = TextureRect.new()
    _preview.custom_minimum_size = Vector2(96, 144)
    _preview.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
    _preview.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
    _preview.texture = _atlas
    frame.add_child(_preview)
    left.add_child(frame)
    var rot := HBoxContainer.new()
    rot.alignment = BoxContainer.ALIGNMENT_CENTER
    rot.add_child(UIKit.button("<", func() -> void: _rotate(-1)))
    var girar := UIKit.label(" girar ", false, UIKit.COLOR_MUTED)
    rot.add_child(girar)
    rot.add_child(UIKit.button(">", func() -> void: _rotate(1)))
    left.add_child(rot)
    _face = TextureRect.new()
    _face.custom_minimum_size = Vector2(48, 48)
    _face.texture = _face_atlas
    _face.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
    _face.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
    left.add_child(_face)
    body.add_child(left)

    # ---- formulário
    var grid := GridContainer.new()
    grid.columns = 2
    grid.add_theme_constant_override("h_separation", 8)
    grid.add_theme_constant_override("v_separation", 6)
    grid.size_flags_horizontal = Control.SIZE_EXPAND_FILL
    grid.add_child(_label("Nome", Color.WHITE))
    _name_edit = LineEdit.new()
    _name_edit.placeholder_text = "Como você quer ser chamado(a)?"
    _name_edit.max_length = PlayerProfile.NAME_MAX
    _name_edit.custom_minimum_size.x = 250
    _name_edit.text_submitted.connect(func(_t: String) -> void: try_confirm())
    _name_edit.text_changed.connect(func(_t: String) -> void: _set_error(""))
    grid.add_child(_name_edit)
    grid.add_child(_label("Gênero", Color.WHITE))
    grid.add_child(_choice_row("gender", "genders", false))
    grid.add_child(_label("Tom de pele", Color.WHITE))
    grid.add_child(_choice_row("skin", "skins", true))
    grid.add_child(_label("Cabelo", Color.WHITE))
    grid.add_child(_cycle_row("hair", "hairs"))
    grid.add_child(_label("Cor do cabelo", Color.WHITE))
    grid.add_child(_choice_row("hair_color", "hair_colors", true))
    grid.add_child(_label("Roupa", Color.WHITE))
    grid.add_child(_cycle_row("outfit", "outfits"))
    body.add_child(grid)

    _err = UIKit.label("", true, Color("ff8a80"))
    _err.custom_minimum_size.y = 12
    root.add_child(_err)
    var foot := HBoxContainer.new()
    foot.alignment = BoxContainer.ALIGNMENT_END
    foot.add_theme_constant_override("separation", 6)
    foot.add_child(UIKit.button("Cancelar  [Esc]", cancel))
    foot.add_child(UIKit.button("Confirmar cadastro", try_confirm))
    root.add_child(foot)
    _form.add_child(root)
    add_child(_form)


func _choice_row(key: String, group: String, swatches: bool) -> Control:
    var row := HBoxContainer.new()
    row.add_theme_constant_override("separation", 3)
    var bg := ButtonGroup.new()
    _buttons[key] = {}
    for o in CharacterComposer.options(group):
        var b := Button.new()
        b.toggle_mode = true
        b.button_group = bg
        b.tooltip_text = str(o["name"])
        if swatches:
            b.icon = UIKit.swatch(Color(str(o["color"])), 12)
            b.custom_minimum_size = Vector2(22, 20)
        else:
            b.text = str(o["name"])
        var id := str(o["id"])
        b.pressed.connect(func() -> void: _select(key, id))
        row.add_child(b)
        _buttons[key][id] = b
    return row


func _cycle_row(key: String, group: String) -> Control:
    var row := HBoxContainer.new()
    row.add_theme_constant_override("separation", 6)
    row.add_child(UIKit.button("<", func() -> void: _cycle(key, group, -1)))
    var l := UIKit.label("", false, Color.WHITE)
    l.custom_minimum_size.x = 150
    l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
    _value_labels[key] = l
    row.add_child(l)
    row.add_child(UIKit.button(">", func() -> void: _cycle(key, group, 1)))
    return row


func _build_success() -> void:
    _success = UIKit.centered_panel(Vector2(300, 60))
    _success.theme_type_variation = "DialogPanel"
    _success.visible = false
    var v := VBoxContainer.new()
    v.alignment = BoxContainer.ALIGNMENT_CENTER
    var row := HBoxContainer.new()
    row.alignment = BoxContainer.ALIGNMENT_CENTER
    row.add_theme_constant_override("separation", 6)
    var tick := TextureRect.new()
    tick.texture = Assets.toast_icon("quest")
    tick.custom_minimum_size = Vector2(10, 10)
    row.add_child(tick)
    row.add_child(UIKit.label("Cadastro realizado com sucesso!", false, Color("9be59b")))
    v.add_child(row)
    var sub := UIKit.label("Bem-vindo(a), ...", false, Color.WHITE)
    sub.name = "Sub"
    sub.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
    v.add_child(sub)
    _success.add_child(v)
    add_child(_success)


# ---- API ------------------------------------------------------------------------------------
func open() -> void:
    appearance = PlayerProfile.appearance.duplicate()
    _name_edit.text = ""
    _set_error("")
    _form.visible = true
    _success.visible = false
    visible = true
    GameState.set_mode(GameState.Mode.CUTSCENE)
    _sync()
    UIKit.focus_later(_name_edit)


func set_name_text(text: String) -> void:
    _name_edit.text = text


func select_option(key: String, id: String) -> void:
    _select(key, id)


func try_confirm() -> bool:
    var err := PlayerProfile.validate_name(_name_edit.text)
    if err != "":
        show_error(err)
        return false
    confirmed.emit(_name_edit.text, appearance.duplicate())
    return true


func show_error(msg: String) -> void:
    _set_error(msg)
    UIKit.focus_later(_name_edit)


func close_form() -> void:
    _form.visible = false


func cancel() -> void:
    if not visible:
        return
    visible = false
    cancelled.emit()


func show_success() -> void:
    visible = true
    _form.visible = false
    (_success.find_child("Sub", true, false) as Label).text = "Bem-vindo(a), %s!" % PlayerProfile.player_name
    _success.visible = true
    var tw := create_tween()
    tw.tween_interval(1.9)
    tw.tween_callback(func() -> void:
        visible = false
        _success.visible = false
        success_finished.emit())


# ---- interno --------------------------------------------------------------------------------
func _set_error(msg: String) -> void:
    error_text = msg
    _err.text = msg


func _select(key: String, id: String) -> void:
    appearance[key] = id
    _sync()


func _cycle(key: String, group: String, dir: int) -> void:
    var list := CharacterComposer.options(group)
    var idx := 0
    for i in list.size():
        if list[i]["id"] == appearance.get(key, ""):
            idx = i
    appearance[key] = list[posmod(idx + dir, list.size())]["id"]
    _sync()


func _rotate(dir: int) -> void:
    _row_index = posmod(_row_index + dir, ROWS.size())
    _update_preview()


func _sync() -> void:
    appearance = CharacterComposer.sanitize(appearance)
    for key in _buttons:
        for id in _buttons[key]:
            (_buttons[key][id] as Button).set_pressed_no_signal(id == appearance[key])
    for key in _value_labels:
        var group: String = CYCLE_CHOICE[key]
        (_value_labels[key] as Label).text = str(CharacterComposer.find_option(group, appearance[key])["name"])
    _update_preview()


func _update_preview() -> void:
    var sheet := CharacterComposer.bake(appearance, "walk")
    if sheet != null:
        _atlas.atlas = sheet
        var col := 3 if int(_anim / 0.6) % 2 == 1 else 0
        _atlas.region = Rect2(col * 16, ROWS[_row_index] * 24, 16, 24)
    var face := CharacterComposer.bake(appearance, "face")
    if face != null:
        _face_atlas.atlas = face
        _face_atlas.region = Rect2(0, 0, 48, 48)


func _process(delta: float) -> void:
    if visible and _form.visible:
        _anim += delta
        _update_preview()


func _input(event: InputEvent) -> void:
    if visible and _form.visible and event.is_action_pressed("pause"):
        get_viewport().set_input_as_handled()
        cancel()
