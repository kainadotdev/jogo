"""Minigame de atletismo: tileset da pista, props esportivos, sprite do corredor, textos grandes
(contagem, chegada), barras e medalhas, e o portal de entrada para o mapa principal."""
import json
import os
from PIL import Image
from common import Cv, P, hx, shade, mix, speckle, save, outline, draw_text3x5, text_width, INK, ROOT
import characters as ch

TRACK = hx("#c4553f")
TRACK_HI = hx("#d96a52")
TRACK_LO = hx("#a94433")
LINE = P["white"]

NAMES = ["track_a", "track_b", "line_b", "line_t", "curb_out", "curb_in", "curb_tick", "start_line", "start_line_b",
         "finish_a", "finish_b", "grass_in", "concrete", "fence_athl", "ad_ifrn", "ad_cnat", "ad_green", "stand_back"]
COLS = 8


def base(c):
    t = Cv(16, 16); t.rect(0, 0, 15, 15, c); return t


def track(seed):
    t = base(TRACK)
    speckle(t, (0, 0, 15, 15), [TRACK_HI, TRACK_LO], 0.12, seed)
    speckle(t, (0, 0, 15, 15), [hx("#e07c62")], 0.02, seed + 1)
    return t


def with_line(t, where):
    if where == "b":
        t.rect(0, 13, 15, 14, LINE); t.hline(0, 15, 15, TRACK_LO)
    elif where == "t":
        t.rect(0, 1, 15, 2, LINE)
    return t


def curb_out():
    t = track(3)
    t.rect(0, 0, 15, 5, P["mist"]); t.hline(0, 15, 0, P["white"]); t.hline(0, 15, 5, P["silver"]); t.hline(0, 15, 6, TRACK_LO)
    return t


def curb_in(tick=False):
    t = base(P["g2"])
    speckle(t, (0, 0, 15, 15), [P["g3"], P["g1"]], 0.1, 5)
    t.rect(0, 0, 15, 5, P["mist"]); t.hline(0, 15, 0, P["white"]); t.hline(0, 15, 5, P["silver"])
    if tick:
        t.rect(7, 0, 8, 5, P["red"])
    return t


def start_line(lane_b=False):
    t = track(7)
    if lane_b:
        with_line(t, "b")
    t.rect(6, 0, 8, 15, LINE); t.vline(6, 0, 15, P["mist"])
    return t


def finish(odd):
    t = Cv(16, 16)
    for y in range(2):
        for x in range(2):
            t.rect(x * 8, y * 8, x * 8 + 7, y * 8 + 7, P["white"] if (x + y + odd) % 2 == 0 else P["ink"])
    return t


def grass_in():
    t = base(P["g2"])
    speckle(t, (0, 0, 15, 15), [P["g3"]], 0.1, 21); speckle(t, (0, 0, 15, 15), [P["g1"]], 0.07, 22)
    for (x, y) in ((3, 4), (10, 9), (6, 13), (13, 2)):
        t.pt(x, y, P["g1"]); t.pt(x, y - 1, P["g3"])
    return t


def concrete():
    t = base(P["walk"])
    speckle(t, (0, 0, 15, 15), [shade(P["walk"], 1.06), P["walk2"]], 0.08, 31)
    t.hline(0, 15, 15, P["walk2"]); t.vline(15, 0, 15, P["walk2"])
    return t


def fence_athl():
    t = base(P["walk"])
    t.rect(0, 12, 15, 15, P["walk2"])
    t.rect(0, 4, 15, 5, P["g1"]); t.hline(0, 15, 4, P["g3"]); t.rect(0, 9, 15, 10, P["g1"]); t.hline(0, 15, 9, P["g3"])
    for x in (0, 7, 15):
        t.rect(x, 2, x + (1 if x < 15 else 0), 13, P["slate"])
    return t


def ad(text, bg, fg):
    t = base(bg)
    t.hline(0, 15, 0, shade(bg, 1.3)); t.hline(0, 15, 15, shade(bg, 0.7)); t.hline(0, 15, 1, shade(bg, 1.15))
    if text:
        draw_text3x5(t, 0, 5, text, fg)
    else:
        for x in range(-4, 16, 6):
            t.line(x, 15, x + 8, 0, shade(bg, 1.25))
    return t


def stand_back():
    t = base(P["navy"])
    speckle(t, (0, 0, 15, 15), [P["slate"], P["deep"]], 0.1, 41)
    t.hline(0, 15, 15, P["slate"])
    return t


MAKERS = {"track_a": lambda: track(1), "track_b": lambda: track(2), "line_b": lambda: with_line(track(3), "b"),
          "line_t": lambda: with_line(track(4), "t"), "curb_out": curb_out, "curb_in": curb_in,
          "curb_tick": lambda: curb_in(True), "start_line": start_line, "start_line_b": lambda: start_line(True),
          "finish_a": lambda: finish(0), "finish_b": lambda: finish(1), "grass_in": grass_in, "concrete": concrete,
          "fence_athl": fence_athl, "ad_ifrn": lambda: ad("IFRN", P["g1"], P["white"]),
          "ad_cnat": lambda: ad("CNAT", P["blue2"], P["white"]), "ad_green": lambda: ad("", P["g2"], P["white"]),
          "stand_back": stand_back}


def build_tiles():
    rows = (len(NAMES) + COLS - 1) // COLS
    atlas = Cv(COLS * 16, rows * 16)
    for i, n in enumerate(NAMES):
        atlas.paste(MAKERS[n]().img, (i % COLS) * 16, (i // COLS) * 16)
    save(atlas.img, "assets/athletics/athletics.png")
    with open(os.path.join(ROOT, "assets/athletics/athletics_tiles.json"), "w") as f:
        json.dump({"columns": COLS, "names": NAMES, "solid": []}, f, indent=1)
    return atlas.img


# ---------------------------------------------------------------- props
def shadow_wrap(c, w=None):
    c.outline()
    out = Cv(c.w, c.h)
    w = w or int(c.w * 0.85); x0 = (c.w - w) // 2
    out.ell(x0, c.h - 4, x0 + w, c.h - 1, (0, 0, 0, 50))
    out.paste(c, 0, 0)
    return out.img


def arquibancada():
    c = Cv(116, 60)
    # estrutura em degraus de concreto
    for i in range(4):
        y = 10 + i * 12
        c.rect(2, y, 113, y + 11, P["walk"] if i % 2 == 0 else P["mist"])
        c.hline(2, 113, y, P["white"]); c.hline(2, 113, y + 11, P["walk2"])
    # assentos coloridos
    cols = [P["g2"], P["blue"], P["g2"], P["yellow"]]
    for i in range(4):
        y = 14 + i * 12
        for x in range(6, 110, 8):
            c.rect(x, y + 3, x + 5, y + 6, cols[(x // 8 + i) % 4]); c.hline(x, x + 5, y + 3, shade(cols[(x // 8 + i) % 4], 1.25))
    # torcida (pessoas)
    skin = [hx("#f6d9bd"), hx("#c58f66"), hx("#7b4b34"), hx("#b97b53")]
    shirts = [P["red"], P["g3"], P["blue"], P["yellow"], P["white"], P["pink"], P["orange"], P["purple"]]
    import random
    rng = random.Random(8)
    for i in range(4):
        y = 14 + i * 12
        for x in range(8, 108, 8):
            if rng.random() < 0.55:
                c.rect(x + 1, y - 1, x + 4, y + 2, rng.choice(shirts))
                c.rect(x + 1, y - 4, x + 4, y - 2, rng.choice(skin))
                c.hline(x + 1, x + 4, y - 4, rng.choice([P["wood3"], P["ink"], P["wood2"]]))
    # cobertura
    c.rect(0, 2, 115, 8, P["g1"]); c.hline(0, 115, 2, P["g3"]); c.hline(0, 115, 8, P["g0"])
    for x in (3, 56, 108):
        c.rect(x, 8, x + 2, 12, P["slate"])
    return shadow_wrap(c, 108)


def placar():
    c = Cv(68, 50)
    c.rect(8, 36, 10, 47, P["slate"]); c.rect(57, 36, 59, 47, P["slate"])
    c.rect(1, 2, 66, 36, P["ink"]); c.rect(3, 4, 64, 34, P["navy"]); c.frame(3, 4, 64, 34, P["g3"])
    c.text(16, 7, "ATLETISMO", P["lime"])
    c.hline(6, 61, 15, P["slate"])
    c.text(8, 19, "100M", P["white"])
    for x, col in ((30, P["red"]), (34, P["red"]), (38, P["red"])):
        c.rect(x, 18, x + 2, 24, col)
    c.text(46, 19, "BOA SORTE", P["yellow"]) if False else None
    c.text(8, 27, "BOA SORTE", P["yellow"])
    return shadow_wrap(c, 56)


def bloco_largada():
    c = Cv(16, 12)
    c.poly([(1, 10), (13, 10), (11, 3), (5, 3)], P["slate"]); c.rect(2, 9, 13, 10, P["ink"])
    c.rect(5, 2, 9, 4, P["yellow"]); c.hline(3, 12, 7, P["gray"])
    return c.outline().img


def barreira():
    c = Cv(32, 20)
    c.rect(3, 4, 5, 17, P["silver"]); c.rect(26, 4, 28, 17, P["silver"]); c.rect(2, 16, 6, 18, P["slate"]); c.rect(25, 16, 29, 18, P["slate"])
    c.rect(3, 3, 28, 8, P["white"]); c.rect(3, 3, 28, 4, P["mist"])
    for x in range(5, 27, 6):
        c.rect(x, 4, x + 2, 7, P["red"])
    return shadow_wrap(c, 28)


def colchao_salto():
    c = Cv(52, 28)
    c.rect(2, 8, 49, 24, P["blue2"]); c.rect(2, 4, 49, 12, P["blue"]); c.hline(2, 49, 4, hx("#6f93d8"))
    c.rect(4, 12, 47, 14, P["blue2"])
    c.frame(2, 4, 49, 24, P["deep"])
    c.rect(22, 5, 29, 8, P["white"]) if False else None
    c.text(6, 17, "IFRN", P["white"])
    return shadow_wrap(c, 48)


def caixa_areia():
    c = Cv(68, 30)
    c.rect(2, 4, 65, 26, P["wood"]); c.rect(4, 6, 63, 24, hx("#e8d4a0"))
    speckle(c, (4, 6, 63, 24), [hx("#d6bd80"), hx("#f4e6b8")], 0.2, 12)
    c.rect(2, 4, 65, 6, shade(P["wood"], 1.2)); c.hline(4, 63, 24, hx("#bfa468"))
    for x in (10, 20, 30):
        c.line(x, 10, x + 14, 10, hx("#c9b078"))
    return shadow_wrap(c, 62)


def portal_atletismo():
    c = Cv(72, 72)
    for x in (6, 58):
        c.rect(x, 12, x + 7, 66, P["mist"]); c.vline(x, 12, 66, P["white"]); c.vline(x + 7, 12, 66, P["silver"])
        c.rect(x - 2, 8, x + 9, 13, P["walk2"]); c.hline(x - 2, x + 9, 8, P["white"])
        c.rect(x - 2, 62, x + 9, 66, P["silver"])
    c.rect(4, 6, 67, 16, P["g1"]); c.hline(4, 67, 6, P["g3"]); c.hline(4, 67, 16, P["g0"])
    c.rect(14, 18, 57, 32, P["navy"]); c.frame(14, 18, 57, 32, P["g3"]); c.frame(15, 19, 56, 31, P["g1"])
    c.text(20, 21, "ATLETISMO", P["white"])
    c.text(20, 27, "PISTA 100M", P["yellow"]) if False else None
    c.rect(20, 26, 50, 28, P["red"])
    for x in range(20, 51, 4):
        c.vline(x, 26, 28, P["white"])
    # pista visível ao fundo
    c.rect(14, 40, 57, 66, hx("#c4553f"))
    for y in (47, 54, 61):
        c.hline(14, 57, y, P["white"])
    c.vline(35, 40, 66, P["white"]) if False else None
    for yy in range(40, 66, 4):
        c.rect(14, yy, 57, yy, hx("#d96a52"))
    c.rect(26, 40, 29, 66, P["white"])
    for i in range(0, 26, 4):
        c.rect(26, 40 + i, 27, 41 + i, P["ink"]); c.rect(28, 42 + i, 29, 43 + i, P["ink"])
    return shadow_wrap(c, 66)


def build_props():
    out = {"arquibancada": arquibancada(), "placar": placar(), "bloco_largada": bloco_largada(), "barreira": barreira(),
           "colchao_salto": colchao_salto(), "caixa_areia": caixa_areia()}
    for n, im in out.items():
        save(im, f"assets/athletics/{n}.png")
    pt = portal_atletismo()
    save(pt, "assets/props/portal_atletismo.png")
    out["portal_atletismo"] = pt
    return out


# ---------------------------------------------------------------- corredor
def runner_sheet(spec):
    """5 frames 16x24 voltados para a DIREITA: 0 agachado (largada), 1-4 ciclo de corrida."""
    skin, sk2 = hx(spec["skin"]), shade(hx(spec["skin"]), 0.82)
    hair, eyes = hx(spec["hair"]), hx(spec["eyes"])
    outer, inner = hx(spec["outer"]), hx(spec["inner"])
    pants, shoes = hx(spec["pants"]), hx(spec["shoes"])
    sheet = Image.new("RGBA", (80, 24), (0, 0, 0, 0))
    frames = []
    # --- agachado (esquerda -> espelha)
    c = Cv(16, 24)
    c.rect(4, 13, 9, 18, skin); c.rect(4, 13, 9, 14, hair); c.rect(4, 13, 5, 16, hair); c.pt(8, 16, eyes)
    c.rect(6, 17, 12, 21, outer)
    c.rect(2, 18, 4, 22, outer); c.rect(2, 22, 4, 22, skin)
    c.rect(9, 20, 14, 22, pants); c.rect(13, 20, 15, 22, shoes); c.rect(7, 21, 9, 22, pants)
    frames.append(c.outline().img.transpose(Image.FLIP_LEFT_RIGHT))
    # --- ciclo de corrida (esquerda -> espelha). Parâmetros por fase.
    phases = [
        dict(front=(3, 18, 5, 21, 1), back=(10, 17, 12, 20, 1), arm_f=(3, 11, 5, 13), arm_b=(10, 13, 12, 16)),
        dict(front=(6, 18, 8, 21, 0), back=(7, 18, 9, 20, 0), arm_f=(5, 12, 7, 15), arm_b=(8, 12, 10, 15)),
        dict(front=(10, 18, 12, 21, 0), back=(3, 17, 5, 20, 0), arm_f=(10, 11, 12, 13), arm_b=(3, 13, 5, 16)),
        dict(front=(6, 18, 8, 20, 0), back=(7, 18, 9, 21, 0), arm_f=(8, 12, 10, 15), arm_b=(5, 12, 7, 15)),
    ]
    for ph in phases:
        c = Cv(16, 24)
        bx0, by0, bx1, by1, _ = ph["back"]
        c.rect(bx0, by0, bx1, by1, shade(pants, 0.85)); c.rect(bx0, by1 + 1, bx1 + 1, by1 + 1, shade(shoes, 0.85))
        ab = ph["arm_b"]; c.rect(ab[0], ab[1], ab[2], ab[3], shade(outer, 0.8))
        c.rect(5, 10, 10, 17, outer)
        if "jacket_open" in spec["acc"]:
            c.rect(5, 10, 5, 17, inner)
        fx0, fy0, fx1, fy1, _ = ph["front"]
        c.rect(fx0, fy0, fx1, fy1, pants); c.rect(fx0, fy1 + 1, fx1 + 1, fy1 + 1, shoes)
        af = ph["arm_f"]; c.rect(af[0], af[1], af[2], af[3], shade(outer, 0.95)); c.pt(af[0], af[3] + 1, skin)
        c.rect(3, 3, 9, 9, skin); c.rect(3, 9, 9, 9, sk2); c.pt(4, 7, eyes)
        c.rect(3, 2, 10, 4, hair); c.rect(8, 5, 10, 8, hair)
        frames.append(c.outline().img.transpose(Image.FLIP_LEFT_RIGHT))
    for i, f in enumerate(frames):
        sheet.paste(f, (i * 16, 0))
    return sheet


# ---------------------------------------------------------------- UI do minigame
def big_text(text, scale, fg, shadow):
    w = text_width(text, scale) + 4
    h = 5 * scale + 4
    base_ = Cv(w, h)
    draw_text3x5(base_, 2, 2, text, fg, scale)
    mask = base_.img.split()[3]
    out = Cv(w + 6, h + 6)
    sh = Image.new("RGBA", (w, h), (0, 0, 0, 0)); sh.paste(Image.new("RGBA", (w, h), shadow), (0, 0), mask)
    out.img.alpha_composite(sh, (4, 5)); out.img.alpha_composite(base_.img, (1, 1))
    hl = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    out.outline(); out.outline()
    return out.img


def medal(kind):
    cols = {"ouro": (hx("#f4d04d"), hx("#c8a030")), "prata": (hx("#cdd3df"), hx("#8a93a8")), "bronze": (hx("#d9904f"), hx("#a8622f"))}[kind]
    c = Cv(16, 16)
    c.rect(4, 0, 6, 5, P["red"]); c.rect(9, 0, 11, 5, P["blue"])
    c.ell(2, 4, 13, 15, cols[1]); c.ell(3, 5, 12, 14, cols[0])
    c.rect(7, 7, 8, 12, cols[1]); c.pt(6, 8, cols[1]); c.pt(5, 6, shade(cols[0], 1.3)); c.pt(6, 6, shade(cols[0], 1.3))
    return c.outline().img


def bars():
    under = Cv(164, 12)
    under.rect(0, 0, 163, 11, INK); under.rect(1, 1, 162, 10, hx("#5b6fa0")); under.rect(2, 2, 161, 9, hx("#141726"))
    for x in (0, 163):
        under.px[x, 0] = (0, 0, 0, 0); under.px[x, 11] = (0, 0, 0, 0)
    fill = Cv(160, 8)
    for x in range(160):
        fill.vline(x, 0, 7, mix(P["g3"], P["lime"], x / 160))
    fill.hline(0, 159, 0, hx("#e8ffc0")); fill.hline(0, 159, 7, P["g2"])
    su = Cv(104, 12)
    su.rect(0, 0, 103, 11, INK); su.rect(1, 1, 102, 10, hx("#5b6fa0")); su.rect(2, 2, 101, 9, hx("#141726"))
    sf = Cv(100, 8)
    for x in range(100):
        col = mix(P["yellow"], P["red"], max(0, (x - 55) / 45)) if x > 55 else mix(P["g3"], P["yellow"], x / 55)
        if x % 10 == 9:
            continue
        sf.vline(x, 0, 7, col)
    sf.hline(0, 99, 0, hx("#fff6c0"))
    return under.img, fill.img, su.img, sf.img


def marker():
    c = Cv(12, 12)
    c.rect(3, 1, 8, 6, hx("#f2d1a8")); c.rect(3, 1, 8, 2, hx("#5a3a28")); c.pt(7, 4, INK); c.rect(3, 7, 8, 10, P["blue"])
    return c.outline().img


def stopwatch():
    c = Cv(12, 12)
    c.ell(1, 2, 10, 11, P["white"], P["slate"]); c.rect(4, 0, 7, 1, P["silver"]); c.line(5, 7, 5, 4, INK); c.line(5, 7, 7, 7, P["red"])
    return c.outline().img


def keycap_space():
    label = "ESPACO"
    w = 4 * len(label) - 1 + 10
    c = Cv(w, 15)
    c.rect(0, 0, w - 1, 14, INK); c.rect(1, 1, w - 2, 13, hx("#8a93ad")); c.rect(2, 2, w - 3, 11, hx("#e6e9f2"))
    c.hline(2, w - 3, 2, P["white"]); c.rect(1, 12, w - 2, 13, hx("#69728c"))
    draw_text3x5(c, (w - (4 * len(label) - 1)) // 2, 4, label, INK)
    for (x, y) in ((0, 0), (w - 1, 0), (0, 14), (w - 1, 14)):
        c.px[x, y] = (0, 0, 0, 0)
    return c.img


def build_ui():
    out = {}
    for d in "321":
        out["count_" + d] = big_text(d, 9, P["yellow"], P["orange"])
    out["count_go"] = big_text("VAI!", 8, P["lime"], P["g1"])
    out["banner_chegada"] = big_text("CHEGADA!", 5, P["white"], P["red"])
    for k in ("ouro", "prata", "bronze"):
        out["medal_" + k] = medal(k)
    out["bar_under"], out["bar_fill"], out["speed_under"], out["speed_fill"] = bars()
    out["marker"] = marker()
    out["stopwatch"] = stopwatch()
    for n, im in out.items():
        save(im, f"assets/athletics/{n}.png")
    ks = keycap_space(); save(ks, "assets/ui/keys/key_space.png"); out["key_space"] = ks
    return out


def build_all():
    tl = build_tiles()
    pr = build_props()
    rn = runner_sheet(ch.SPECS["player"]); save(rn, "assets/athletics/runner_player.png")
    ui = build_ui()
    return tl, pr, rn, ui
