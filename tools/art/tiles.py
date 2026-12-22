"""Etapa 2 — Tileset do campus (16x16, atlas 8x4 = 128x64). Estilo: top-down 3/4, paleta mestra DVD."""
import random
from common import Cv, P, hx, shade, mix, speckle, save, INK

NAMES = ["grass_a", "grass_b", "grass_flowers", "dirt", "sidewalk", "sidewalk_cracked", "pavers", "asphalt",
         "asphalt_b", "road_dash", "curb_n", "curb_s", "floor_porcelain", "floor_checker", "floor_wood", "tactile",
         "wall_face", "wall_window", "wall_top", "wall_dark", "fence", "hedge", "flowerbed", "stairs",
         "shadow", "crosswalk", "grass_edge", "void", "wall_inner", "wall_inner_top", "carpet", "pillar"]
SOLID = ["wall_face", "wall_window", "wall_top", "wall_dark", "fence", "hedge", "flowerbed", "void",
         "wall_inner", "wall_inner_top", "pillar"]
COLS = 8


def base(c):
    t = Cv(16, 16); t.rect(0, 0, 15, 15, c); return t


def grass(seed, flowers=False):
    t = base(P["g2"])
    speckle(t, (0, 0, 15, 15), [P["g3"]], 0.10, seed)
    speckle(t, (0, 0, 15, 15), [P["g1"]], 0.07, seed + 1)
    rng = random.Random(seed + 2)
    for _ in range(4):  # tufos
        x, y = rng.randint(1, 14), rng.randint(2, 14)
        t.pt(x, y, P["g1"]); t.pt(x, y - 1, P["g3"])
    if flowers:
        for col in (P["white"], P["yellow"], P["pink"], P["white"]):
            x, y = rng.randint(1, 13), rng.randint(1, 13)
            t.pt(x, y, col); t.pt(x + 1, y, shade(col, 0.85)); t.pt(x, y + 1, P["g1"])
    return t


def dirt():
    t = base(mix(P["tan"], P["wood"], 0.55))
    speckle(t, (0, 0, 15, 15), [P["wood"], shade(P["tan"], 0.9)], 0.16, 11)
    speckle(t, (0, 0, 15, 15), [P["wood2"]], 0.04, 12)
    return t


def sidewalk(cracked=False):
    t = base(P["walk"])
    speckle(t, (0, 0, 15, 15), [shade(P["walk"], 1.06), P["walk2"]], 0.08, 21)
    t.hline(0, 15, 15, P["walk2"]); t.vline(15, 0, 15, P["walk2"])
    t.hline(0, 15, 0, shade(P["walk"], 1.1))
    if cracked:
        for (x, y) in [(3, 3), (4, 4), (5, 4), (6, 5), (7, 6), (7, 7), (8, 8), (9, 9), (10, 9), (11, 10)]:
            t.pt(x, y, shade(P["walk2"], 0.7))
        t.pt(5, 5, shade(P["walk2"], 0.8)); t.pt(8, 7, shade(P["walk2"], 0.8))
    return t


def pavers():
    t = base(P["paver"])
    for y in range(0, 16, 4):
        t.hline(0, 15, y + 3, shade(P["paver"], 0.7))
        off = 4 if (y // 4) % 2 else 0
        for x in range(off, 16, 8):
            t.vline(x, y, y + 2, shade(P["paver"], 0.7))
        t.hline(0, 15, y, shade(P["paver"], 1.1))
    speckle(t, (0, 0, 15, 15), [shade(P["paver"], 0.9), shade(P["paver"], 1.12)], 0.1, 31)
    return t


def asphalt(seed, dash=False, zebra=False):
    t = base(P["asph"])
    speckle(t, (0, 0, 15, 15), [P["asph2"]], 0.16, seed)
    speckle(t, (0, 0, 15, 15), [P["slate"]], 0.06, seed + 1)
    speckle(t, (0, 0, 15, 15), [P["gray"]], 0.015, seed + 2)
    if dash:
        t.rect(2, 7, 13, 8, P["white"]); t.hline(2, 13, 9, shade(P["white"], 0.6))
    if zebra:
        for x in (1, 5, 9, 13):
            t.rect(x, 0, x + 2, 15, P["white"]); t.vline(x + 2, 0, 15, shade(P["white"], 0.85))
    return t


def curb(north=True):
    t = Cv(16, 16)
    t.rect(0, 0, 15, 9, P["walk"]); speckle(t, (0, 0, 15, 9), [P["walk2"]], 0.07, 41)
    t.hline(0, 15, 10, P["mist"]); t.hline(0, 15, 11, P["silver"]); t.hline(0, 15, 12, P["slate"])
    t.rect(0, 13, 15, 15, P["asph"]); speckle(t, (0, 13, 15, 15), [P["asph2"]], 0.25, 42)
    if not north:
        t.img = t.img.transpose(1)  # flip vertical
        t.px = t.img.load(); t.d = None
    return t


def porcelain():
    t = base(hx("#e4e7ee"))
    speckle(t, (0, 0, 15, 15), [hx("#eceef4"), hx("#d6dae4")], 0.08, 51)
    t.hline(0, 15, 7, P["silver"]); t.vline(7, 0, 15, P["silver"]); t.hline(0, 15, 15, P["silver"]); t.vline(15, 0, 15, P["silver"])
    t.hline(0, 6, 0, P["white"]); t.hline(8, 14, 8, P["white"])
    return t


def checker():
    t = Cv(16, 16)
    for ty in range(2):
        for tx in range(2):
            t.rect(tx * 8, ty * 8, tx * 8 + 7, ty * 8 + 7, P["g4"] if (tx + ty) % 2 == 0 else P["white"])
    speckle(t, (0, 0, 15, 15), [shade(P["white"], 0.95)], 0.05, 61)
    t.hline(0, 15, 7, P["silver"]); t.hline(0, 15, 15, P["silver"]); t.vline(7, 0, 15, P["silver"]); t.vline(15, 0, 15, P["silver"])
    return t


def wood_floor():
    t = base(P["wood"])
    for y in range(0, 16, 4):
        t.hline(0, 15, y + 3, P["wood2"])
        t.hline(0, 15, y, shade(P["wood"], 1.12))
        t.vline((y * 5 + 3) % 16, y, y + 2, P["wood2"])
    speckle(t, (0, 0, 15, 15), [shade(P["wood"], 0.92)], 0.1, 71)
    return t


def tactile():
    t = sidewalk()
    for y in (2, 6, 10, 14 - 1):
        for x in (2, 6, 10, 14 - 1):
            t.rect(x, y, x + 1, y + 1, P["yellow"]); t.pt(x + 1, y + 1, P["orange"]); t.pt(x, y, hx("#fff3a8"))
    return t


def wall_face(window=False):
    t = base(P["beige"])
    t.hline(0, 15, 0, shade(P["beige"], 1.06))
    for x in (0, 8):
        t.vline(x, 1, 11, shade(P["beige"], 0.94))
    speckle(t, (0, 1, 15, 11), [shade(P["beige"], 0.96)], 0.06, 81)
    t.rect(0, 12, 15, 13, P["g2"]); t.hline(0, 15, 12, P["g3"]); t.hline(0, 15, 13, P["g1"])
    t.rect(0, 14, 15, 15, P["slate"]); t.hline(0, 15, 14, P["gray"])
    if window:
        t.rect(3, 2, 12, 10, P["white"])
        t.rect(4, 3, 11, 9, P["sky"])
        t.rect(4, 3, 11, 5, shade(P["sky"], 1.12))
        t.vline(7, 3, 9, P["white"]); t.hline(4, 11, 6, P["white"])
        t.pt(5, 4, P["white"]); t.pt(6, 4, P["white"]); t.pt(9, 7, shade(P["sky"], 1.25))
        t.hline(2, 13, 11, P["beige2"])
    return t


def wall_top():
    t = base(P["terra"])
    for y in range(0, 16, 4):
        t.hline(0, 15, y, shade(P["terra"], 1.18)); t.hline(0, 15, y + 3, P["brick"])
        for x in range((y // 4 % 2) * 4, 16, 8):
            t.vline(x, y + 1, y + 2, P["brick"])
    speckle(t, (0, 0, 15, 15), [shade(P["terra"], 0.92), shade(P["terra"], 1.08)], 0.1, 91)
    return t


def wall_dark():
    t = base(P["navy"])
    speckle(t, (0, 0, 15, 15), [P["slate"], P["deep"]], 0.1, 101)
    t.hline(0, 15, 0, P["slate"])
    return t


def fence():
    t = base(P["walk"])
    t.rect(0, 12, 15, 15, P["walk2"])
    t.rect(0, 2, 15, 3, P["ink"]); t.rect(0, 11, 15, 12, P["ink"])
    for x in range(1, 16, 3):
        t.rect(x, 3, x, 12, P["slate"]); t.pt(x, 2, P["gray"]); t.pt(x, 1, P["silver"])
    t.vline(0, 0, 13, P["ink"]); t.vline(15, 0, 13, P["ink"])
    t.hline(0, 15, 2, P["slate"])
    return t


def hedge():
    t = base(P["g1"])
    rng = random.Random(111)
    for _ in range(14):
        x, y = rng.randint(0, 13), rng.randint(0, 13)
        t.rect(x, y, x + 2, y + 1, P["g2"]); t.pt(x, y, P["g3"])
    t.hline(0, 15, 14, P["g0"]); t.hline(0, 15, 15, P["g0"])
    speckle(t, (0, 0, 15, 13), [P["g0"]], 0.06, 112)
    return t


def flowerbed():
    t = base(mix(P["wood2"], P["g1"], 0.4))
    t.frame(0, 0, 15, 15, P["walk2"]); t.frame(1, 1, 14, 14, P["walk"])
    t.rect(2, 2, 13, 13, mix(P["wood2"], P["g1"], 0.5))
    rng = random.Random(121)
    for col in (P["pink"], P["red"], P["yellow"], P["white"], P["pink"], P["orange"], P["yellow"], P["red"]):
        x, y = rng.randint(3, 11), rng.randint(3, 11)
        t.pt(x, y, col); t.pt(x + 1, y, shade(col, 0.85)); t.pt(x, y + 1, P["g2"]); t.pt(x + 1, y + 1, P["g1"])
    speckle(t, (2, 2, 13, 13), [P["g2"], P["g3"]], 0.12, 122)
    return t


def stairs():
    t = base(P["walk"])
    for i, y in enumerate(range(0, 16, 4)):
        t.rect(0, y, 15, y + 2, P["mist"] if i % 2 == 0 else P["walk"]); t.hline(0, 15, y + 3, P["walk2"])
    return t


def shadow_tile():
    t = Cv(16, 16); t.rect(0, 0, 15, 15, (0, 0, 0, 60)); return t


def grass_edge():
    t = base(P["walk"]); t.hline(0, 15, 15, P["walk2"])
    rng = random.Random(131)
    for x in range(16):
        h = 7 + rng.randint(0, 2)
        t.rect(x, 0, x, h, P["g2"]); t.pt(x, h + 1, P["g1"])
    speckle(t, (0, 0, 15, 7), [P["g3"]], 0.1, 132)
    return t


def void():
    return base(P["ink"])


def wall_inner():
    t = base(hx("#bcd2e6"))
    t.hline(0, 15, 0, hx("#d6e6f3"))
    speckle(t, (0, 1, 15, 11), [hx("#b2c9de")], 0.07, 141)
    t.rect(0, 12, 15, 15, P["slate"]); t.hline(0, 15, 12, P["gray"])
    return t


def wall_inner_top():
    t = base(P["slate"])
    t.hline(0, 15, 0, P["silver"]); t.hline(0, 15, 1, P["gray"])
    speckle(t, (0, 2, 15, 15), [P["navy"]], 0.1, 151)
    return t


def carpet():
    t = base(P["blue2"])
    for y in range(0, 16, 4):
        for x in range(0, 16, 4):
            if (x + y) // 4 % 2 == 0:
                t.rect(x, y, x + 1, y + 1, P["blue"])
    speckle(t, (0, 0, 15, 15), [P["deep"]], 0.06, 161)
    return t


def pillar():
    t = base(P["walk"])
    t.rect(3, 1, 12, 15, P["mist"]); t.vline(3, 1, 15, P["white"]); t.vline(12, 1, 15, P["silver"]); t.vline(11, 1, 15, P["walk2"])
    t.rect(2, 13, 13, 15, P["silver"]); t.rect(2, 0, 13, 1, P["silver"]); t.hline(2, 13, 0, P["white"])
    t.frame(2, 0, 13, 15, P["gray"])
    return t


MAKERS = {
    "grass_a": lambda: grass(1), "grass_b": lambda: grass(7), "grass_flowers": lambda: grass(13, True), "dirt": dirt,
    "sidewalk": sidewalk, "sidewalk_cracked": lambda: sidewalk(True), "pavers": pavers,
    "asphalt": lambda: asphalt(2), "asphalt_b": lambda: asphalt(5), "road_dash": lambda: asphalt(3, dash=True),
    "curb_n": lambda: curb(True), "curb_s": lambda: curb(False), "floor_porcelain": porcelain, "floor_checker": checker,
    "floor_wood": wood_floor, "tactile": tactile, "wall_face": wall_face, "wall_window": lambda: wall_face(True),
    "wall_top": wall_top, "wall_dark": wall_dark, "fence": fence, "hedge": hedge, "flowerbed": flowerbed, "stairs": stairs,
    "shadow": shadow_tile, "crosswalk": lambda: asphalt(4, zebra=True), "grass_edge": grass_edge, "void": void,
    "wall_inner": wall_inner, "wall_inner_top": wall_inner_top, "carpet": carpet, "pillar": pillar,
}


def build_all():
    rows = (len(NAMES) + COLS - 1) // COLS
    atlas = Cv(COLS * 16, rows * 16)
    for i, n in enumerate(NAMES):
        t = MAKERS[n]()
        atlas.paste(t.img, (i % COLS) * 16, (i // COLS) * 16)
    save(atlas.img, "assets/tilesets/campus.png")
    import json, os
    from common import ROOT
    with open(os.path.join(ROOT, "assets/tilesets/campus_tiles.json"), "w") as f:
        json.dump({"columns": COLS, "names": NAMES, "solid": SOLID}, f, indent=1)
    return atlas.img
