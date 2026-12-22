class_name OfficeWorker
extends AmbientStudent
## Funcionário trabalhando sentado numa mesa (não conversa). Como o AmbientStudent (aparência montada pelo
## CharacterComposer, colisão pequena nos pés, origem = pés), mas: o corpo desce um pouco para parecer sentado, tem
## uma cadeira de lado atrás (encosto do lado oposto ao que ele olha) e "digita" (alterna os frames) com pausas.
## `facing`: 1 = olha para a esquerda (cadeira à direita), 2 = olha para a direita (cadeira espelhada).

## Quanto o corpo desce (px) para parecer sentado.
@export var seat_drop: float = 3.0
@export var with_chair: bool = true
## Segundos por "batida" de digitação.
@export_range(0.1, 1.0, 0.05) var typing_period: float = 0.3

var _chair: Sprite2D


func _ready() -> void:
	super()
	_sprite.position.y += seat_drop
	if with_chair:
		var tex := Assets.onboarding("cadeira_lateral_esq")
		if tex != null:
			_chair = Sprite2D.new()
			_chair.texture = tex
			_chair.centered = false
			_chair.offset = Vector2(-8, -24)
			_chair.position = Vector2(0, 1)
			_chair.flip_h = facing == 2           # arte original: encosto à direita (quem olha para a esquerda)
			add_child(_chair)
			move_child(_chair, 0)                 # desenhada antes da sombra e do corpo
	_t += float(get_instance_id() % 13) * 0.37     # desencontra os funcionários


func _process(delta: float) -> void:
	_t += delta
	# 6 s trabalhando (digita), 2 s parado/lendo (respira devagar), repetindo
	var working := fmod(_t, 8.0) < 6.0
	var period := typing_period if working else 0.9
	_sprite.frame = facing * 4 + (3 if int(_t / period) % 2 == 1 else 0)
