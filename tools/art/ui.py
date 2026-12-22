"""Etapa 5 — Interface: peças 9-slice do tema, corações, ícones de HUD, teclas, ícones de aviso,
logo, ilustração do menu, ícone do app e cursor."""
import random
from PIL import Image
from common import Cv, P, hx, shade, mix, speckle, save, INK, draw_text3x5, text_width

NAVY = hx("#232738")
NAVY_HI = hx("#2f3552")
EDGE = hx("#5b6fa0")
EDGE_LO = hx("#3a4670")


def notch(c, w, h):
    for (x, y) in ((0, 0), (w - 1, 0), (0, h - 1), (w - 1, h - 1)):
        c.px[x, y] = (0, 0, 0, 0)


def panel(w, h, fill=NAVY, edge=EDGE, hi=NAVY_HI, accent=None, double=False):
    c = Cv(w, h)
    c.rect(0, 0, w - 1, h - 1, INK)
    c.rect(1, 1, w - 2, h - 2, edge)
    c.rect(2, 2, w - 3, h - 3, fill)
    c.hline(2, w - 3, 2, hi); c.vline(2, 2, h - 3, hi)
    c.hline(2, w - 3, h - 3, shade(fill, 0.75))
    if double:
        c.frame(4, 4, w - 5, h - 5, edge_lo(edge))
    if accent:
        c.pt(3, 3, accent); c.pt(4, 3, accent); c.pt(3, 4, accent)
        c.pt(w - 4, h - 4, accent); c.pt(w - 5, h - 4, accent); c.pt(w - 4, h - 5, accent)
    notch(c, w, h)
    return c.img


def edge_lo(e):
    return shade(e, 0.7)


def button(state):
    fills = {"normal": hx("#34416e"), "hover": hx("#46589a"), "pressed": hx("#1f2744"), "disabled": hx("#2c2f3b")}
    edges = {"normal": hx("#6c80c4"), "hover": hx("#9bb0f0"), "pressed": hx("#4a5a8a"), "disabled": hx("#444858")}
    fill, edge = fills[state], edges[state]
    c = Cv(16, 16)
    c.rect(0, 0, 15, 15, INK); c.rect(1, 1, 14, 14, edge); c.rect(2, 2, 13, 13, fill)
    if state == "pressed":
        c.hline(2, 13, 2, shade(fill, 0.7)); c.vline(2, 2, 13, shade(fill, 0.8))
    elif state != "disabled":
        c.hline(2, 13, 2, shade(fill, 1.3)); c.hline(2, 13, 13, shade(fill, 0.75))
    notch(c, 16, 16)
    return c.img


def focus_ring():
    c = Cv(16, 16)
    c.frame(0, 0, 15, 15, P["yellow"]); c.frame(1, 1, 14, 14, hx("#fff3a8"))
    notch(c, 16, 16)
    return c.img


def tab(kind):
    fills = {"selected": hx("#2b3150"), "unselected": hx("#191c2c"), "hover": hx("#262c47")}
    edges = {"selected": EDGE, "unselected": EDGE_LO, "hover": hx("#7186c8")}
    c = Cv(24, 20)
    c.rect(0, 0, 23, 19, INK); c.rect(1, 1, 22, 19, edges[kind]); c.rect(2, 2, 21, 19, fills[kind])
    if kind == "selected":
        c.hline(2, 21, 2, P["g3"]); c.hline(2, 21, 3, P["g2"])
        c.rect(2, 18, 21, 19, fills[kind])
    else:
        c.hline(2, 21, 2, shade(fills[kind], 1.35))
    for (x, y) in ((0, 0), (23, 0)):
        c.px[x, y] = (0, 0, 0, 0)
    return c.img


def slot(kind):
    cols = {"normal": (hx("#181b2b"), EDGE_LO), "hover": (hx("#222741"), hx("#9bb0f0")), "selected": (hx("#2b3150"), P["yellow"])}
    fill, edge = cols[kind]
    c = Cv(20, 20)
    c.rect(0, 0, 19, 19, INK); c.rect(1, 1, 18, 18, edge); c.rect(2, 2, 17, 17, fill)
    c.hline(2, 17, 17, shade(fill, 1.3)); c.hline(2, 17, 2, shade(fill, 0.7))
    notch(c, 20, 20)
    return c.img


def inset(focus=False):
    c = Cv(16, 16)
    e = P["g3"] if focus else EDGE_LO
    c.rect(0, 0, 15, 15, INK); c.rect(1, 1, 14, 14, e); c.rect(2, 2, 13, 13, hx("#141726"))
    c.hline(2, 13, 2, hx("#0e1019"))
    notch(c, 16, 16)
    return c.img


def list_selected():
    c = Cv(16, 16)
    c.rect(0, 0, 15, 15, hx("#7ea0ff")); c.rect(1, 1, 14, 14, hx("#2f4a96")); c.hline(1, 14, 1, hx("#4a68b8"))
    return c.img


def scroll_grabber(hl=False):
    c = Cv(8, 16)
    col = hx("#6c80c4") if not hl else hx("#9bb0f0")
    c.rect(0, 0, 7, 15, INK); c.rect(1, 1, 6, 14, col); c.vline(1, 1, 14, shade(col, 1.25)); c.vline(6, 1, 14, shade(col, 0.75))
    return c.img


def scroll_track():
    c = Cv(8, 8)
    c.rect(0, 0, 7, 7, hx("#10121d")); c.vline(0, 0, 7, INK); c.vline(7, 0, 7, INK)
    return c.img


def heart(kind):
    c = Cv(9, 8)
    rows = ["..##.##..", ".#####.##"[:9], "#########", "#########", ".#######.", "..#####..", "...###...", "....#...."]
    rows = [".##...##.", "####.####", "#########", "#########", ".#######.", "..#####..", "...###...", "....#...."]
    rows = [".##.##.."+".", "#########", "#########", "#########", ".#######.", "..#####..", "...###...", "....#...."]
    rows = ["..##.##..", ".#######.", "#########", "#########", ".#######.", "..#####..", "...###...", "....#...."]
    for y, row in enumerate(rows):
        for x, ch in enumerate(row):
            if ch == "#":
                if kind == "full":
                    c.pt(x, y, P["red"] if (x + y) % 5 else hx("#ff7a70"))
                elif kind == "half":
                    c.pt(x, y, P["red"] if x < 5 else hx("#5a4658"))
                elif kind == "empty":
                    c.pt(x, y, hx("#5a4658"))
                elif kind == "broken":
                    c.pt(x, y, hx("#9a5a8a") if x < 4 else hx("#6a3a5a"))
    if kind == "full":
        c.pt(2, 1, P["white"]); c.pt(1, 2, hx("#ffd0ca"))
    if kind == "broken":
        for (x, y) in ((4, 0), (5, 1), (4, 2), (5, 3), (4, 4), (5, 5)):
            c.pt(x, y, (0, 0, 0, 0))
    return c.outline(hx("#2a1a22")).img


def hud_icon(kind):
    c = Cv(12, 12)
    if kind == "clock":
        c.ell(1, 1, 10, 10, P["white"], P["slate"]); c.line(5, 5, 5, 2, INK); c.line(5, 5, 8, 6, P["red"])
    elif kind == "sun":
        c.ell(3, 3, 8, 8, P["yellow"])
        for (x, y) in ((5, 0), (5, 11), (0, 5), (11, 5), (2, 2), (9, 2), (2, 9), (9, 9)):
            c.pt(x, y, P["orange"])
        c.pt(4, 4, hx("#fff3a8"))
    elif kind == "sunset":
        c.rect(0, 8, 11, 9, P["orange"]); c.ell(2, 3, 9, 10, P["orange"]); c.rect(0, 9, 11, 11, (0, 0, 0, 0))
        c.rect(0, 9, 11, 9, P["pink"]); c.hline(1, 10, 10, P["red"])
        for (x, y) in ((5, 0), (1, 3), (10, 3)):
            c.pt(x, y, P["yellow"])
    elif kind == "moon":
        c.ell(2, 1, 9, 10, hx("#e8ecff")); c.ell(5, 0, 11, 8, (0, 0, 0, 0))
        c.rect(5, 0, 11, 8, (0, 0, 0, 0)); c.ell(1, 1, 8, 10, hx("#e8ecff")); c.ell(4, 0, 11, 8, (0, 0, 0, 0))
        c.pt(9, 8, P["white"]); c.pt(10, 2, P["white"])
    elif kind == "eye":
        c.ell(0, 3, 11, 8, P["white"]); c.ell(4, 3, 7, 8, P["red"]); c.rect(5, 5, 6, 6, INK)
    elif kind == "quest":
        c.poly([(5, 0), (10, 5), (5, 10), (0, 5)], P["blue"]); c.poly([(5, 2), (8, 5), (5, 8), (2, 5)], P["sky"]); c.pt(5, 4, P["white"])
    elif kind == "star":
        c.poly([(5, 0), (7, 4), (11, 4), (8, 7), (9, 11), (5, 9), (1, 11), (2, 7), (0, 4), (4, 4)], P["yellow"])
    elif kind == "backpack":
        c.rect(2, 3, 9, 10, P["g2"]); c.rect(3, 6, 8, 8, P["g1"]); c.rect(4, 1, 7, 3, P["g1"])
    return c.outline().img


def small(kind, size):
    c = Cv(size, size)
    if kind == "check_on":
        c.rect(0, 0, 7, 7, P["g2"]); c.frame(0, 0, 7, 7, P["g4"]); c.line(1, 4, 3, 6, P["white"]); c.line(3, 6, 6, 1, P["white"])
    elif kind == "check_off":
        c.rect(0, 0, 7, 7, hx("#141726")); c.frame(0, 0, 7, 7, EDGE)
    elif kind == "arrow":
        c.poly([(1, 0), (6, 3), (1, 6)], P["yellow"]); c.pt(2, 3, hx("#fff3a8"))
    return c.img


def keycap(label):
    w = max(15, 4 * len(label) - 1 + 8)
    c = Cv(w, 15)
    c.rect(0, 0, w - 1, 14, INK); c.rect(1, 1, w - 2, 13, hx("#8a93ad")); c.rect(2, 2, w - 3, 11, hx("#e6e9f2"))
    c.hline(2, w - 3, 2, P["white"]); c.rect(1, 12, w - 2, 13, hx("#69728c"))
    tw = 4 * len(label) - 1
    draw_text3x5(c, (w - tw) // 2, 4, label, INK)
    for (x, y) in ((0, 0), (w - 1, 0), (0, 14), (w - 1, 14)):
        c.px[x, y] = (0, 0, 0, 0)
    return c.img


def toast_icon(kind):
    c = Cv(10, 10)
    if kind == "clue":
        c.ell(0, 0, 6, 6, hx("#8ad0ff"), P["slate"]); c.line(6, 6, 9, 9, P["yellow"]); c.pt(2, 2, P["white"])
    elif kind == "item":
        c.rect(1, 3, 8, 8, P["g2"]); c.rect(1, 3, 8, 4, P["g3"]); c.rect(4, 3, 5, 8, P["yellow"])
    elif kind == "coin":
        c.ell(0, 0, 9, 9, P["red"]); c.ell(2, 2, 7, 7, hx("#ee6a5f")); c.pt(3, 3, P["white"])
    elif kind == "quest":
        c.rect(1, 1, 8, 8, hx("#e8d9a8")); c.hline(2, 7, 3, P["wood"]); c.hline(2, 7, 5, P["wood"]); c.hline(2, 5, 7, P["wood"])
    elif kind == "warn":
        c.poly([(5, 0), (9, 9), (0, 9)], P["yellow"]); c.rect(4, 3, 5, 6, INK); c.pt(4, 8, INK); c.pt(5, 8, INK)
    elif kind == "affinity":
        c.paste(Image.open(__import__('os').path.join(__import__('common').ROOT, "assets/ui/hearts/heart_full.png")).crop((0, 0, 9, 8)), 0, 1) if False else None
        for (x, y) in ((2, 1), (3, 1), (6, 1), (7, 1)):
            c.pt(x, y, P["pink"])
        c.rect(1, 2, 8, 4, P["pink"]); c.rect(2, 5, 7, 5, P["pink"]); c.rect(3, 6, 6, 6, P["pink"]); c.rect(4, 7, 5, 7, P["pink"])
    elif kind == "deduction":
        c.ell(1, 0, 8, 6, P["purple"]); c.rect(3, 6, 6, 8, P["silver"]); c.pt(3, 2, hx("#d9c6ff"))
    elif kind == "event":
        c.ell(0, 0, 9, 9, P["silver"], P["slate"]); c.line(5, 5, 5, 2, INK); c.line(5, 5, 7, 5, INK)
    elif kind == "hint":
        c.ell(1, 0, 8, 6, hx("#5ef0c8")); c.rect(3, 6, 6, 8, P["silver"]); c.pt(3, 2, P["white"])
    elif kind == "rep":
        c.poly([(5, 0), (6, 3), (9, 3), (7, 5), (8, 9), (5, 7), (2, 9), (3, 5), (1, 3), (4, 3)], P["orange"])
    elif kind == "info":
        c.ell(0, 0, 9, 9, P["blue"]); c.rect(4, 2, 5, 3, P["white"]); c.rect(4, 4, 5, 7, P["white"])
    return c.outline().img


def logo():
    letters = "DVD"
    scale = 8
    W = (3 * scale + scale) * 3 + 10
    H = 5 * scale + 14
    base = Cv(W, H)
    x = 6
    for ch in letters:
        draw_text3x5(base, x, 4, ch, P["white"], scale)
        x += 4 * scale
    # gradiente amarelo -> laranja nas letras, contorno grosso e sombra
    mask = base.img.split()[3]
    grad = Cv(W, H)
    for y in range(H):
        t = max(0, min(1, (y - 4) / (5 * scale)))
        col = mix(P["yellow"], P["orange"], t)
        grad.hline(0, W - 1, y, col)
    letters_img = Image.new("RGBA", (W, H), (0, 0, 0, 0)); letters_img.paste(grad.img, (0, 0), mask)
    out = Cv(W + 6, H + 8)
    shadow = Image.new("RGBA", (W, H), (0, 0, 0, 0)); shadow.paste(Image.new("RGBA", (W, H), P["g0"]), (0, 0), mask)
    out.img.alpha_composite(shadow, (4, 7))
    out.img.alpha_composite(letters_img, (2, 2))
    # brilho no topo das letras
    hl = Image.new("RGBA", (W, H), (0, 0, 0, 0)); hl.paste(Image.new("RGBA", (W, H), hx("#fff6b8")), (0, 0), mask.crop((0, 0, W, H)))
    hl = hl.crop((0, 0, W, 4 + scale // 2)); out.img.alpha_composite(hl, (2, 2))
    out.outline(); out.outline(INK)
    # faixa com o nome completo
    tag = "DIRETORIA VS DIRETORIA"
    tw = text_width(tag, 1) + 14
    plate = Cv(tw, 13)
    plate.rect(0, 0, tw - 1, 12, INK); plate.rect(1, 1, tw - 2, 11, P["g2"]); plate.hline(1, tw - 2, 1, P["g3"]); plate.hline(1, tw - 2, 11, P["g1"])
    draw_text3x5(plate, 7, 4, tag, P["white"])
    notch(plate, tw, 13)
    final = Cv(max(out.w, tw) + 4, out.h + 16)
    final.paste(out, (final.w - out.w) // 2, 0)
    final.paste(plate, (final.w - tw) // 2, out.h + 1)
    return final.img


def menu_bg():
    W, H = 640, 360
    c = Cv(W, H)
    bands = ["#141a44", "#1d2560", "#2f3485", "#58408f", "#8a4f9e", "#c25f94", "#e8727f", "#f59a5a", "#f9c06c", "#fde39a"]
    hor = 212
    bh = hor / len(bands)
    for y in range(hor):
        i = min(len(bands) - 1, int(y / bh))
        col = hx(bands[i])
        frac = (y / bh) - i
        if frac > 0.82 and i + 1 < len(bands) and (y % 2 == 0):
            col = hx(bands[i + 1])
        c.hline(0, W - 1, y, col)
        if 0.82 < frac <= 1.0 and i + 1 < len(bands):
            for x in range(0, W, 2):
                if (x // 2 + y) % 2 == 0:
                    c.pt(x, y, hx(bands[i + 1]))
    rng = random.Random(3)
    for _ in range(70):
        x, y = rng.randint(0, W - 1), rng.randint(0, 70)
        c.pt(x, y, P["white"] if rng.random() < 0.4 else hx("#aab4e8"))
    # sol
    sx, sy = 430, hor - 6
    for r, col in ((46, hx("#ffd88a")), (36, hx("#ffe9a8")), (28, hx("#fff4c4"))):
        c.ell(sx - r, sy - r, sx + r, sy + r, mix(col, hx("#f59a5a"), 0.35) if r == 46 else col)
    # nuvens
    for (cx, cy, w, col, lo) in ((120, 60, 120, "#e8727f", "#9a4a8a"), (300, 100, 150, "#f59a5a", "#c25f94"), (540, 70, 110, "#e8727f", "#9a4a8a"),
                                 (200, 150, 90, "#fbc47a", "#e8727f"), (60, 130, 80, "#f59a5a", "#c25f94")):
        for k in range(5):
            dx = (k - 2) * (w // 6)
            c.ell(cx + dx - w // 6, cy - 5 - (k % 2) * 2, cx + dx + w // 6, cy + 5, hx(col))
        c.rect(cx - w // 2 + 6, cy + 3, cx + w // 2 - 6, cy + 6, hx(lo))
    # mar
    for y in range(hor, hor + 22):
        t = (y - hor) / 22
        c.hline(0, W - 1, y, mix(hx("#f59a5a"), hx("#3b3f8f"), t))
    for y in range(hor + 2, hor + 22, 2):
        w = int(70 - (y - hor) * 1.8)
        c.hline(sx - w // 2, sx + w // 2, y, hx("#ffe9a8"))
    # skyline distante e prédios
    dark = hx("#171a35")
    mid = hx("#242a52")
    c.rect(0, hor + 10, W - 1, H - 1, hx("#10142b"))
    for (x0, x1, top) in ((0, 70, 186), (70, 120, 176), (500, 560, 180), (560, 640, 190)):
        c.rect(x0, top, x1, hor + 12, mid)
    # prédio principal (fachada)
    c.rect(70, 150, 430, 262, hx("#1e2a4d")); c.rect(70, 146, 430, 150, hx("#2d3b6a")); c.hline(70, 430, 146, hx("#5b6fa0"))
    c.rect(70, 238, 430, 244, hx("#1f6a45")); c.hline(70, 430, 238, hx("#2f8a4a"))
    for row in range(3):
        for col in range(18):
            x = 80 + col * 19
            y = 160 + row * 24
            lit = rng.random() < 0.55
            c.rect(x, y, x + 10, y + 12, hx("#ffd36a") if lit else hx("#2a3563"))
            if lit:
                c.hline(x, x + 10, y, hx("#fff0b0"))
            c.hline(x - 1, x + 11, y + 13, hx("#10142b"))
    c.rect(220, 215, 280, 262, hx("#12162e")); c.rect(224, 219, 250, 262, hx("#2a3563")); c.rect(252, 219, 276, 262, hx("#2a3563"))
    # auditório com brilho verde (mistério)
    ax = 500
    for r in range(46, 6, -6):
        c.ell(ax - r, 208 - r, ax + r, 208 + r, mix(hx("#171a35"), hx("#5ef08a"), 0.05 + (46 - r) / 46 * 0.14))
    c.ell(ax - 44, 150, ax + 44, 230, hx("#26305c")); c.rect(ax - 44, 190, ax + 44, 262, hx("#1e2a4d"))
    c.ell(ax - 40, 154, ax + 40, 226, hx("#323f78")); c.rect(ax - 40, 190, ax + 40, 262, hx("#1e2a4d"))
    c.rect(ax - 12, 206, ax + 12, 262, hx("#0e1f1a")); c.rect(ax - 10, 208, ax + 10, 262, hx("#5ef08a")); c.rect(ax - 6, 212, ax + 6, 262, hx("#b4f5c8"))
    c.rect(ax - 44, 238, ax + 44, 244, hx("#1f6a45"))
    # chão
    c.rect(0, 262, W - 1, H - 1, hx("#0f1a20"))
    for y in range(262, 300):
        c.hline(0, W - 1, y, mix(hx("#1e3a35"), hx("#0f1a20"), (y - 262) / 38))
    speckle(c, (0, 262, W - 1, 300), [hx("#2f8a4a")], 0.03, 5)
    c.rect(0, 286, W - 1, 296, hx("#3b3f4d")); c.hline(0, W - 1, 286, hx("#5c6275"))
    # palmeiras em silhueta
    pal = hx("#0c1024")
    for (px, ph, lean) in ((38, 230, 10), (598, 250, -14), (150, 120, 4)):
        base_y = 300
        for k in range(0, ph):
            x = px + int(lean * (k / ph) ** 2)
            c.rect(x - 3, base_y - k, x + 3, base_y - k, pal)
        tx, ty = px + lean, base_y - ph
        for (dx, dy) in ((-48, 18), (-36, -6), (-18, -24), (0, -28), (18, -24), (36, -6), (48, 18), (-28, 12), (28, 12)):
            for t in range(0, 24):
                u = t / 23
                x = tx + dx * u
                y = ty + (dy - 14) * (u * (1 - u) * 2) * -1 + dy * u * 0.5 + (u * u) * 20
                c.ell(int(x) - 1, int(y) - 1, int(x) + 1, int(y) + 1, pal)
    # grade do portão em primeiro plano
    for x in range(0, W, 14):
        c.rect(x, 300, x + 3, H - 1, hx("#07091a")); c.pt(x + 1, 299, hx("#07091a")); c.rect(x, 296, x + 3, 299, hx("#07091a"))
        c.pt(x + 1, 294, hx("#07091a")); c.pt(x + 2, 294, hx("#07091a")); c.pt(x + 1, 295, hx("#07091a")); c.pt(x + 2, 295, hx("#07091a"))
    c.rect(0, 316, W - 1, 319, hx("#07091a")); c.rect(0, 340, W - 1, 343, hx("#07091a"))
    for x in range(0, W, 14):
        c.hline(x, x, 300, hx("#2a3050"))
    # vinheta
    for y in range(H):
        for x in range(W):
            d = max(abs(x - W / 2) / (W / 2), abs(y - H / 2) / (H / 2))
            if d > 0.78:
                a = int((d - 0.78) / 0.22 * 70)
                r, g, b, _ = c.px[x, y]
                f = 1 - a / 255
                c.px[x, y] = (int(r * f), int(g * f), int(b * f), 255)
    return c.img


def app_icon():
    c = Cv(64, 64)
    c.rect(0, 0, 63, 63, INK); c.rect(2, 2, 61, 61, P["g3"]); c.rect(4, 4, 59, 59, P["g1"])
    for y in range(5, 59):
        c.hline(5, 58, y, mix(P["g2"], P["g0"], (y - 5) / 54))
    c.ell(14, 8, 49, 43, hx("#d9453b")); c.ell(17, 11, 46, 40, hx("#b3332b")); c.ell(19, 13, 44, 38, hx("#ee6a5f"))
    c.text(14, 44, "DVD", P["yellow"], 4)
    c.text(14, 47, "DVD", INK, 4) if False else None
    for (x, y) in ((26, 18), (27, 17)):
        c.pt(x, y, hx("#ffd0ca"))
    c.rect(26, 20, 37, 31, P["white"]); c.frame(26, 20, 37, 31, INK); c.hline(28, 35, 24, P["silver"]); c.hline(28, 35, 27, P["silver"])
    for (x, y) in ((0, 0), (63, 0), (0, 63), (63, 63)):
        for k in range(3):
            c.pt(x + (k if x == 0 else -k), y, (0, 0, 0, 0))
    return c.img


def cursor():
    c = Cv(16, 16)
    pts = [(1, 1), (1, 12), (4, 9), (7, 14), (9, 13), (6, 8), (10, 8)]
    c.poly(pts, P["white"])
    c.outline()
    return c.img


def build_all():
    out = {}
    out["panel_dark"] = panel(24, 24, accent=P["g3"]); save(out["panel_dark"], "assets/ui/theme/panel_dark.png")
    out["panel_dialog"] = panel(32, 32, fill=hx("#1c2036"), edge=hx("#7186c8"), hi=hx("#262c4a"), accent=P["yellow"], double=True)
    save(out["panel_dialog"], "assets/ui/theme/panel_dialog.png")
    out["panel_inset"] = inset(); save(out["panel_inset"], "assets/ui/theme/panel_inset.png")
    out["inset_focus"] = inset(True); save(out["inset_focus"], "assets/ui/theme/inset_focus.png")
    for s in ("normal", "hover", "pressed", "disabled"):
        out["button_" + s] = button(s); save(out["button_" + s], f"assets/ui/theme/button_{s}.png")
    out["button_focus"] = focus_ring(); save(out["button_focus"], "assets/ui/theme/button_focus.png")
    for k in ("selected", "unselected", "hover"):
        out["tab_" + k] = tab(k); save(out["tab_" + k], f"assets/ui/theme/tab_{k}.png")
    for k in ("normal", "hover", "selected"):
        out["slot_" + k] = slot(k); save(out["slot_" + k], f"assets/ui/theme/slot_{k}.png")
    out["list_selected"] = list_selected(); save(out["list_selected"], "assets/ui/theme/list_selected.png")
    out["scroll_grabber"] = scroll_grabber(); save(out["scroll_grabber"], "assets/ui/theme/scroll_grabber.png")
    out["scroll_grabber_hl"] = scroll_grabber(True); save(out["scroll_grabber_hl"], "assets/ui/theme/scroll_grabber_hl.png")
    out["scroll_track"] = scroll_track(); save(out["scroll_track"], "assets/ui/theme/scroll_track.png")
    for k in ("full", "half", "empty", "broken"):
        out["heart_" + k] = heart(k); save(out["heart_" + k], f"assets/ui/hearts/heart_{k}.png")
    for k in ("clock", "sun", "sunset", "moon", "eye", "quest", "star", "backpack"):
        out["icon_" + k] = hud_icon(k); save(out["icon_" + k], f"assets/ui/icons/{k}.png")
    for k, s in (("check_on", 8), ("check_off", 8), ("arrow", 8)):
        out[k] = small(k, s); save(out[k], f"assets/ui/icons/{k}.png")
    for label, name in (("E", "e"), ("ESC", "esc"), ("I", "i"), ("J", "j"), ("C", "c"), ("P", "p"), ("X", "x"), ("WASD", "wasd")):
        out["key_" + name] = keycap(label); save(out["key_" + name], f"assets/ui/keys/key_{name}.png")
    for k in ("clue", "item", "coin", "quest", "warn", "affinity", "deduction", "event", "hint", "rep", "info"):
        out["toast_" + k] = toast_icon(k); save(out["toast_" + k], f"assets/ui/toast/{k}.png")
    out["logo"] = logo(); save(out["logo"], "assets/ui/logo_dvd.png")
    out["menu_bg"] = menu_bg(); save(out["menu_bg"], "assets/ui/menu_bg.png")
    out["app_icon"] = app_icon(); save(out["app_icon"], "icon.png")
    out["cursor"] = cursor(); save(out["cursor"], "assets/ui/cursor.png")
    return out
