extends Node
## Estado global: modo de jogo, flags de história e reinício de partida.

enum Mode { MENU, EXPLORING, DIALOGUE, PAUSED, INSPECT, SHOP, MINIGAME, CUTSCENE }

const PLAYER_DIRECTORATE := "DIATINF"  # PROVISÓRIO: inferido do título "Diatinf vs Diaren" e do GDD.

var mode: Mode = Mode.MENU
var flags: Dictionary = {}
var player_name: String = "Calouro"
var current_level: String = ""
var player_position: Vector2 = Vector2.ZERO
var start_from_save: bool = false
var session_started: bool = false
## Se definido, o Game carrega esta fase em vez da padrão (uma única vez). Usado para testar áreas isoladas.
var pending_level: String = ""


func set_mode(new_mode: Mode) -> void:
    if mode == new_mode:
        return
    mode = new_mode
    get_tree().paused = (new_mode == Mode.PAUSED)
    EventBus.mode_changed.emit(int(new_mode))


func is_exploring() -> bool:
    return mode == Mode.EXPLORING


func set_flag(flag: String, value: Variant = true) -> void:
    if flags.get(flag) == value:
        return
    flags[flag] = value
    EventBus.flag_changed.emit(flag, value)


func has_flag(flag: String) -> bool:
    return bool(flags.get(flag, false))


func new_game() -> void:
    flags = {}
    player_name = "Calouro"
    start_from_save = false
    session_started = true
    player_position = Vector2.ZERO
    PlayerProfile.reset()
    Inventory.reset()
    Relations.reset()
    Clues.reset()
    Quests.reset()
    Clock.reset()
    StoryEvents.reset()
    Dialogue.reset()
    Quests.start_auto_quests()


func serialize() -> Dictionary:
    return {"flags": flags, "player_name": player_name, "level": current_level,
        "player_position": [player_position.x, player_position.y]}


func deserialize(d: Dictionary) -> void:
    flags = d.get("flags", {})
    player_name = str(d.get("player_name", "Calouro"))
    current_level = str(d.get("level", ""))
    var p: Array = d.get("player_position", [0, 0])
    player_position = Vector2(float(p[0]), float(p[1]))
    start_from_save = true
    session_started = true
