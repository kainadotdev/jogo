class_name AmbientStudent
extends StaticBody2D
## Estudante de ambiente (não conversa): sprite montado pelo CharacterComposer com a aparência escolhida, respiração
## leve e colisão pequena nos pés (o jogador não atravessa). Origem = pés (y-sort).

@export_enum("masculino", "feminino", "neutro") var gender: String = "neutro"
@export var skin: String = "clara"
@export var hair: String = "curto"
@export var hair_color: String = "castanho"
@export var outfit: String = "farda"
## Linha do sprite sheet: 0 baixo, 1 esquerda, 2 direita, 3 cima.
@export_range(0, 3) var facing: int = 0

var _sprite: Sprite2D
var _t: float = 0.0


func _ready() -> void:
    collision_layer = 1
    collision_mask = 0
    var shape := CollisionShape2D.new()
    var rect := RectangleShape2D.new()
    rect.size = Vector2(10, 6)
    shape.shape = rect
    shape.position = Vector2(0, -3)
    add_child(shape)
    var shadow := Sprite2D.new()
    shadow.texture = Assets.shadow()
    shadow.position = Vector2(0, -2)
    add_child(shadow)
    var app := CharacterComposer.sanitize({"gender": gender, "skin": skin, "hair": hair, "hair_color": hair_color, "outfit": outfit})
    var tex := CharacterComposer.bake(app, "walk")
    if tex == null:
        tex = Assets.char_sheet("player")
    _sprite = Sprite2D.new()
    _sprite.texture = tex
    _sprite.hframes = 4
    _sprite.vframes = 4
    _sprite.position = Vector2(0, -12)
    _sprite.frame = facing * 4
    add_child(_sprite)
    _t = randf() * 10.0


func _process(delta: float) -> void:
    _t += delta
    _sprite.frame = facing * 4 + (3 if int(_t / 0.9) % 2 == 1 else 0)
