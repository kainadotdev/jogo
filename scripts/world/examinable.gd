class_name Examinable
extends Interactable
## Objeto examinável: abre a tela de inspeção e aplica efeitos (pistas, itens, tampinhas...).
## Todo o comportamento vem de data/interactions.json (campo interaction_id).

@export var interaction_id: String = ""


func _ready() -> void:
    var d := Data.get_interaction(interaction_id)
    if d.is_empty():
        push_error("Examinable com interaction_id inválido: " + interaction_id)
    else:
        display_name = str(d.get("name", display_name))
        prompt = str(d.get("prompt", "Examinar"))
    debug_color = Color(0.9, 0.8, 0.3, 0.6)
    var tex := Assets.prop(str(d.get("sprite", "")))
    if tex != null:
        var spr := Sprite2D.new()
        spr.texture = tex
        spr.centered = false
        spr.offset = Vector2(-tex.get_width() / 2.0, -tex.get_height())  # origem = base do objeto
        add_child(spr)
        move_child(spr, 0)
        debug_visual = false
    super()


func _pending() -> bool:
    var d := Data.get_interaction(interaction_id)
    return not GameState.has_flag("done_" + interaction_id) or not d.get("once", true)


func _indicator_kind() -> String:
    return "look" if _pending() else ""


func _wants_sparkle() -> bool:
    return _pending()


func interact(_player: Node) -> void:
    var d := Data.get_interaction(interaction_id)
    if d.is_empty():
        return
    var cond: Variant = d.get("if", {})
    if not Rules.check(cond):
        EventBus.toast.emit(str(d.get("locked_text", Rules.describe(cond))), "warn")
        return
    var once: bool = d.get("once", true)
    var flag := "done_" + interaction_id
    var first := not GameState.has_flag(flag)
    var text := str(d.get("text", "..."))
    if not first and once:
        text = str(d.get("repeat_text", "Você já examinou isso."))
    EventBus.request_inspect.emit({"title": str(d.get("title", display_name)), "text": text})
    if first or not once:
        GameState.set_flag(flag)
        Rules.apply_all(d.get("effects", []))
