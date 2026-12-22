class_name NPC
extends Interactable
## Personagem com quem o jogador conversa. Dados vêm de data/characters.json.

@export var character_id: String = ""
## Se vazio, usa "<character_id>_main".
@export var dialogue_id: String = ""

var _sprite: Sprite2D = null
var _row: int = 0   # 0 baixo, 1 esquerda, 2 direita, 3 cima (linhas do sprite sheet)


func _ready() -> void:
    var c := Data.get_character(character_id)
    if c.is_empty():
        push_error("NPC com character_id inválido: " + character_id)
    else:
        display_name = str(c["display_name"])
        debug_color = Color(str(c.get("color", "#888888")), 0.8)
    prompt = "Conversar"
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
        _sprite.frame = 0  # olhando para baixo, parado
        _sprite.position = Vector2(0, -12)  # origem do NPC = pés
        add_child(_sprite)
        debug_visual = false  # com sprite real, some o retângulo de debug (o contorno de foco continua)
    super()


func _indicator_kind() -> String:
    return "talk"


func _process(delta: float) -> void:
    super(delta)
    if _sprite != null:  # respiração: alterna frame 0 / 3
        _sprite.frame = _row * 4 + (3 if int((_t + float(get_instance_id() % 7)) / 0.7) % 2 == 1 else 0)


func interact(_player: Node) -> void:
    var id := dialogue_id if dialogue_id != "" else character_id + "_main"
    Dialogue.start(id, character_id)


## Vira o NPC na direção de um ponto do mundo (usa a linha correspondente do sprite sheet).
func face_towards(world_pos: Vector2) -> void:
    var d := world_pos - global_position
    if absf(d.x) > absf(d.y):
        _row = 2 if d.x > 0.0 else 1
    else:
        _row = 0 if d.y >= 0.0 else 3
    if _sprite != null:
        _sprite.frame = _row * 4


func face_down() -> void:
    _row = 0
    if _sprite != null:
        _sprite.frame = 0
