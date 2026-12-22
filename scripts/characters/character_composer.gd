class_name CharacterComposer
extends RefCounted
## Compõe o personagem do jogador a partir de camadas (corpo, roupa, cabelo) em tempo de execução.
## Camadas: assets/characters/parts/<molde>/{body_<gênero>,outfit_<roupa>_<forma>,hair_<cabelo>}.png
## Moldes: "walk" (64x96, frames 16x24), "run" (80x24), "face" (192x48, 4 emoções).
## Cores-família nas camadas: vermelho puro = pele, verde puro = cabelo (valor = sombreamento).
## O contorno é refeito sobre a união das camadas. Resultados ficam em cache por aparência.
## Catálogo (opções disponíveis): data/character_parts.json — adicionar opção = novo PNG + entrada no JSON.

const PARTS_DIR := "res://assets/characters/parts/"
const CATALOG_PATH := "res://data/character_parts.json"
const INK := Color(0.106, 0.106, 0.149, 1.0)
const FACE_EMOTIONS: Array[String] = ["neutro", "feliz", "bravo", "surpreso"]

static var _catalog: Dictionary = {}
static var _cache: Dictionary = {}


static func catalog() -> Dictionary:
    if _catalog.is_empty():
        var parsed: Variant = JSON.parse_string(FileAccess.get_file_as_string(CATALOG_PATH))
        _catalog = parsed if parsed is Dictionary else {}
    return _catalog


static func options(group: String) -> Array:
    return catalog().get(group, [])


static func find_option(group: String, id: String) -> Dictionary:
    for o in options(group):
        if o["id"] == id:
            return o
    var list := options(group)
    return list[0] if not list.is_empty() else {}


static func defaults() -> Dictionary:
    return (catalog().get("defaults", {}) as Dictionary).duplicate()


## Garante que todos os campos existam e apontem para opções válidas do catálogo.
static func sanitize(app: Dictionary) -> Dictionary:
    var d := defaults()
    var out := {}
    var groups := {"gender": "genders", "skin": "skins", "hair": "hairs", "hair_color": "hair_colors", "outfit": "outfits"}
    for key in groups:
        var wanted := str(app.get(key, d.get(key, "")))
        var found := false
        for o in options(groups[key]):
            if o["id"] == wanted:
                found = true
        out[key] = wanted if found else str(d.get(key, find_option(groups[key], "").get("id", "")))
    return out


static func cache_key(app: Dictionary, kind: String) -> String:
    var a := sanitize(app)
    return "%s|%s|%s|%s|%s|%s" % [kind, a["gender"], a["skin"], a["hair"], a["hair_color"], a["outfit"]]


static func bake(app: Dictionary, kind: String) -> Texture2D:
    var key := cache_key(app, kind)
    if _cache.has(key):
        return _cache[key]
    var a := sanitize(app)
    var gender := find_option("genders", a["gender"])
    var skin := Color(str(find_option("skins", a["skin"])["color"]))
    var hair := Color(str(find_option("hair_colors", a["hair_color"])["color"]))
    var names := ["body_%s" % gender["id"], "outfit_%s_%s" % [a["outfit"], gender["shape"]], "hair_%s" % a["hair"]]
    var result: Image = null
    for n in names:
        var tex := load("%s%s/%s.png" % [PARTS_DIR, kind, n]) as Texture2D
        if tex == null:
            push_error("Camada ausente: %s/%s" % [kind, n])
            continue
        var img := tex.get_image()
        img.convert(Image.FORMAT_RGBA8)
        _recolor(img, skin, hair)
        if result == null:
            result = Image.create(img.get_width(), img.get_height(), false, Image.FORMAT_RGBA8)
        result.blend_rect(img, Rect2i(Vector2i.ZERO, img.get_size()), Vector2i.ZERO)
    if result == null:
        return null
    var frame: Array = catalog()["frames"][kind]
    _outline(result, int(frame[0]), int(frame[1]), 2 if kind == "face" else 1)
    var texture := ImageTexture.create_from_image(result)
    _cache[key] = texture
    return texture


static func clear_cache() -> void:
    _cache.clear()


static func _recolor(img: Image, skin: Color, hair: Color) -> void:
    for y in img.get_height():
        for x in img.get_width():
            var c := img.get_pixel(x, y)
            if c.a < 0.5:
                continue
            if c.b < 0.01 and c.g < 0.01 and c.r > 0.01:
                img.set_pixel(x, y, Color(skin.r * c.r, skin.g * c.r, skin.b * c.r, 1.0))
            elif c.r < 0.01 and c.b < 0.01 and c.g > 0.01:
                img.set_pixel(x, y, Color(hair.r * c.g, hair.g * c.g, hair.b * c.g, 1.0))


static func _outline(img: Image, cw: int, ch: int, passes: int) -> void:
    for _p in passes:
        var src := img.duplicate() as Image
        for cy in range(0, img.get_height(), ch):
            for cx in range(0, img.get_width(), cw):
                for y in range(cy, cy + ch):
                    for x in range(cx, cx + cw):
                        if src.get_pixel(x, y).a > 0.0:
                            continue
                        for d in [Vector2i(1, 0), Vector2i(-1, 0), Vector2i(0, 1), Vector2i(0, -1)]:
                            var nx: int = x + d.x
                            var ny: int = y + d.y
                            if nx < cx or nx >= cx + cw or ny < cy or ny >= cy + ch:
                                continue
                            if src.get_pixel(nx, ny).a > 0.0:
                                img.set_pixel(x, y, INK)
                                break
