class_name ScreenFlash
extends CanvasLayer
## Flash branco de tela cheia (simula a foto do cadastro). Camada de interface: sobe rápido e some suavemente.

signal finished

var _rect: ColorRect
var _tween: Tween


func _ready() -> void:
    layer = 30
    _rect = ColorRect.new()
    _rect.color = Color.WHITE
    _rect.anchor_right = 1.0
    _rect.anchor_bottom = 1.0
    _rect.mouse_filter = Control.MOUSE_FILTER_IGNORE
    _rect.modulate.a = 0.0
    add_child(_rect)


func flash(rise: float = 0.06, fall: float = 0.8) -> void:
    if _tween != null:
        _tween.kill()
    _rect.modulate.a = 0.0
    _tween = create_tween()
    _tween.tween_property(_rect, "modulate:a", 1.0, rise)
    _tween.tween_property(_rect, "modulate:a", 0.0, fall).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
    _tween.tween_callback(func() -> void: finished.emit())
