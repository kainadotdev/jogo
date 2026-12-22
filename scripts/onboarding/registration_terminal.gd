class_name RegistrationTerminal
extends Interactable
## Computador de cadastro da sala. Só avisa o RegistrationSequence (`used`); quem decide o que
## acontece (abrir o criador, negar, informar que já está cadastrado) é a sequência.

signal used(terminal: RegistrationTerminal)


func _ready() -> void:
    display_name = "Terminal de cadastro"
    prompt = "Usar terminal"
    debug_visual = false
    add_to_group("onb_terminal")
    super()


func _indicator_kind() -> String:
    return "" if PlayerProfile.registered else "look"


func interact(_player: Node) -> void:
    used.emit(self)
