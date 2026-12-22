class_name RegistrationSequence
extends Node
## Sequência de introdução: catraca bloqueada -> porteiro avisa -> cadastro -> catraca liberada.
## Máquina de estados com transições permitidas (impede interações fora de ordem). O estado fica em
## GameState.flags ("onb_state" + flags onb_alerted/onb_registered/onb_granted usados pelos diálogos),
## portanto é salvo pelo SaveSystem. Liberar a catraca exige o cadastro REAL (PlayerProfile.is_registered()).

signal step_changed(step: int)
signal completed

enum Step { PENDING, BLOCKED, ALERTED, REGISTERING, REGISTERED, GRANTED }

const STATE_NAMES: Array[String] = ["pending", "blocked", "alerted", "registering", "registered", "granted"]
## Transições válidas: de -> [para...]
const ALLOWED := {
    Step.PENDING: [Step.BLOCKED],
    Step.BLOCKED: [Step.ALERTED, Step.PENDING],
    Step.ALERTED: [Step.REGISTERING],
    Step.REGISTERING: [Step.ALERTED, Step.REGISTERED],
    Step.REGISTERED: [Step.GRANTED],
    Step.GRANTED: [],
}
const ALERT_SECONDS := 1.1

@export var creator_path: NodePath
## Flash branco de tela (foto do cadastro). Opcional: sem ele o cadastro funciona igual.
@export var flash_path: NodePath

var step: Step = Step.PENDING
var creator: CharacterCreator
var flash: ScreenFlash
var doorman: NPC
var terminal: RegistrationTerminal
var turnstiles: Array[Turnstile] = []
var goal: Area2D
var busy: bool = false
var ready_done: bool = false
var _audio: AudioStreamPlayer


func _ready() -> void:
    _audio = AudioStreamPlayer.new()
    add_child(_audio)
    # a sala de cadastro reparenta seus filhos no próximo quadro: espera antes de ligar tudo
    await get_tree().process_frame
    await get_tree().process_frame
    _wire()


func _wire() -> void:
    doorman = get_tree().get_first_node_in_group("onb_doorman") as NPC
    terminal = get_tree().get_first_node_in_group("onb_terminal") as RegistrationTerminal
    goal = get_tree().get_first_node_in_group("onb_goal") as Area2D
    creator = get_node_or_null(creator_path) as CharacterCreator
    flash = get_node_or_null(flash_path) as ScreenFlash
    turnstiles.clear()
    for t in get_tree().get_nodes_in_group("onb_turnstile"):
        turnstiles.append(t as Turnstile)
        (t as Turnstile).used.connect(on_turnstile_used)
    if terminal != null:
        terminal.used.connect(on_terminal_used)
    if creator != null:
        creator.confirmed.connect(_on_creator_confirmed)
        creator.cancelled.connect(_on_creator_cancelled)
    if goal != null:
        goal.body_entered.connect(_on_goal_entered)
    Dialogue.ended.connect(_on_dialogue_ended)
    _restore_state()
    ready_done = true


func state_name() -> String:
    return STATE_NAMES[step]


func _restore_state() -> void:
    var saved := str(GameState.flags.get("onb_state", "pending"))
    var idx := STATE_NAMES.find(saved)
    step = Step.PENDING if idx < 0 else idx as Step
    # estados que dependem do cadastro real: se o perfil não confirma, volta ao início
    if step >= Step.REGISTERED and not PlayerProfile.is_registered():
        step = Step.PENDING
    if step == Step.REGISTERING:
        step = Step.ALERTED
    if step == Step.BLOCKED:
        step = Step.PENDING   # a cena do porteiro não terminou: refaz
    _apply_flags()
    if step == Step.GRANTED:
        for t in turnstiles:
            t.set_open(true)


func _apply_flags() -> void:
    GameState.set_flag("onb_state", STATE_NAMES[step])
    GameState.set_flag("onb_alerted", step >= Step.ALERTED)
    GameState.set_flag("onb_registered", step >= Step.REGISTERED)
    GameState.set_flag("onb_granted", step >= Step.GRANTED)


## Única porta para mudar de estado; recusa transições fora de ordem.
func _set_step(to: Step) -> bool:
    if not (to in ALLOWED[step]):
        push_warning("Transição inválida do cadastro: %s -> %s" % [STATE_NAMES[step], STATE_NAMES[to]])
        return false
    step = to
    _apply_flags()
    step_changed.emit(int(step))
    return true


func _sfx(name: String) -> void:
    var s := Assets.sfx(name)
    if s != null:
        _audio.stream = s
        _audio.play()


# ---- catraca ---------------------------------------------------------------------------------
func on_turnstile_used(t: Turnstile) -> void:
    if busy:
        return
    match step:
        Step.PENDING:
            if _set_step(Step.BLOCKED):
                t.deny()
                _alert_cutscene()
        Step.BLOCKED:
            t.deny()
        Step.ALERTED, Step.REGISTERING:
            t.deny()
            EventBus.toast.emit("O cadastro é na sala à direita.", "hint")
        Step.REGISTERED:
            if PlayerProfile.is_registered() and t.grant():
                _set_step(Step.GRANTED)
            else:
                t.deny()
        Step.GRANTED:
            t.grant()


## Exclamação sobre o porteiro, ele se vira para o jogador e começa a conversa.
func _alert_cutscene() -> void:
    busy = true
    GameState.set_mode(GameState.Mode.CUTSCENE)
    var player := get_tree().get_first_node_in_group("player") as Node2D
    if doorman != null:
        if player != null:
            doorman.face_towards(player.global_position)
        doorman.indicator_override = "alert"
        doorman.refresh_visuals()
    _sfx("alerta")
    await get_tree().create_timer(ALERT_SECONDS).timeout
    if doorman != null:
        doorman.indicator_override = ""   # a exclamação some quando a conversa começa
        doorman.refresh_visuals()
    Dialogue.start("porteiro_cadastro_aviso", "porteiro")


func _on_dialogue_ended(id: String) -> void:
    match id:
        "porteiro_cadastro_aviso":
            if step == Step.BLOCKED:
                _set_step(Step.ALERTED)
            if doorman != null:
                doorman.face_down()
            busy = false
        "porteiro_interfone":
            busy = false
        "atendente_cadastro":
            # depois do "Sorria!" começa a sequência de cadastro (criador de personagem)
            busy = false
            if step == Step.ALERTED and creator != null and _set_step(Step.REGISTERING):
                creator.open()


# ---- terminal / criador --------------------------------------------------------------------
func on_terminal_used(_t: Node = null) -> void:
    if busy:
        return
    match step:
        Step.PENDING, Step.BLOCKED:
            _inspect("Atendente", "A atendente explica que o cadastro só é liberado depois que o porteiro avisar. Tente passar pela catraca primeiro.")
        Step.ALERTED:
            # a atendente fala ("Sorria!") e só então o cadastro começa (ver _on_dialogue_ended)
            busy = true
            Dialogue.start("atendente_cadastro", "atendente")
        Step.REGISTERED, Step.GRANTED:
            _inspect("Atendente", "Cadastro de %s concluído. Não é possível cadastrar novamente." % PlayerProfile.player_name)


func _inspect(title: String, text: String) -> void:
    EventBus.request_inspect.emit({"title": title, "text": text})


func _on_creator_confirmed(raw_name: String, appearance: Dictionary) -> void:
    if step != Step.REGISTERING:
        return
    var result := PlayerProfile.commit_registration(raw_name, appearance)
    if not result["ok"]:
        creator.show_error(str(result["error"]))
        return
    creator.close_form()
    _set_step(Step.REGISTERED)
    busy = true
    if flash != null:                      # a "foto": flash branco rápido que some suavemente
        flash.flash()
        await flash.finished
    EventBus.toast.emit("Cadastro realizado com sucesso!", "quest")
    _sfx("cadastro_ok")
    creator.show_success()
    await creator.success_finished
    Dialogue.start("porteiro_interfone", "porteiro")   # o porteiro avisa que a catraca já libera


func _on_creator_cancelled() -> void:
    if step == Step.REGISTERING:
        _set_step(Step.ALERTED)
    GameState.set_mode(GameState.Mode.EXPLORING)


# ---- chegada --------------------------------------------------------------------------------
func _on_goal_entered(body: Node) -> void:
    if body is PlayerController and step == Step.GRANTED and not GameState.has_flag("onb_crossed"):
        GameState.set_flag("onb_crossed")
        EventBus.toast.emit("Você atravessou a catraca. Bem-vindo(a) ao IFRN, %s!" % PlayerProfile.player_name, "quest")
        completed.emit()
