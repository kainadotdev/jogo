#!/usr/bin/env python3
"""Gera a bancada de testes das mecânicas (NÃO é o mapa do jogo): data/sandbox_floor.json,
scenes/levels/sandbox_mecanicas.tscn e docs/sandbox_preview.png (render PIL do mesmo layout).
Usa tileset, props e sprites reais. Origem de todas as entidades = pés (y-sort)."""
import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "art"))
from PIL import Image  # noqa: E402
from common import ROOT  # noqa: E402

COLS, ROWS = 50, 23
LEGEND = {"g": "grass_a", "h": "grass_b", "f": "grass_flowers", "s": "sidewalk", "c": "sidewalk_cracked", "p": "pavers",
          "a": "asphalt", "b": "asphalt_b", "d": "road_dash", "n": "curb_n", "u": "curb_s", "k": "floor_checker",
          "o": "floor_porcelain", "t": "tactile", "H": "hedge", "X": "crosswalk"}


def floor_rows():
    g = [["g"] * COLS for _ in range(ROWS)]
    for y in range(ROWS):
        for x in range(COLS):
            v = (x * 7 + y * 13) % 11
            g[y][x] = "f" if v == 0 else ("h" if v % 3 == 0 else "g")
    for x in range(COLS):
        g[0][x] = "H"
    for y in (10, 11, 17, 18, 19):
        for x in range(COLS):
            g[y][x] = "c" if (x * 5 + y) % 9 == 0 else "s"
    for x in range(COLS):
        g[12][x] = "n"; g[16][x] = "u"
        for y in (13, 14, 15):
            g[y][x] = ("d" if x % 4 < 2 else "a") if y == 14 else ("b" if (x + y) % 5 == 0 else "a")
    for x in range(18, 22):
        for y in (13, 14, 15):
            g[y][x] = "X"
    for y in range(3, 9):
        for x in range(12, 28):
            g[y][x] = "p"
    for y in range(6, 10):
        for x in range(27, 34):
            g[y][x] = "k" if (x + y) % 2 == 0 else "o"
    for x in (19, 20):
        g[9][x] = "t"
    return ["".join(r) for r in g]


# nome, textura, x, y(pés), colisão sólida (w,h) ou None
PROPS = [
    ("Guarita", "guarita", 40, 168, (34, 16)), ("BalcaoCantina", "balcao_cantina", 70, 96, (58, 14)),
    ("Arvore1", "arvore", 215, 106, (12, 8)), ("Arvore2", "arvore", 610, 56, (12, 8)),
    ("Palmeira1", "palmeira", 24, 346, (10, 6)), ("Palmeira2", "palmeira", 616, 346, (10, 6)),
    ("Arbusto1", "arbusto", 120, 136, None), ("Arbusto2", "arbusto", 168, 136, None), ("Arbusto3", "arbusto", 312, 100, None),
    ("Poste1", "poste", 150, 178, (6, 5)), ("Poste2", "poste", 480, 178, (6, 5)),
    ("PlacaIFRN", "placa_ifrn", 330, 134, (40, 6)), ("Bicicletario", "bicicletario", 250, 336, None),
    ("Cone1", "cone", 548, 176, None), ("Cone2", "cone", 632, 176, None),
    ("Caixote", "caixote", 200, 190, (22, 14)),
    ("QuadroBranco", "quadro_branco", 470, 118, None), ("Armario", "armario", 522, 118, (26, 12)),
    ("Carteira1", "carteira", 446, 146, None), ("Carteira2", "carteira", 474, 146, None), ("Carteira3", "carteira", 502, 146, None),
    ("VasoPlanta", "vaso_planta", 436, 118, None), ("Bebedouro", "bebedouro", 410, 146, (14, 8)),
    ("Extintor", "extintor", 452, 100, None), ("Catraca", "catraca", 296, 160, (20, 12)), ("Cancela", "cancela", 360, 160, None),
    ("MesaCantina", "mesa_cantina", 120, 330, (40, 12)),
    # --- extensão à direita: entrada do minigame de atletismo
    ("PortalAtletismo", "portal_atletismo", 730, 172, (60, 10)),
    ("Poste3", "poste", 676, 178, (6, 5)), ("Poste4", "poste", 784, 178, (6, 5)),
    ("Arvore3", "arvore", 700, 70, (12, 8)), ("Arbusto4", "arbusto", 690, 140, None), ("Arbusto5", "arbusto", 772, 140, None),
    ("Palmeira3", "palmeira", 780, 346, (10, 6)), ("Banco3", "banco", 700, 320, None),
]
ENTRANCES = [("EntradaAtletismo", 730, 184)]
DECALS = [("TerraVermelha", "terra_vermelha", 420, 316)]
# NPCs: nome, character_id, x, y
NPCS = [("Porteiro", "porteiro", 70, 180), ("KN", "kn", 260, 70), ("Maria", "maria", 400, 70), ("Sofia", "sofia", 500, 70),
        ("Cantina", "cantina", 116, 106)]
# examináveis: nome, interaction_id, x, y, (w,h) da área
EXAMS = [("AvisoAuditorio", "aviso_auditorio", 180, 300, (30, 36)), ("LixeiraPapel", "lixeira_papel", 300, 310, (18, 24)),
         ("PedraEstranha", "pedra_estranha", 420, 310, (24, 18)), ("BottonBanco", "botton_banco", 540, 305, (36, 22)),
         ("LixeiraTampinhas", "lixeira_tampinhas", 80, 310, (18, 24))]
GATE = ("PortaoAuditorio", "portao_auditorio", 590, 165)
ZONE = ("ZonaRestrita", "zona_restrita", 590, 122, (96, 56))
SPAWN = (320, 190)

_ext = {}


def ext(kind, path):
    key = (kind, path)
    if key not in _ext:
        _ext[key] = len(_ext) + 1
    return _ext[key]


_shapes = {}


def shape(w, h):
    if (w, h) not in _shapes:
        _shapes[(w, h)] = f"rs{len(_shapes) + 1}"
    return _shapes[(w, h)]


def tex_size(name):
    with Image.open(os.path.join(ROOT, f"assets/props/{name}.png")) as im:
        return im.size


def sprite_node(parent, name, tex, extra=""):
    w, h = tex_size(tex)
    i = ext("Texture2D", f"res://assets/props/{tex}.png")
    return (f'[node name="{name}" type="Sprite2D" parent="{parent}"]\ncentered = false\noffset = Vector2({-w // 2}, {-h})\n'
            f'texture = ExtResource("{i}")\n{extra}\n')


def build():
    rows = floor_rows()
    with open(os.path.join(ROOT, "data/sandbox_floor.json"), "w") as f:
        json.dump({"legend": LEGEND, "rows": rows}, f, indent=0)
    nodes = []
    lvl = ext("Script", "res://scripts/world/level_base.gd")
    fl = ext("Script", "res://scripts/world/sandbox_floor.gd")
    tset = ext("TileSet", "res://assets/tilesets/campus.tres")
    npc_s = ext("Script", "res://scripts/world/npc.gd")
    exa_s = ext("Script", "res://scripts/world/examinable.gd")
    gate_s = ext("Script", "res://scripts/world/gate.gd")
    zone_s = ext("Script", "res://scripts/world/restricted_zone.gd")
    nodes.append(f'[node name="Floor" type="TileMapLayer" parent="."]\nz_index = -10\ntile_set = ExtResource("{tset}")\nscript = ExtResource("{fl}")\n')
    nodes.append('[node name="Decals" type="Node2D" parent="."]\nz_index = -5\n')
    for n, tex, x, y in DECALS:
        nodes.append(sprite_node("Decals", n, tex, f"position = Vector2({x}, {y})\n"))
    nodes.append('[node name="Bounds" type="StaticBody2D" parent="."]\ncollision_layer = 1\n')
    for nm, pos, w, h in [("Top", (400, -8), 840, 16), ("Bottom", (400, 368), 840, 16), ("Left", (-8, 180), 16, 400), ("Right", (808, 180), 16, 400)]:
        nodes.append(f'[node name="{nm}" type="CollisionShape2D" parent="Bounds"]\nposition = Vector2({pos[0]}, {pos[1]})\nshape = SubResource("{shape(w, h)}")\n')
    nodes.append('[node name="Entities" type="Node2D" parent="."]\ny_sort_enabled = true\n')
    for n, tex, x, y, solid in PROPS:
        if solid:
            nodes.append(f'[node name="{n}" type="StaticBody2D" parent="Entities"]\nposition = Vector2({x}, {y})\ncollision_layer = 1\n')
            nodes.append(f'[node name="Shape" type="CollisionShape2D" parent="Entities/{n}"]\nposition = Vector2(0, {-solid[1] // 2})\nshape = SubResource("{shape(*solid)}")\n')
            nodes.append(sprite_node(f"Entities/{n}", "Sprite", tex))
        else:
            nodes.append(sprite_node("Entities", n, tex, f"position = Vector2({x}, {y})\n"))
    for n, cid, x, y in NPCS:
        nodes.append(f'[node name="{n}" type="Area2D" parent="Entities"]\nposition = Vector2({x}, {y})\nscript = ExtResource("{npc_s}")\ncharacter_id = "{cid}"\n')
        nodes.append(f'[node name="CollisionShape2D" type="CollisionShape2D" parent="Entities/{n}"]\nposition = Vector2(0, -11)\nshape = SubResource("{shape(22, 22)}")\n')
    for n, iid, x, y, (w, h) in EXAMS:
        nodes.append(f'[node name="{n}" type="Area2D" parent="Entities"]\nposition = Vector2({x}, {y})\nscript = ExtResource("{exa_s}")\ninteraction_id = "{iid}"\n')
        nodes.append(f'[node name="CollisionShape2D" type="CollisionShape2D" parent="Entities/{n}"]\nposition = Vector2(0, {-h // 2})\nshape = SubResource("{shape(w, h)}")\n')
    gn, gid, gx, gy = GATE
    nodes.append(f'[node name="{gn}" type="Area2D" parent="Entities"]\nposition = Vector2({gx}, {gy})\nscript = ExtResource("{gate_s}")\ndisplay_name = "Portão do corredor"\ninteraction_id = "{gid}"\n')
    nodes.append(f'[node name="CollisionShape2D" type="CollisionShape2D" parent="Entities/{gn}"]\nposition = Vector2(0, -16)\nshape = SubResource("{shape(76, 34)}")\n')
    nodes.append(f'[node name="Blocker" type="StaticBody2D" parent="Entities/{gn}"]\ncollision_layer = 1\n')
    nodes.append(f'[node name="CollisionShape2D" type="CollisionShape2D" parent="Entities/{gn}/Blocker"]\nposition = Vector2(0, -8)\nshape = SubResource("{shape(60, 12)}")\n')
    ent_s = ext("Script", "res://scripts/world/minigame_entrance.gd")
    for n, x, y in ENTRANCES:
        nodes.append(f'[node name="{n}" type="Area2D" parent="Entities"]\nposition = Vector2({x}, {y})\nscript = ExtResource("{ent_s}")\n')
        nodes.append(f'[node name="CollisionShape2D" type="CollisionShape2D" parent="Entities/{n}"]\nposition = Vector2(0, -13)\nshape = SubResource("{shape(60, 26)}")\n')
    zn, zid, zx, zy, (zw, zh) = ZONE
    nodes.append(f'[node name="{zn}" type="Area2D" parent="."]\nposition = Vector2({zx}, {zy})\nscript = ExtResource("{zone_s}")\ninteraction_id = "{zid}"\n')
    nodes.append(f'[node name="CollisionShape2D" type="CollisionShape2D" parent="{zn}"]\nshape = SubResource("{shape(zw, zh)}")\n')
    nodes.append(f'[node name="PlayerSpawn" type="Marker2D" parent="."]\nposition = Vector2({SPAWN[0]}, {SPAWN[1]})\n')

    head = f'[gd_scene load_steps={len(_ext) + len(_shapes) + 1} format=3]\n\n'
    for (kind, path), i in sorted(_ext.items(), key=lambda kv: kv[1]):
        head += f'[ext_resource type="{kind}" path="{path}" id="{i}"]\n'
    head += "\n"
    for (w, h), sid in _shapes.items():
        head += f'[sub_resource type="RectangleShape2D" id="{sid}"]\nsize = Vector2({w}, {h})\n\n'
    head += f'[node name="SandboxMecanicas" type="Node2D"]\nscript = ExtResource("{lvl}")\nlevel_id = "sandbox"\nuse_camera_limits = true\ncamera_limits = Rect2i(0, 0, 800, 368)\n\n'
    with open(os.path.join(ROOT, "scenes/levels/sandbox_mecanicas.tscn"), "w") as f:
        f.write(head + "\n".join(nodes))


def preview():
    tiles = Image.open(os.path.join(ROOT, "assets/tilesets/campus.png")).convert("RGBA")
    info = json.load(open(os.path.join(ROOT, "assets/tilesets/campus_tiles.json")))
    names = info["names"]
    rows = floor_rows()
    img = Image.new("RGBA", (COLS * 16, ROWS * 16), (0, 0, 0, 255))
    for y, r in enumerate(rows):
        for x, ch in enumerate(r):
            i = names.index(LEGEND[ch])
            img.alpha_composite(tiles.crop(((i % 8) * 16, (i // 8) * 16, (i % 8) * 16 + 16, (i // 8) * 16 + 16)), (x * 16, y * 16))
    ents = []
    for n, tex, x, y in DECALS:
        im = Image.open(os.path.join(ROOT, f"assets/props/{tex}.png")).convert("RGBA")
        img.alpha_composite(im, (x - im.width // 2, y - im.height))
    for n, tex, x, y, _ in PROPS:
        ents.append((y, Image.open(os.path.join(ROOT, f"assets/props/{tex}.png")).convert("RGBA"), x, y))
    shadow = Image.open(os.path.join(ROOT, "assets/characters/shadow.png")).convert("RGBA")
    for n, cid, x, y in NPCS + [("Player", "player", SPAWN[0], SPAWN[1])]:
        sh = Image.open(os.path.join(ROOT, f"assets/characters/{cid}.png")).convert("RGBA").crop((0, 0, 16, 24))
        comp = Image.new("RGBA", (16, 30), (0, 0, 0, 0)); comp.alpha_composite(shadow, (0, 24)); comp.alpha_composite(sh, (0, 0))
        ents.append((y, comp, x, y + 3))
    inter = {i["id"]: i for i in json.load(open(os.path.join(ROOT, "data/interactions.json")))["interactions"]}
    for n, iid, x, y, _ in EXAMS:
        t = inter[iid].get("sprite")
        if t:
            ents.append((y, Image.open(os.path.join(ROOT, f"assets/props/{t}.png")).convert("RGBA"), x, y))
    gate = Image.open(os.path.join(ROOT, "assets/props/portao.png")).convert("RGBA").crop((0, 0, 64, 36))
    ents.append((GATE[3], gate, GATE[2], GATE[3]))
    for y, im, x, fy in sorted(ents, key=lambda e: e[0]):
        img.alpha_composite(im, (x - im.width // 2, fy - im.height))
    for n, iid, x, y, _ in EXAMS:   # sprites dos examináveis
        pass
    return img


if __name__ == "__main__":
    build()
    pv = preview()
    pv.save(os.path.join(ROOT, "docs/sandbox_preview.png"))
    print("sandbox:", len(PROPS), "props,", len(NPCS), "npcs,", len(EXAMS), "examináveis")
