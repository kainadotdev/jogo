class_name CloudDrift
extends Node2D
## Nuvens do céu: deslocam-se sozinhas e devagar (independem do jogador e da câmera).
## A faixa de nuvens é repetida duas vezes lado a lado para o laço ser contínuo. O nó fica ATRÁS do mapa
## (z_index menor) e o mapa tem o céu transparente: as nuvens só aparecem pelo céu, nunca sobre prédios.

@export var cloud_texture: Texture2D
@export var speed: float = 2.5          # pixels por segundo
@export var strip_width: float = 480.0

var _a: Sprite2D
var _b: Sprite2D
var _x: float = 0.0


func _ready() -> void:
	_a = _make_strip()
	_b = _make_strip()
	_apply()


func _make_strip() -> Sprite2D:
	var s := Sprite2D.new()
	s.texture = cloud_texture
	s.centered = false
	add_child(s)
	return s


func _process(delta: float) -> void:
	_x = fposmod(_x + speed * delta, strip_width)
	_apply()


func _apply() -> void:
	_a.position.x = _x - strip_width
	_b.position.x = _x
