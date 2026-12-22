extends Node
## Cena de jogo: carrega a fase, posiciona o jogador e liga a câmera.

@export_file("*.tscn") var level_path: String = "res://scenes/levels/sandbox_mecanicas.tscn"

const TINTS := {"manha": Color(1, 1, 1), "tarde": Color(1.0, 0.9, 0.78), "noite": Color(0.52, 0.58, 0.86)}

var level: LevelBase

@onready var level_holder: Node2D = $LevelHolder
@onready var player: PlayerController = $Player
@onready var _tint: CanvasModulate = $DayNight


func _ready() -> void:
    if not GameState.session_started:
        GameState.new_game()  # permite rodar esta cena direto (F6) para testar
    var path := level_path
    if GameState.pending_level != "":
        path = GameState.pending_level
        GameState.pending_level = ""
    elif GameState.start_from_save and GameState.current_level != "":
        path = GameState.current_level
    var packed := load(path) as PackedScene
    if packed == null:
        push_error("Não foi possível carregar a fase: " + path)
        return
    level = packed.instantiate() as LevelBase
    level_holder.add_child(level)
    var entities := level.get_node_or_null("Entities")  # nó com y-sort: jogador passa atrás/à frente dos objetos
    if entities != null:
        player.reparent(entities, false)
    GameState.current_level = path
    if GameState.start_from_save:
        player.teleport(GameState.player_position)
    else:
        player.teleport(level.get_spawn_position())
    if level.use_camera_limits:
        player.set_camera_limits(level.camera_limits)
    GameState.start_from_save = false
    GameState.set_mode(GameState.Mode.EXPLORING)
    _tint.color = TINTS[Clock.get_period()]
    EventBus.period_changed.connect(_on_period_changed)
    EventBus.toast.connect(_on_toast)


## Ciclo de tempo visível: a luz muda suavemente entre manhã, tarde e noite.
func _on_period_changed(period: String) -> void:
    create_tween().tween_property(_tint, "color", TINTS[period], 2.0)


## Explosão de brilho no jogador ao obter item, pista ou tampinhas.
func _on_toast(_text: String, kind: String) -> void:
    if kind in ["item", "clue", "coin"] and is_instance_valid(player):
        Fx.spawn("fx_burst", 4, 12.0, player.global_position + Vector2(0, -14), player.get_parent(), 30)


func _process(_delta: float) -> void:
    if GameState.is_exploring():
        GameState.player_position = player.global_position
