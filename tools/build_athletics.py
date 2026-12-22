#!/usr/bin/env python3
"""Gera o mapa do minigame de atletismo (independente do mapa principal):
data/athletics_track.json, scenes/maps/athletics/athletics_minigame.tscn, scenes/ui/athletics/race_ui.tscn
e docs/athletics_preview.png. Mesmo padrão do build_sandbox.py (origem dos objetos = pés, y-sort)."""
import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "art"))
from PIL import Image  # noqa: E402
from common import ROOT  # noqa: E402

COLS, ROWS = 96, 23
START_COL, FINISH_COLS = 6, (86, 87)
LEGEND = {"a": "track_a", "u": "track_b", "b": "line_b", "S": "start_line", "B": "start_line_b", "f": "finish_a",
          "F": "finish_b", "o": "curb_out", "i": "curb_in", "t": "curb_tick", "g": "grass_in", "c": "concrete",
          "x": "fence_athl", "A": "ad_ifrn", "N": "ad_cnat", "G": "ad_green", "k": "stand_back"}


def rows():
    g = [["c"] * COLS for _ in range(ROWS)]
    for x in range(COLS):
        g[0][x] = g[1][x] = "k"
        g[2][x] = "ANG"[x % 3]
        g[6][x] = "x"; g[7][x] = "o"; g[14][x] = "i"; g[19][x] = "x"
        for y in range(15, 19):
            g[y][x] = "g"
        for y in range(8, 14):
            g[y][x] = "u" if (x * 3 + y) % 7 == 0 else "a"
        g[9][x] = "b"; g[11][x] = "b"
    for k in range(11):
        g[14][START_COL + 8 * k] = "t"
    for y in range(8, 14):
        g[y][START_COL] = "B" if y in (9, 11) else "S"
        for i, x in enumerate(FINISH_COLS):
            g[y][x] = "f" if (y + i) % 2 == 0 else "F"
    return ["".join(r) for r in g]


# nome, textura, x, y (pés)
PROPS = [(f"Arquibancada{i}", "arquibancada", 150 + i * 250, 96) for i in range(6)] + [
    ("Placar", "placar", 1470, 100),
    ("BlocoRaia1", "bloco_largada", 92, 152), ("BlocoRaia2", "bloco_largada", 92, 184), ("BlocoRaia3", "bloco_largada", 92, 216),
    ("ColchaoSalto", "colchao_salto", 420, 298), ("CaixaAreia", "caixa_areia", 820, 302),
    ("Barreira1", "barreira", 1010, 292), ("Barreira2", "barreira", 1070, 292), ("Barreira3", "barreira", 1130, 292),
    ("Cone1", "cone", 560, 276), ("Cone2", "cone", 600, 276), ("Cone3", "cone", 1260, 276),
    ("Palmeira1", "palmeira", 60, 362), ("Palmeira2", "palmeira", 1480, 362), ("Arvore1", "arvore", 700, 366),
    ("Banco1", "banco", 300, 342), ("Banco2", "banco", 960, 342), ("Bebedouro", "bebedouro", 220, 344),
    ("Poste1", "poste", 520, 344), ("Poste2", "poste", 1200, 344),
]
MAIN_PROPS = {"cone", "palmeira", "arvore", "banco", "bebedouro", "poste"}  # reaproveitados de assets/props


def tex_path(name):
    return f"assets/props/{name}.png" if name in MAIN_PROPS else f"assets/athletics/{name}.png"


def tex_size(name):
    with Image.open(os.path.join(ROOT, tex_path(name))) as im:
        return im.size


def build():
    r = rows()
    with open(os.path.join(ROOT, "data/athletics_track.json"), "w") as f:
        json.dump({"legend": LEGEND, "rows": r}, f, indent=0)
    ext = {}

    def eid(kind, path):
        ext.setdefault((kind, path), len(ext) + 1)
        return ext[(kind, path)]

    ctrl = eid("Script", "res://scripts/minigames/athletics/race_controller.gd")
    floor_s = eid("Script", "res://scripts/minigames/athletics/track_floor.gd")
    tset = eid("TileSet", "res://assets/athletics/athletics.tres")
    ui = eid("PackedScene", "res://scenes/ui/athletics/race_ui.tscn")
    nodes = [f'[node name="Track" type="TileMapLayer" parent="."]\nz_index = -10\ntile_set = ExtResource("{tset}")\nscript = ExtResource("{floor_s}")\n',
             '[node name="Props" type="Node2D" parent="."]\ny_sort_enabled = true\n']
    for n, t, x, y in PROPS:
        w, h = tex_size(t)
        i = eid("Texture2D", "res://" + tex_path(t))
        nodes.append(f'[node name="{n}" type="Sprite2D" parent="Props"]\nposition = Vector2({x}, {y})\ncentered = false\noffset = Vector2({-w // 2}, {-h})\ntexture = ExtResource("{i}")\n')
    nodes.append('[node name="Runner" type="Node2D" parent="Props"]\nposition = Vector2(100, 184)\n')
    nodes.append('[node name="Shadow" type="Sprite2D" parent="Props/Runner"]\nposition = Vector2(0, -2)\n')
    nodes.append('[node name="Sprite" type="Sprite2D" parent="Props/Runner"]\nposition = Vector2(0, -12)\n')
    nodes.append(f'[node name="Camera2D" type="Camera2D" parent="."]\nposition = Vector2(220, 184)\nzoom = Vector2(1.5, 1.5)\nlimit_left = 0\nlimit_top = 0\nlimit_right = {COLS * 16}\nlimit_bottom = {ROWS * 16}\n')
    nodes.append('[node name="UI" type="CanvasLayer" parent="."]\nlayer = 10\n')
    nodes.append(f'[node name="RaceUI" parent="UI" instance=ExtResource("{ui}")]\n')
    head = f'[gd_scene load_steps={len(ext) + 1} format=3]\n\n'
    for (kind, path), i in sorted(ext.items(), key=lambda kv: kv[1]):
        head += f'[ext_resource type="{kind}" path="{path}" id="{i}"]\n'
    head += f'\n[node name="AthleticsMinigame" type="Node2D"]\nscript = ExtResource("{ctrl}")\n\n'
    os.makedirs(os.path.join(ROOT, "scenes/maps/athletics"), exist_ok=True)
    with open(os.path.join(ROOT, "scenes/maps/athletics/athletics_minigame.tscn"), "w") as f:
        f.write(head + "\n".join(nodes))
    os.makedirs(os.path.join(ROOT, "scenes/ui/athletics"), exist_ok=True)
    with open(os.path.join(ROOT, "scenes/ui/athletics/race_ui.tscn"), "w") as f:
        f.write('[gd_scene load_steps=2 format=3]\n\n[ext_resource type="Script" path="res://scripts/minigames/athletics/race_ui.gd" id="1"]\n\n[node name="RaceUI" type="Control"]\nscript = ExtResource("1")\n')


def preview():
    tiles = Image.open(os.path.join(ROOT, "assets/athletics/athletics.png")).convert("RGBA")
    names = json.load(open(os.path.join(ROOT, "assets/athletics/athletics_tiles.json")))["names"]
    img = Image.new("RGBA", (COLS * 16, ROWS * 16), (0, 0, 0, 255))
    for y, row in enumerate(rows()):
        for x, ch in enumerate(row):
            i = names.index(LEGEND[ch])
            img.alpha_composite(tiles.crop(((i % 8) * 16, (i // 8) * 16, (i % 8) * 16 + 16, (i // 8) * 16 + 16)), (x * 16, y * 16))
    ents = []
    for n, t, x, y in PROPS:
        ents.append((y, Image.open(os.path.join(ROOT, tex_path(t))).convert("RGBA"), x, y))
    runner = Image.open(os.path.join(ROOT, "assets/athletics/runner_player.png")).convert("RGBA").crop((16 * 2, 0, 16 * 3, 24))
    shadow = Image.open(os.path.join(ROOT, "assets/characters/shadow.png")).convert("RGBA")
    ents.append((184, shadow, 100, 186))
    ents.append((184.5, runner, 100, 184))
    for y, im, x, fy in sorted(ents, key=lambda e: e[0]):
        img.alpha_composite(im, (int(x - im.width // 2), int(fy - im.height)))
    return img


if __name__ == "__main__":
    build()
    preview().save(os.path.join(ROOT, "docs/athletics_preview.png"))
    print("atletismo: pista", COLS, "x", ROWS, "tiles,", len(PROPS), "props")
