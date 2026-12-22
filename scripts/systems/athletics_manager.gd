extends Node
## Gerencia o minigame de atletismo: entrada a partir do mapa, recompensa (concedida UMA vez por
## tentativa concluída) e retorno ao mapa principal sem reiniciar a partida.
## Reutiliza: Dialogue (confirmação), Inventory (tampinhas), Clock, GameState e SaveSystem/flags.

signal race_finished(result: Dictionary)

const CONFIG_PATH := "res://data/athletics.json"
const MINIGAME_SCENE := "res://scenes/maps/athletics/athletics_minigame.tscn"
const MAIN_SCENE := "res://scenes/game.tscn"
const MENU_SCENE := "res://scenes/main_menu.tscn"

var config: Dictionary = {}
var last_result: Dictionary = {}
## Testes desligam a troca real de cena (change_scene_to_file liberaria a cena de teste).
var scene_changes_enabled: bool = true
var last_scene_request: String = ""

var _pending: bool = false
var _return_position: Vector2 = Vector2.ZERO
var _attempt_open: bool = false


func _ready() -> void:
    var parsed: Variant = JSON.parse_string(FileAccess.get_file_as_string(CONFIG_PATH))
    config = parsed if parsed is Dictionary else {}
    Dialogue.ended.connect(_on_dialogue_ended)


# ---- entrada ---------------------------------------------------------------------------------
## Efeito "start_minigame": o minigame abre quando o diálogo de confirmação termina.
func queue_start() -> void:
    _pending = true


func set_return_point(pos: Vector2) -> void:
    _return_position = pos


func get_return_point() -> Vector2:
    return _return_position


func _on_dialogue_ended(_id: String) -> void:
    if _pending:
        _pending = false
        start_minigame.call_deferred()


func start_minigame() -> void:
    GameState.set_mode(GameState.Mode.MINIGAME)
    _goto(MINIGAME_SCENE)


# ---- recompensa -----------------------------------------------------------------------------
func attempts_today() -> int:
    return int(GameState.flags.get(_attempts_key(), 0))


func _attempts_key() -> String:
    return "atletismo_tentativas_dia_%d" % Clock.day


## Função pura: calcula tier e tampinhas para um tempo. Depois de `full_reward_attempts_per_day`
## tentativas no mesmo dia só a recompensa de participação é paga (evita farm infinito).
func compute_rewards(time_s: float, attempts_before: int) -> Dictionary:
    var th: Dictionary = config["thresholds_s"]
    var rw: Dictionary = config["rewards"]
    var capped := attempts_before >= int(config["full_reward_attempts_per_day"])
    var base := int(rw["participation"])
    var good := 0
    var excellent := 0
    var tier := "participou"
    if not capped:
        if time_s <= float(th["good"]):
            good = int(rw["good"])
            tier = "bom"
        if time_s <= float(th["excellent"]):
            excellent = int(rw["excellent"])
            tier = "excelente"
    return {"time": time_s, "tier": tier, "base": base, "good": good, "excellent": excellent,
        "total": base + good + excellent, "capped": capped}


## Chamado quando começa a corrida (depois da contagem). Abre a janela de recompensa da tentativa.
func begin_attempt() -> void:
    _attempt_open = true
    last_result = {}


## Chamado ao cruzar a chegada. IDEMPOTENTE: só a primeira chamada por tentativa paga a recompensa;
## chamadas seguintes (ex.: ficar na tela de resultado) devolvem o mesmo resultado sem pagar de novo.
func finish_race(time_s: float) -> Dictionary:
    if not _attempt_open:
        return last_result
    _attempt_open = false
    var result := compute_rewards(time_s, attempts_today())
    Inventory.add_tampinhas(int(result["total"]))
    GameState.set_flag(_attempts_key(), attempts_today() + 1)
    GameState.set_flag("atletismo_participou")
    Clock.advance(int(config.get("time_cost_minutes", 0)))
    result["tampinhas_after"] = Inventory.tampinhas
    last_result = result
    race_finished.emit(result)
    return result


# ---- retorno ---------------------------------------------------------------------------------
## Volta ao mapa principal reutilizando o caminho de "carregar posição" do Game: o estado
## (tampinhas, inventário, missões, relógio...) vive nos autoloads e não é reiniciado.
func return_to_map() -> void:
    _attempt_open = false
    if GameState.session_started:
        GameState.start_from_save = true
        GameState.player_position = _return_position
        _goto(MAIN_SCENE)
    else:
        _goto(MENU_SCENE)


func _goto(path: String) -> void:
    last_scene_request = path
    if scene_changes_enabled:
        get_tree().change_scene_to_file(path)
