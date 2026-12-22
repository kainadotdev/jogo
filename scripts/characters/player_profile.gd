extends Node
## Dados persistentes do personagem do jogador: nome, aparência (modular), estado do cadastro.
## Reutiliza o SaveSystem (chave "profile") e o GameState.player_name (usado pelos diálogos).
## O personagem é composto por CharacterComposer; qualquer cena usa walk_texture()/run_texture()/face_texture().

signal appearance_changed

const NAME_MIN := 2
const NAME_MAX := 20
## Só caracteres que a fonte do jogo desenha.
const NAME_ALLOWED := "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyzÁÀÂÃÉÊÍÓÔÕÚÇáàâãäéêíóôõúüç -'."

var registered: bool = false
var player_name: String = "Calouro"
var appearance: Dictionary = {}
var _faces: Dictionary = {}


func _ready() -> void:
    reset()


func reset() -> void:
    registered = false
    player_name = "Calouro"
    appearance = CharacterComposer.defaults()
    _faces.clear()
    appearance_changed.emit()


func is_registered() -> bool:
    return registered and validate_name(player_name) == ""


## Normaliza: remove espaços nas pontas e repetidos.
func clean_name(raw: String) -> String:
    var parts := raw.strip_edges().split(" ", false)
    return " ".join(parts)


## Retorna "" se válido, senão a mensagem de erro (mostrada na interface).
func validate_name(raw: String) -> String:
    var n := clean_name(raw)
    if n.is_empty():
        return "Digite um nome."
    if n.length() < NAME_MIN:
        return "O nome precisa ter pelo menos %d letras." % NAME_MIN
    if n.length() > NAME_MAX:
        return "O nome pode ter no máximo %d caracteres." % NAME_MAX
    var letters := 0
    for ch in n:
        if not NAME_ALLOWED.contains(ch):
            return "Use apenas letras, espaço, hífen e apóstrofo."
        if ch != " " and ch != "-" and ch != "'" and ch != ".":
            letters += 1
    if letters < NAME_MIN:
        return "O nome precisa ter pelo menos %d letras." % NAME_MIN
    var first := n[0]
    if first == "-" or first == "'" or first == ".":
        return "O nome deve começar com uma letra."
    return ""


## Conclui o cadastro (uma única vez). Retorna {ok, error}.
func commit_registration(raw_name: String, app: Dictionary) -> Dictionary:
    if registered:
        return {"ok": false, "error": "O cadastro já foi realizado."}
    var err := validate_name(raw_name)
    if err != "":
        return {"ok": false, "error": err}
    player_name = clean_name(raw_name)
    appearance = CharacterComposer.sanitize(app)
    registered = true
    GameState.player_name = player_name
    GameState.set_flag("cadastro_concluido")
    _faces.clear()
    appearance_changed.emit()
    return {"ok": true, "error": ""}


func walk_texture() -> Texture2D:
    var t := CharacterComposer.bake(appearance, "walk")
    return t if t != null else Assets.char_sheet("player")


func run_texture() -> Texture2D:
    var t := CharacterComposer.bake(appearance, "run")
    return t if t != null else Assets.athl("runner_player")


func face_texture(emotion: String = "neutro") -> Texture2D:
    var idx := maxi(0, CharacterComposer.FACE_EMOTIONS.find(emotion))
    var key := "%s|%d" % [CharacterComposer.cache_key(appearance, "face"), idx]
    if not _faces.has(key):
        var sheet := CharacterComposer.bake(appearance, "face")
        if sheet == null:
            return Assets.face("player", emotion)
        var at := AtlasTexture.new()
        at.atlas = sheet
        at.region = Rect2(idx * 48, 0, 48, 48)
        _faces[key] = at
    return _faces[key]


func serialize() -> Dictionary:
    return {"registered": registered, "name": player_name, "appearance": appearance}


func deserialize(d: Dictionary) -> void:
    registered = bool(d.get("registered", false))
    player_name = str(d.get("name", "Calouro"))
    appearance = CharacterComposer.sanitize(d.get("appearance", {}))
    GameState.player_name = player_name
    _faces.clear()
    appearance_changed.emit()
