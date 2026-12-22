class_name RegistrationRoom
extends Node2D
## Conteúdo da sala de cadastro (móveis, terminal, decoração). Ao entrar na cena, move seus filhos para o
## nó "Entities" da área (y-sort), para o jogador passar atrás/à frente dos móveis corretamente.

var terminal: RegistrationTerminal


func _ready() -> void:
    terminal = get_node_or_null("Terminal") as RegistrationTerminal
    _flatten.call_deferred()


func _flatten() -> void:
    var host := get_parent()
    if host == null or not host.y_sort_enabled:
        return
    for c in get_children():
        c.reparent(host, true)
