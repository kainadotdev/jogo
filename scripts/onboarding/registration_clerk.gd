class_name RegistrationClerk
extends RegistrationTerminal
## Atendente do cadastro, sentada atrás da mesa principal. É o próprio "terminal" da sequência de cadastro: ao
## interagir, emite `used` e o RegistrationSequence conduz o diálogo ("Sorria!"), o criador de personagem e o flash.

@export var character_id: String = "atendente"
## Linha do sprite sheet: 0 baixo, 1 esquerda, 2 direita, 3 cima.
@export_range(0, 3) var facing: int = 0
## Quanto o corpo desce (px) para parecer sentado na cadeira.
@export var seat_drop: float = 0.0

var _sprite: Sprite2D


func _ready() -> void:
    var c := Data.get_character(character_id)
    var sheet := Assets.char_sheet(character_id)
    if sheet != null:
        var shadow := Sprite2D.new()
        shadow.texture = Assets.shadow()
        shadow.position = Vector2(0, -2)
        add_child(shadow)
        _sprite = Sprite2D.new()
        _sprite.texture = sheet
        _sprite.hframes = 4
        _sprite.vframes = 4
        _sprite.frame = facing * 4   # sentada, olhando para `facing` (para quem chega à mesa)
        _sprite.position = Vector2(0, -12 + seat_drop)
        add_child(_sprite)
    super()
    display_name = str(c.get("display_name", "Atendente")) if not c.is_empty() else "Atendente"
    prompt = "Fazer cadastro"


func _indicator_kind() -> String:
    return "" if PlayerProfile.registered else "talk"


func _process(delta: float) -> void:
    super(delta)
    if _sprite != null:
        _sprite.frame = facing * 4 + (3 if int((_t + float(get_instance_id() % 7)) / 0.8) % 2 == 1 else 0)
