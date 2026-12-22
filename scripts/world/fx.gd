class_name Fx
extends Sprite2D
## Efeito visual de uma única execução (poeira de passos, explosão de coleta...).
## Sheet horizontal em assets/fx/<nome>.png.

var _frames: int = 1
var _fps: float = 10.0
var _t: float = 0.0


static func spawn(sheet: String, frames: int, fps: float, pos: Vector2, parent: Node, z: int = 0) -> Fx:
    var tex := Assets.fx(sheet)
    if tex == null or parent == null:
        return null
    var f := Fx.new()
    f.texture = tex
    f.hframes = frames
    f._frames = frames
    f._fps = fps
    f.z_index = z
    parent.add_child(f)
    f.global_position = pos
    return f


func _process(delta: float) -> void:
    _t += delta
    var i := int(_t * _fps)
    if i >= _frames:
        queue_free()
    else:
        frame = i
