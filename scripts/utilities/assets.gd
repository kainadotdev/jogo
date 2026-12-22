class_name Assets
extends RefCounted
## Acesso centralizado aos assets por convenção de nome. Retorna null se não existir
## (a UI/mundo cai no comportamento sem arte). Regenerar tudo: python3 tools/generate_assets.py

static func _tex(path: String) -> Texture2D:
    return load(path) as Texture2D if ResourceLoader.exists(path) else null


## Sprite sheet 64x96: 4 colunas (parado, andar A, andar B, respiração) x 4 linhas (baixo, esquerda, direita, cima).
static func char_sheet(id: String) -> Texture2D:
    return _tex("res://assets/characters/%s.png" % id)


static func shadow() -> Texture2D:
    return _tex("res://assets/characters/shadow.png")


## Faceset 48x48. Emoções: neutro, feliz, bravo, surpreso (cai no neutro se não existir).
static func face(id: String, emotion: String = "neutro") -> Texture2D:
    if emotion != "" and emotion != "neutro":
        var t := _tex("res://assets/ui/faces/%s_%s.png" % [id, emotion])
        if t != null:
            return t
    return _tex("res://assets/ui/faces/%s.png" % id)


static func item_icon(id: String) -> Texture2D:
    return _tex("res://assets/items/%s.png" % id)


static func prop(name: String) -> Texture2D:
    return _tex("res://assets/props/%s.png" % name)


static func fx(name: String) -> Texture2D:
    return _tex("res://assets/fx/%s.png" % name)


static func ui_icon(name: String) -> Texture2D:
    return _tex("res://assets/ui/icons/%s.png" % name)


static func key_icon(name: String) -> Texture2D:
    return _tex("res://assets/ui/keys/key_%s.png" % name)


static func toast_icon(kind: String) -> Texture2D:
    var t := _tex("res://assets/ui/toast/%s.png" % kind)
    return t if t != null else _tex("res://assets/ui/toast/info.png")


static func heart(kind: String) -> Texture2D:
    return _tex("res://assets/ui/hearts/heart_%s.png" % kind)


## Assets do minigame de atletismo (pista, props, corredor, contagem, medalhas, barras).
static func athl(name: String) -> Texture2D:
    return _tex("res://assets/athletics/%s.png" % name)


static func onboarding(name: String) -> Texture2D:
    return _tex("res://assets/onboarding/%s.png" % name)


static func sfx(name: String) -> AudioStream:
    var p := "res://assets/audio/sfx/%s.wav" % name
    return load(p) as AudioStream if ResourceLoader.exists(p) else null


static func clue_icon(type: String) -> Texture2D:
    return _tex("res://assets/ui/icons/clue_%s.png" % type)
