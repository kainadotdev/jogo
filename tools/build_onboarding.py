#!/usr/bin/env python3
"""Gera a ÁREA DE CADASTRO (introdução), isolada do mapa principal:
data/onboarding_layout.json, scenes/onboarding/{registration_area,registration_room,character_creator}.tscn
e docs/onboarding_preview.png. Origem dos objetos = pés (y-sort). Mapa de 40x22 tiles (640x352)."""
import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "art"))
from PIL import Image  # noqa: E402
from common import ROOT  # noqa: E402

COLS, ROWS = 40, 22
DIV_COL = 28
GAPS = [(11, 12), (15, 16), (19, 20)]          # colunas das passagens das catracas
DOOR_ROWS = (14, 15, 16)                        # abertura da sala de cadastro
LEGEND = {"T": "wall_inner_top", "I": "wall_inner", "o": "floor_porcelain", "k": "floor_checker", "c": "carpet",
          "f": "fence", "t": "tactile"}
TURNSTILES = [("Catraca1", 192, 190), ("Catraca2", 256, 190), ("Catraca3", 320, 190)]
DOORMAN = ("Porteiro", 96, 244)
COUNTER = (80, 264)
SPAWN = (320, 316)

# nome, textura, x, y(pés), colisão (w,h) ou None
AREA_PROPS = [
    ("Balcao", "onboarding/balcao_portaria", 80, 264, (112, 8)),
    ("PortaEntrada", "onboarding/porta_entrada", 320, 352, None),
    ("PlacaCatracas", "onboarding/placa_catracas", 256, 156, None),
    ("PlacaCadastro", "onboarding/placa_cadastro", 456, 224, None),
    ("Relogio", "props/relogio", 320, 42, None), ("Mural1", "props/mural", 140, 48, None), ("Mural2", "props/mural", 440, 48, None),
    ("Vaso1", "props/vaso_planta", 36, 330, (12, 8)), ("Vaso2", "props/vaso_planta", 424, 330, (12, 8)),
    ("Vaso3", "props/vaso_planta", 36, 92, (12, 8)), ("Vaso4", "props/vaso_planta", 424, 92, (12, 8)),
    ("Extintor", "props/extintor", 28, 200, None), ("Bebedouro", "props/bebedouro", 410, 230, (14, 8)),
    ("Banco1", "props/banco", 380, 330, None), ("Banco2", "props/banco", 120, 160, None), ("Banco3", "props/banco", 340, 160, None),
]
ROOM_PROPS = [
    ("Computador", "onboarding/computador_cadastro", 552, 240, (46, 12)),
    ("RelogioSala", "props/relogio", 548, 42, None), ("QuadroSala", "props/quadro_branco", 500, 56, None),
    ("ArmarioSala", "props/armario", 606, 100, (26, 12)), ("VasoSala1", "props/vaso_planta", 484, 118, (12, 8)),
    ("VasoSala2", "props/vaso_planta", 610, 330, (12, 8)), ("BebedouroSala", "props/bebedouro", 520, 110, (14, 8)),
    ("BancoSala", "props/banco", 500, 330, None),
]
DECALS = [("TapeteEntrada", "onboarding/tapete_azul", 320, 340), ("TapeteSaguao", "onboarding/tapete_verde", 240, 126),
          ("TapetePorta", "onboarding/tapete_porta", 456, 274)]
GOAL = (240, 112, 190, 72)
# saída pela porta de entrada de volta à calçada da portaria (exterior em tools/build_portaria.py)
EXIT = (320, 350, 44, 12)
EXIT_TARGET = ("res://scenes/levels/portaria_exterior.tscn", 672, 116)

_ext, _shapes = {}, {}


def ext(kind, path):
    _ext.setdefault((kind, path), len(_ext) + 1)
    return _ext[(kind, path)]


def shape(w, h):
    _shapes.setdefault((w, h), f"rs{len(_shapes) + 1}")
    return _shapes[(w, h)]


def tex_size(rel):
    with Image.open(os.path.join(ROOT, f"assets/{rel}.png")) as im:
        return im.size


def sprite(parent, name, rel, extra=""):
    w, h = tex_size(rel)
    return (f'[node name="{name}" type="Sprite2D" parent="{parent}"]\ncentered = false\noffset = Vector2({-w // 2}, {-h})\n'
            f'texture = ExtResource("{ext("Texture2D", f"res://assets/{rel}.png")}")\n{extra}\n')


def prop_nodes(parent, props):
    out = []
    for n, rel, x, y, solid in props:
        if solid:
            out.append(f'[node name="{n}" type="StaticBody2D" parent="{parent}"]\nposition = Vector2({x}, {y})\ncollision_layer = 1\n')
            out.append(f'[node name="Shape" type="CollisionShape2D" parent="{parent}/{n}"]\nposition = Vector2(0, {-solid[1] // 2})\nshape = SubResource("{shape(*solid)}")\n')
            out.append(sprite(f"{parent}/{n}", "Sprite", rel))
        else:
            out.append(sprite(parent, n, rel, f"position = Vector2({x}, {y})\n"))
    return out


def header(root_line, nodes):
    head = f'[gd_scene load_steps={len(_ext) + len(_shapes) + 1} format=3]\n\n'
    for (kind, path), i in sorted(_ext.items(), key=lambda kv: kv[1]):
        head += f'[ext_resource type="{kind}" path="{path}" id="{i}"]\n'
    head += "\n"
    for (w, h), sid in _shapes.items():
        head += f'[sub_resource type="RectangleShape2D" id="{sid}"]\nsize = Vector2({w}, {h})\n\n'
    return head + root_line + "\n\n" + "\n".join(nodes)


def layout():
    g = [["o"] * COLS for _ in range(ROWS)]
    for x in range(COLS):
        g[0][x] = "T"; g[ROWS - 1][x] = "T"
        for y in (1, 2):
            g[y][x] = "I"
    for y in range(ROWS):
        g[y][0] = "T"; g[y][COLS - 1] = "T"
    for y in range(3, ROWS - 1):
        g[y][DIV_COL] = "o" if y in DOOR_ROWS else "T"
        for x in range(1, DIV_COL):
            g[y][x] = "k" if y <= 10 else "o"
        for x in range(DIV_COL + 1, COLS - 1):
            g[y][x] = "c"
    for y in (1, 2):
        g[y][DIV_COL] = "I"
    for x in range(1, DIV_COL):
        g[11][x] = "f"
    for a, b in GAPS:
        for x in (a, b):
            g[11][x] = "o"; g[12][x] = "t"
    return ["".join(r) for r in g]


def build():
    rows = layout()
    with open(os.path.join(ROOT, "data/onboarding_layout.json"), "w") as f:
        json.dump({"legend": LEGEND, "rows": rows}, f, indent=0)
    os.makedirs(os.path.join(ROOT, "scenes/onboarding"), exist_ok=True)

    # ---- sala de cadastro (conteúdo) -------------------------------------------------------
    _ext.clear(); _shapes.clear()
    rs = ext("Script", "res://scripts/onboarding/registration_room.gd")
    ts = ext("Script", "res://scripts/onboarding/registration_terminal.gd")
    nodes = [f'[node name="Terminal" type="Area2D" parent="."]\nposition = Vector2(552, 240)\nscript = ExtResource("{ts}")\n',
             f'[node name="CollisionShape2D" type="CollisionShape2D" parent="Terminal"]\nposition = Vector2(0, -16)\nshape = SubResource("{shape(56, 32)}")\n']
    nodes += prop_nodes(".", ROOM_PROPS)
    with open(os.path.join(ROOT, "scenes/onboarding/registration_room.tscn"), "w") as f:
        f.write(header(f'[node name="RegistrationRoom" type="Node2D"]\nscript = ExtResource("{rs}")', nodes))

    # ---- criador de personagem ----------------------------------------------------------------
    _ext.clear(); _shapes.clear()
    cs = ext("Script", "res://scripts/onboarding/character_creator.gd")
    with open(os.path.join(ROOT, "scenes/onboarding/character_creator.tscn"), "w") as f:
        f.write(header(f'[node name="CharacterCreator" type="Control"]\nscript = ExtResource("{cs}")', []))

    # ---- área ------------------------------------------------------------------------------------
    _ext.clear(); _shapes.clear()
    lvl = ext("Script", "res://scripts/world/level_base.gd")
    floor_s = ext("Script", "res://scripts/world/sandbox_floor.gd")
    tset = ext("TileSet", "res://assets/tilesets/campus.tres")
    npc_s = ext("Script", "res://scripts/world/npc.gd")
    ts_s = ext("Script", "res://scripts/onboarding/turnstile.gd")
    seq_s = ext("Script", "res://scripts/onboarding/registration_sequence.gd")
    trans_s = ext("Script", "res://scripts/world/area_transition.gd")
    room_p = ext("PackedScene", "res://scenes/onboarding/registration_room.tscn")
    cre_p = ext("PackedScene", "res://scenes/onboarding/character_creator.tscn")
    nodes = [f'[node name="Floor" type="TileMapLayer" parent="."]\nz_index = -10\ntile_set = ExtResource("{tset}")\nscript = ExtResource("{floor_s}")\nlayout_path = "res://data/onboarding_layout.json"\n',
             '[node name="Decals" type="Node2D" parent="."]\nz_index = -5\n']
    for n, rel, x, y in DECALS:
        nodes.append(sprite("Decals", n, rel, f"position = Vector2({x}, {y})\n"))
    nodes.append('[node name="Bounds" type="StaticBody2D" parent="."]\ncollision_layer = 1\n')
    for nm, pos, w, h in [("Top", (320, -8), 700, 16), ("Bottom", (320, 368), 700, 16), ("Left", (-8, 180), 16, 400), ("Right", (648, 180), 16, 400)]:
        nodes.append(f'[node name="{nm}" type="CollisionShape2D" parent="Bounds"]\nposition = Vector2({pos[0]}, {pos[1]})\nshape = SubResource("{shape(w, h)}")\n')
    nodes.append('[node name="Entities" type="Node2D" parent="."]\ny_sort_enabled = true\n')
    nodes += prop_nodes("Entities", AREA_PROPS)
    n, x, y = DOORMAN
    nodes.append(f'[node name="{n}" type="Area2D" parent="Entities" groups=["onb_doorman"]]\nposition = Vector2({x}, {y})\nscript = ExtResource("{npc_s}")\ncharacter_id = "porteiro"\ndialogue_id = "porteiro_cadastro"\n')
    nodes.append(f'[node name="CollisionShape2D" type="CollisionShape2D" parent="Entities/{n}"]\nposition = Vector2(0, -8)\nshape = SubResource("{shape(24, 28)}")\n')
    for n, x, y in TURNSTILES:
        nodes.append(f'[node name="{n}" type="Area2D" parent="Entities" groups=["onb_turnstile"]]\nposition = Vector2({x}, {y})\nscript = ExtResource("{ts_s}")\n')
        nodes.append(f'[node name="CollisionShape2D" type="CollisionShape2D" parent="Entities/{n}"]\nposition = Vector2(0, -10)\nshape = SubResource("{shape(34, 24)}")\n')
        nodes.append(f'[node name="Frame" type="StaticBody2D" parent="Entities/{n}"]\ncollision_layer = 1\n')
        nodes.append(f'[node name="Housing" type="CollisionShape2D" parent="Entities/{n}/Frame"]\nposition = Vector2(-11.5, -17)\nshape = SubResource("{shape(9, 28)}")\n')
        nodes.append(f'[node name="Post" type="CollisionShape2D" parent="Entities/{n}/Frame"]\nposition = Vector2(14, -13)\nshape = SubResource("{shape(4, 20)}")\n')
        nodes.append(f'[node name="Blocker" type="StaticBody2D" parent="Entities/{n}"]\ncollision_layer = 1\n')
        nodes.append(f'[node name="CollisionShape2D" type="CollisionShape2D" parent="Entities/{n}/Blocker"]\nposition = Vector2(3, -16)\nshape = SubResource("{shape(18, 6)}")\n')
    nodes.append(f'[node name="Room" parent="Entities" instance=ExtResource("{room_p}")]\n')
    gx, gy, gw, gh = GOAL
    nodes.append(f'[node name="AccessGoal" type="Area2D" parent="." groups=["onb_goal"]]\nposition = Vector2({gx}, {gy})\ncollision_layer = 0\ncollision_mask = 2\n')
    nodes.append(f'[node name="CollisionShape2D" type="CollisionShape2D" parent="AccessGoal"]\nshape = SubResource("{shape(gw, gh)}")\n')
    nodes.append(f'[node name="Sequence" type="Node" parent="."]\nscript = ExtResource("{seq_s}")\ncreator_path = NodePath("../CreatorLayer/CharacterCreator")\n')
    nodes.append('[node name="CreatorLayer" type="CanvasLayer" parent="."]\nlayer = 11\n')
    nodes.append(f'[node name="CharacterCreator" parent="CreatorLayer" instance=ExtResource("{cre_p}")]\n')
    ex, ey, ew, eh = EXIT
    nodes.append(f'[node name="SaidaPortaria" type="Area2D" parent="."]\nposition = Vector2({ex}, {ey})\nscript = ExtResource("{trans_s}")\ntarget_level = "{EXIT_TARGET[0]}"\ntarget_position = Vector2({EXIT_TARGET[1]}, {EXIT_TARGET[2]})\n')
    nodes.append(f'[node name="CollisionShape2D" type="CollisionShape2D" parent="SaidaPortaria"]\nshape = SubResource("{shape(ew, eh)}")\n')
    nodes.append(f'[node name="PlayerSpawn" type="Marker2D" parent="."]\nposition = Vector2({SPAWN[0]}, {SPAWN[1]})\n')
    with open(os.path.join(ROOT, "scenes/onboarding/registration_area.tscn"), "w") as f:
        f.write(header(f'[node name="RegistrationArea" type="Node2D"]\nscript = ExtResource("{lvl}")\nlevel_id = "registration_area"\nuse_camera_limits = true\ncamera_limits = Rect2i(0, 0, 640, 360)', nodes))


def preview():
    tiles = Image.open(os.path.join(ROOT, "assets/tilesets/campus.png")).convert("RGBA")
    names = json.load(open(os.path.join(ROOT, "assets/tilesets/campus_tiles.json")))["names"]
    img = Image.new("RGBA", (640, 360), (18, 20, 33, 255))
    for y, r in enumerate(layout()):
        for x, ch in enumerate(r):
            i = names.index(LEGEND[ch])
            img.alpha_composite(tiles.crop(((i % 8) * 16, (i // 8) * 16, (i % 8) * 16 + 16, (i // 8) * 16 + 16)), (x * 16, y * 16))
    def load(rel):
        return Image.open(os.path.join(ROOT, f"assets/{rel}.png")).convert("RGBA")
    for n, rel, x, y in DECALS:
        im = load(rel); img.alpha_composite(im, (x - im.width // 2, y - im.height))
    ents = [(y, load(rel), x, y) for n, rel, x, y, _ in AREA_PROPS + ROOM_PROPS]
    ts_img = load("onboarding/catraca_estados")
    for n, x, y in TURNSTILES:
        ents.append((y, ts_img.crop((0, 0, 32, 40)), x, y))
    sh = load("characters/shadow")
    for rel, x, y in (("characters/porteiro", DOORMAN[1], DOORMAN[2]), ("characters/player", SPAWN[0], SPAWN[1])):
        sp = load(rel).crop((0, 0, 16, 24)); comp = Image.new("RGBA", (16, 30), (0, 0, 0, 0)); comp.alpha_composite(sh, (0, 24)); comp.alpha_composite(sp, (0, 0))
        ents.append((y, comp, x, y + 3))
    for y, im, x, fy in sorted(ents, key=lambda e: e[0]):
        img.alpha_composite(im, (int(x - im.width // 2), int(fy - im.height)))
    return img


if __name__ == "__main__":
    build()
    preview().save(os.path.join(ROOT, "docs/onboarding_preview.png"))
    print("área de cadastro gerada")
