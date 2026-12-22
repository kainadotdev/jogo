class_name MinigameEntrance
extends Interactable
## Entrada de um minigame no mapa principal. Pergunta (via Dialogue) se o jogador quer participar;
## o diálogo aplica o efeito "start_minigame". Guarda o ponto de retorno ao lado da entrada.

@export var dialogue_id: String = "atletismo_entrada"
## Onde o jogador reaparece ao voltar (relativo ao nó; fica em frente à entrada).
@export var return_offset: Vector2 = Vector2(0, 6)


func _ready() -> void:
    display_name = "Atletismo"
    prompt = "Entrar"
    debug_visual = false
    super()


func _indicator_kind() -> String:
    return "alert"


func interact(_player: Node) -> void:
    AthleticsManager.set_return_point(global_position + return_offset)
    Dialogue.start(dialogue_id)
