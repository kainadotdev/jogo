class_name AreaEntrance
extends Interactable
## Porta interativa entre áreas: mostra o prompt "Entrar" e, ao interagir (E), leva ao destino.
## Usada na abertura esquerda da portaria (calçada -> saguão de cadastro).

@export_file("*.tscn") var target_level: String = ""
@export var target_position: Vector2 = Vector2.ZERO
@export var fade_seconds: float = 0.25
@export var scene_changes_enabled: bool = true

var last_request: String = ""


func _ready() -> void:
    if display_name == "Objeto":
        display_name = "Portaria"
    prompt = "Entrar"
    debug_visual = false
    super()


func _indicator_kind() -> String:
    return "alert"


func interact(_player: Node) -> void:
    if target_level == "":
        return
    last_request = target_level
    AreaTransition.travel(self, target_level, target_position, fade_seconds, scene_changes_enabled)
