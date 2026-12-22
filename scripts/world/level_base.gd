class_name LevelBase
extends Node2D
## Raiz de qualquer fase/mapa. Para plugar o seu mapa de treino:
##   1. Crie uma cena com raiz Node2D e anexe este script.
##   2. Adicione um Marker2D chamado "PlayerSpawn".
##   3. Coloque seus tiles/imagem, colisões (StaticBody2D) e os NPC/Examinable/Gate.
##   4. Aponte "level_path" no nó Game (scenes/game.tscn) para a sua cena.

@export var level_id: String = "level"
@export var use_camera_limits: bool = false
@export var camera_limits: Rect2i = Rect2i(0, 0, 640, 360)


func get_spawn_position() -> Vector2:
    var marker := get_node_or_null("PlayerSpawn") as Marker2D
    return marker.global_position if marker else Vector2.ZERO
