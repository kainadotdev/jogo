"""Etapa 3 — Objetos do ambiente. Origem = base central do sprite (para y-sort).
Cada objeto: silhueta própria, contorno ink, sombra suave embutida."""
import math
from PIL import Image
from common import Cv, P, hx, shade, mix, speckle, save, INK


def finish(cv, shadow=True, sh_w=None):
    """Aplica contorno e compõe sombra no chão atrás do sprite."""
    cv.outline()
    if not shadow:
        return cv.img
    out = Cv(cv.w, cv.h)
    w = sh_w or int(cv.w * 0.8)
    x0 = (cv.w - w) // 2
    out.ell(x0, cv.h - 5, x0 + w, cv.h - 1, (0, 0, 0, 55))
    out.paste(cv, 0, 0)
    return out.img


def guarita():
    c = Cv(40, 50)
    c.poly([(0, 14), (6, 3), (33, 3), (39, 14)], P["terra"])
    c.poly([(2, 13), (7, 4), (32, 4), (37, 13)], shade(P["terra"], 1.12))
    for y in (6, 9, 12):
        c.hline(3 + (12 - y) // 2, 36 - (12 - y) // 2, y, P["brick"])
    c.hline(8, 31, 4, hx("#e88a6e"))
    c.rect(3, 14, 36, 46, P["beige"])
    c.rect(3, 14, 36, 16, P["beige2"])
    c.rect(3, 43, 36, 46, P["slate"]); c.hline(3, 36, 43, P["gray"])
    c.rect(3, 40, 36, 42, P["g2"]); c.hline(3, 36, 40, P["g3"])
    c.rect(5, 18, 34, 24, P["g1"]); c.frame(5, 18, 34, 24, P["g0"])
    c.text(7, 19, "GUARITA", P["white"])
    c.rect(6, 27, 21, 37, P["white"]); c.rect(7, 28, 20, 36, P["sky"])
    c.rect(7, 28, 20, 31, shade(P["sky"], 1.15)); c.vline(13, 28, 36, P["white"]); c.hline(7, 20, 32, P["white"])
    c.pt(9, 29, P["white"]); c.pt(10, 29, P["white"]); c.hline(5, 22, 38, P["beige2"])
    c.rect(26, 27, 33, 42, P["g1"]); c.frame(26, 27, 33, 42, P["g0"]); c.rect(28, 29, 31, 33, P["sky"])
    c.pt(32, 36, P["yellow"]); c.pt(32, 37, P["yellow"])
    c.rect(24, 46, 35, 47, P["walk2"])
    return finish(c, sh_w=36)


def portao_sheet():
    W, H = 64, 36
    sheet = Cv(W * 4, H)
    for f in range(4):
        c = Cv(W, H)
        off = [0, 17, 34, 50][f]
        # painel deslizante
        x0, x1 = 6 + off, min(57, 57 + off)
        if x0 <= 57:
            c.rect(x0, 8, x1, 10, P["slate"]); c.rect(x0, 26, x1, 28, P["slate"])
            for x in range(x0 + 1, x1 + 1, 4):
                c.rect(x, 10, x, 26, P["gray"]); c.pt(x, 9, P["silver"])
            c.hline(x0, x1, 8, P["silver"])
            if f == 0:
                c.rect(28, 15, 36, 21, P["yellow"]); c.frame(28, 15, 36, 21, P["orange"]); c.rect(31, 17, 33, 19, P["orange"])
        # postes
        for px in (0, 58):
            c.rect(px, 3, px + 5, 31, P["mist"]); c.vline(px, 3, 31, P["white"]); c.vline(px + 5, 3, 31, P["silver"])
            c.rect(px - 1, 1, px + 6, 4, P["walk2"]); c.hline(px - 1, px + 6, 1, P["white"])
            c.rect(px - 1, 29, px + 6, 31, P["silver"])
        out = finish(c, sh_w=60)
        sheet.paste(out, f * W, 0)
    return sheet.img


def mural():
    c = Cv(28, 38)
    c.rect(3, 28, 5, 36, P["wood2"]); c.rect(22, 28, 24, 36, P["wood2"])
    c.rect(1, 2, 26, 29, P["wood"]); c.rect(1, 2, 26, 3, shade(P["wood"], 1.2))
    c.rect(3, 5, 24, 27, P["tan"]); speckle(c, (3, 5, 24, 27), [shade(P["tan"], 0.9), shade(P["tan"], 1.1)], 0.18, 5)
    c.rect(5, 7, 15, 20, P["white"]); c.rect(5, 7, 15, 9, P["red"])
    for y in (12, 14, 16, 18):
        c.hline(7, 13, y, P["silver"])
    c.rect(17, 7, 22, 12, P["yellow"]); c.hline(18, 21, 9, P["orange"]); c.hline(18, 21, 11, P["orange"])
    c.rect(17, 15, 23, 22, P["pink"]); c.hline(18, 22, 18, hx("#c45a8a")); c.hline(18, 22, 20, hx("#c45a8a"))
    c.rect(6, 22, 12, 26, P["sky"]); c.hline(7, 11, 24, P["white"])
    for (x, y) in ((10, 7), (19, 7), (20, 15), (9, 22)):
        c.pt(x, y, P["red"]); c.pt(x, y - 1 if y > 7 else y, hx("#ff8a80"))
    return finish(c, sh_w=24)


def lixeira(color):
    c = Cv(14, 22)
    body, lid = (P["blue"], P["blue2"]) if color == "azul" else (P["gray"], P["slate"])
    c.rect(2, 6, 11, 19, body); c.vline(2, 6, 19, shade(body, 1.2)); c.vline(11, 6, 19, shade(body, 0.8))
    c.rect(1, 3, 12, 6, lid); c.hline(1, 12, 3, shade(lid, 1.3)); c.rect(5, 1, 8, 3, shade(lid, 0.9))
    for y in (9, 12, 15):
        c.hline(4, 9, y, shade(body, 0.85))
    c.rect(5, 15, 8, 16, P["white"]) if color == "azul" else c.rect(5, 15, 8, 16, P["silver"])
    c.rect(3, 19, 10, 20, P["ink"])
    return finish(c, sh_w=12)


def banco():
    c = Cv(36, 22)
    for x in (3, 29):
        c.rect(x, 8, x + 3, 19, P["walk2"]); c.vline(x, 8, 19, P["mist"])
    c.rect(1, 6, 34, 9, P["wood"]); c.hline(1, 34, 6, shade(P["wood"], 1.2)); c.hline(1, 34, 9, P["wood2"])
    c.rect(1, 11, 34, 13, P["wood"]); c.hline(1, 34, 11, shade(P["wood"], 1.2)); c.hline(1, 34, 13, P["wood2"])
    c.rect(3, 1, 32, 4, P["wood"]); c.hline(3, 32, 1, shade(P["wood"], 1.2)); c.hline(3, 32, 4, P["wood2"])
    for x in (12, 23):
        c.vline(x, 6, 13, P["wood2"])
    return finish(c, sh_w=34)


def pedra_estranha():
    c = Cv(24, 18)
    c.ell(2, 1, 21, 16, hx("#7b7f8c")); c.ell(3, 2, 19, 11, P["silver"]); c.ell(4, 3, 12, 7, hx("#c3c8d4"))
    for (x, y) in ((9, 8), (13, 10), (7, 11), (16, 6), (11, 13)):
        c.pt(x, y, P["g3"]); c.pt(x + 1, y, P["g4"])
    c.hline(5, 17, 15, shade(P["gray"], 0.9))
    out = finish(c, sh_w=20)
    # brilho esverdeado em volta
    g = Cv(24, 18)
    for (x, y) in ((1, 3), (22, 5), (0, 12), (23, 13)):
        g.pt(x, y, (94, 240, 138, 200)); g.pt(x + (1 if x < 12 else -1), y, (94, 240, 138, 110))
    g.paste(out, 0, 0)
    return g.img


def terra_vermelha():
    c = Cv(30, 16)
    c.ell(1, 2, 28, 14, shade(P["brick"], 1.05)); c.ell(3, 3, 26, 12, P["terra"])
    speckle(c, (4, 4, 25, 11), [P["brick"], hx("#c8654c"), P["wood2"]], 0.25, 9)
    for (x, y) in ((8, 6), (17, 8), (22, 5)):
        c.rect(x, y, x + 1, y + 1, P["silver"]); c.pt(x, y, P["mist"])
    return c.img


def caixote():
    c = Cv(26, 28)
    c.rect(1, 6, 24, 25, P["wood"]); c.rect(1, 3, 24, 8, shade(P["wood"], 1.18))
    c.frame(1, 3, 24, 25, P["wood2"]); c.hline(1, 24, 9, P["wood2"])
    for x in (1, 12, 23):
        c.rect(x, 9, x + 1, 25, P["wood2"])
    c.line(3, 11, 22, 23, P["wood2"]); c.line(3, 23, 22, 11, P["wood2"])
    c.rect(4, 4, 21, 6, shade(P["wood"], 1.3))
    return finish(c, sh_w=24)


def arvore():
    c = Cv(44, 64)
    c.rect(18, 36, 25, 59, P["wood2"]); c.vline(18, 36, 59, P["wood"]); c.vline(25, 36, 59, P["wood3"])
    c.rect(15, 55, 28, 60, P["wood2"]); c.hline(15, 28, 60, P["wood3"])
    c.line(21, 44, 12, 34, P["wood2"]); c.line(22, 44, 32, 33, P["wood2"])
    for (cx, cy, r) in ((22, 20, 17), (12, 28, 11), (32, 28, 11), (22, 10, 9)):
        c.ell(cx - r, cy - r + 4, cx + r, cy + r + 4, P["g1"])
    for (cx, cy, r) in ((22, 18, 15), (13, 26, 9), (31, 26, 9), (22, 9, 7)):
        c.ell(cx - r, cy - r + 3, cx + r, cy + r + 3, P["g2"])
    for (cx, cy, r) in ((17, 14, 7), (28, 22, 5), (12, 24, 4), (23, 8, 4)):
        c.ell(cx - r, cy - r, cx + r, cy + r, P["g3"])
    speckle(c, (8, 6, 36, 34), [P["g4"], P["g1"]], 0.05, 77)
    return finish(c, sh_w=34)


def palmeira():
    c = Cv(52, 80)
    pts = [(25, 76), (25, 64), (26, 52), (28, 40), (31, 28), (33, 20)]
    for i in range(len(pts) - 1):
        (x0, y0), (x1, y1) = pts[i], pts[i + 1]
        wid = 3 - (i > 2)
        for dx in range(-wid, wid + 1):
            c.line(x0 + dx, y0, x1 + dx, y1, P["wood2"] if dx != -wid else shade(P["wood"], 1.1))
    for y in range(24, 74, 5):  # anéis do tronco
        t = (76 - y) / 56
        x = int(25 + 8 * t * t)
        c.hline(x - 3, x + 3, y, P["wood3"])
    cx, cy = 33, 20
    fronds = [(-26, 8), (-22, -4), (-12, -14), (0, -17), (12, -14), (22, -4), (26, 8), (-16, 6), (16, 6)]
    for i, (dx, dy) in enumerate(fronds):
        mx, my = cx + dx // 2, cy + dy - 6 - abs(dx) // 6
        ex, ey = cx + dx, cy + dy + 6
        for t in range(0, 21):
            u = t / 20
            x = (1 - u) ** 2 * cx + 2 * (1 - u) * u * mx + u * u * ex
            y = (1 - u) ** 2 * cy + 2 * (1 - u) * u * my + u * u * ey
            col = P["g2"] if i % 2 == 0 else P["g1"]
            c.ell(int(x) - 1, int(y) - 1, int(x) + 1, int(y) + 1, col)
            if t % 3 == 0:
                c.pt(int(x), int(y) + 3 if dy > -6 else int(y) - 3, P["g3"])
    for (x, y) in ((29, 22), (33, 24), (36, 22)):
        c.ell(x - 2, y - 2, x + 2, y + 2, P["wood"]); c.pt(x - 1, y - 1, P["tan"])
    return finish(c, sh_w=22)


def arbusto():
    c = Cv(24, 18)
    for (x, y, r) in ((6, 10, 6), (12, 8, 7), (18, 10, 6)):
        c.ell(x - r, y - r, x + r, y + r, P["g1"])
    for (x, y, r) in ((6, 9, 4), (12, 6, 5), (18, 9, 4)):
        c.ell(x - r, y - r, x + r, y + r, P["g2"])
    for (x, y) in ((10, 4), (15, 6), (5, 7), (19, 8)):
        c.pt(x, y, P["g4"]); c.pt(x + 1, y + 1, P["g3"])
    for (x, y, col) in ((8, 8, P["pink"]), (14, 5, P["white"]), (17, 9, P["yellow"])):
        c.pt(x, y, col)
    return finish(c, sh_w=20)


def poste():
    c = Cv(14, 52)
    c.rect(5, 12, 8, 49, P["slate"]); c.vline(5, 12, 49, P["gray"]); c.rect(3, 46, 10, 49, P["gray"])
    c.rect(2, 4, 11, 9, P["gray"]); c.rect(3, 8, 10, 11, P["yellow"]); c.hline(3, 10, 11, hx("#fff3a8"))
    c.rect(4, 1, 9, 4, P["slate"]); c.hline(2, 11, 4, P["silver"])
    return finish(c, sh_w=12)


def bicicletario():
    c = Cv(40, 22)
    c.rect(1, 18, 38, 20, P["gray"])
    for x in (4, 12, 20, 28, 35):
        c.rect(x, 6, x + 1, 19, P["silver"]); c.rect(x - 1, 4, x + 3, 6, P["silver"]); c.vline(x, 6, 19, P["white"])
    return finish(c, sh_w=38)


def balcao_cantina():
    c = Cv(64, 48)
    for i, x in enumerate(range(2, 62, 6)):
        col = P["g2"] if i % 2 == 0 else P["white"]
        c.poly([(x, 2), (x + 6, 2), (x + 7, 14), (x + 1, 14)], col)
    c.hline(2, 62, 2, P["g3"]); c.hline(1, 63, 14, P["g1"])
    c.rect(4, 14, 5, 40, P["wood2"]); c.rect(58, 14, 59, 40, P["wood2"])
    c.rect(6, 15, 57, 24, P["beige"]); c.rect(8, 17, 37, 22, P["g1"]); c.text(10, 18, "CANTINA", P["white"])
    for x, col in ((41, P["tan"]), (46, P["pink"]), (51, P["yellow"])):
        c.ell(x, 19, x + 4, 23, col); c.pt(x + 2, 21, P["wood2"])
    c.rect(2, 26, 61, 31, P["wood"]); c.hline(2, 61, 26, shade(P["wood"], 1.25)); c.hline(2, 61, 31, P["wood2"])
    c.rect(4, 32, 59, 44, P["wood2"]); c.rect(6, 34, 57, 43, shade(P["wood2"], 1.15))
    for x in (20, 34, 46):
        c.vline(x, 34, 43, P["wood3"])
    return finish(c, sh_w=58)


def placa_ifrn():
    c = Cv(56, 34)
    c.rect(6, 22, 8, 31, P["slate"]); c.rect(47, 22, 49, 31, P["slate"])
    c.rect(1, 2, 54, 24, P["g1"]); c.frame(1, 2, 54, 24, P["g0"]); c.frame(3, 4, 52, 22, P["g3"])
    c.rect(4, 5, 51, 21, P["g2"])
    c.text(13, 6, "IFRN", P["white"], 2)
    c.text(14, 17, "CAMPUS", P["lime"], 1)
    c.hline(40, 48, 19, P["g4"])
    return finish(c, sh_w=44)


def catraca():
    c = Cv(26, 26)
    c.rect(4, 14, 21, 23, P["slate"]); c.rect(4, 14, 21, 16, P["gray"]); c.rect(8, 18, 17, 21, P["g2"])
    c.rect(11, 5, 14, 14, P["silver"])
    for ang in (90, 210, 330):
        a = math.radians(ang)
        c.line(12, 7, int(12 + 8 * math.cos(a)), int(7 - 6 * math.sin(a)), P["mist"])
    c.ell(10, 4, 15, 9, P["gray"])
    return finish(c, sh_w=22)


def cancela():
    c = Cv(52, 26)
    c.rect(3, 8, 12, 23, P["slate"]); c.rect(3, 8, 12, 10, P["gray"]); c.rect(6, 4, 9, 8, P["red"])
    for i, x in enumerate(range(10, 50, 5)):
        c.rect(x, 10, x + 4, 14, P["red"] if i % 2 == 0 else P["white"])
    c.frame(10, 10, 49, 14, P["ink"])
    return finish(c, sh_w=44)


def cone():
    c = Cv(12, 16)
    c.poly([(6, 1), (10, 12), (2, 12)], P["orange"]); c.rect(4, 6, 8, 7, P["white"]); c.rect(1, 12, 10, 14, P["slate"])
    c.pt(5, 3, hx("#ffc27a"))
    return finish(c, sh_w=10)


def carteira():
    c = Cv(26, 28)
    c.rect(3, 15, 20, 20, P["blue2"]); c.rect(3, 13, 20, 14, P["blue"]); c.rect(4, 20, 6, 25, P["slate"]); c.rect(17, 20, 19, 25, P["slate"])
    c.rect(2, 5, 21, 12, P["tan"]); c.hline(2, 21, 5, hx("#f0c98a")); c.hline(2, 21, 12, P["wood"])
    c.rect(4, 25, 5, 26, P["gray"]); c.rect(18, 25, 19, 26, P["gray"])
    return finish(c, sh_w=22)


def quadro_branco():
    c = Cv(48, 32)
    c.rect(2, 2, 45, 24, P["white"]); c.frame(2, 2, 45, 24, P["silver"]); c.frame(1, 1, 46, 25, P["gray"])
    c.line(6, 7, 18, 7, P["blue"]); c.line(6, 11, 26, 11, P["blue"]); c.line(6, 15, 14, 15, P["red"])
    c.line(30, 6, 40, 14, P["g2"]); c.line(40, 6, 30, 14, P["g2"]); c.rect(28, 17, 41, 21, P["mist"])
    c.rect(4, 25, 43, 27, P["silver"]); c.rect(8, 24, 11, 25, P["red"]); c.rect(14, 24, 17, 25, P["blue"])
    c.rect(6, 27, 8, 30, P["gray"]); c.rect(39, 27, 41, 30, P["gray"])
    return finish(c, sh_w=40)


def armario():
    c = Cv(30, 42)
    c.rect(2, 2, 27, 38, P["slate"]); c.rect(2, 2, 27, 4, P["gray"])
    for x in (3, 15):
        c.rect(x, 6, x + 11, 36, P["gray"]); c.frame(x, 6, x + 11, 36, P["navy"])
        c.rect(x + 3, 10, x + 8, 12, P["navy"]); c.rect(x + 3, 14, x + 8, 16, P["navy"])
    c.pt(13, 20, P["yellow"]); c.pt(16, 20, P["yellow"]); c.rect(3, 37, 26, 39, P["navy"])
    return finish(c, sh_w=26)


def bebedouro():
    c = Cv(18, 32)
    c.rect(3, 12, 14, 28, P["silver"]); c.vline(3, 12, 28, P["white"]); c.vline(14, 12, 28, P["gray"])
    c.rect(2, 4, 15, 12, P["sky"]); c.hline(2, 15, 4, P["white"]); c.rect(5, 14, 12, 17, P["navy"])
    c.rect(7, 18, 10, 19, P["blue"]); c.rect(4, 28, 13, 29, P["slate"])
    return finish(c, sh_w=14)


def extintor():
    c = Cv(12, 22)
    c.rect(2, 6, 8, 19, P["red"]); c.vline(2, 6, 19, hx("#ff7a70")); c.rect(3, 12, 7, 15, P["white"])
    c.rect(3, 3, 7, 6, P["slate"]); c.rect(7, 3, 10, 4, P["gray"]); c.line(9, 4, 9, 11, P["ink"])
    return finish(c, sh_w=9)


def porta_sala():
    c = Cv(28, 46)
    c.rect(1, 1, 26, 43, P["beige2"]); c.rect(3, 3, 24, 43, P["wood"]); c.rect(3, 3, 24, 5, shade(P["wood"], 1.2))
    c.rect(6, 7, 21, 20, P["sky"]); c.rect(6, 7, 21, 11, shade(P["sky"], 1.15)); c.frame(6, 7, 21, 20, P["wood2"])
    c.rect(6, 24, 21, 40, shade(P["wood"], 0.9)); c.frame(6, 24, 21, 40, P["wood2"])
    c.rect(20, 22, 22, 25, P["yellow"]); c.pt(21, 23, P["orange"])
    return finish(c, sh_w=24)


def vaso_planta():
    c = Cv(20, 28)
    for (dx, dy, ex, ey) in ((10, 14, 3, 3), (10, 14, 17, 4), (10, 14, 10, 1), (10, 14, 5, 9), (10, 14, 15, 9)):
        c.line(dx, dy, ex, ey, P["g2"]); c.ell(ex - 2, ey - 2, ex + 2, ey + 2, P["g2"]); c.pt(ex, ey - 1, P["g4"])
    c.poly([(4, 15), (16, 15), (14, 25), (6, 25)], P["terra"]); c.hline(4, 16, 15, hx("#d9805f")); c.hline(6, 14, 25, P["brick"])
    return finish(c, sh_w=14)


def relogio():
    c = Cv(16, 16)
    c.ell(1, 1, 14, 14, P["white"], P["slate"]); c.ell(2, 2, 13, 13, P["white"])
    c.line(8, 8, 8, 4, P["ink"]); c.line(8, 8, 11, 9, P["red"])
    for (x, y) in ((8, 2), (8, 13), (2, 8), (13, 8)):
        c.pt(x, y, P["gray"])
    return finish(c, shadow=False)


def fita_zebrada():
    c = Cv(32, 8)
    for y in range(8):
        for x in range(32):
            c.pt(x, y, P["yellow"] if ((x + y) // 4) % 2 == 0 else P["ink"])
    c.hline(0, 31, 0, shade(P["yellow"], 0.8)); c.hline(0, 31, 7, shade(P["yellow"], 0.7))
    return c.img


def mesa_cantina():
    c = Cv(44, 30)
    c.rect(3, 18, 5, 26, P["slate"]); c.rect(38, 18, 40, 26, P["slate"])
    c.rect(1, 6, 42, 16, P["white"]); c.hline(1, 42, 6, P["mist"]); c.rect(1, 14, 42, 17, P["silver"])
    c.rect(4, 24, 14, 27, P["blue2"]); c.rect(29, 24, 39, 27, P["blue2"])
    c.ell(15, 8, 21, 12, P["yellow"]); c.pt(18, 10, P["orange"])
    return finish(c, sh_w=40)


SPRITES = {
    "guarita": guarita, "mural": mural, "lixeira_azul": lambda: lixeira("azul"), "lixeira_cinza": lambda: lixeira("cinza"),
    "banco": banco, "pedra_estranha": pedra_estranha, "terra_vermelha": terra_vermelha, "caixote": caixote,
    "arvore": arvore, "palmeira": palmeira, "arbusto": arbusto, "poste": poste, "bicicletario": bicicletario,
    "balcao_cantina": balcao_cantina, "placa_ifrn": placa_ifrn, "catraca": catraca, "cancela": cancela, "cone": cone,
    "carteira": carteira, "quadro_branco": quadro_branco, "armario": armario, "bebedouro": bebedouro,
    "extintor": extintor, "porta_sala": porta_sala, "vaso_planta": vaso_planta, "relogio": relogio,
    "fita_zebrada": fita_zebrada, "mesa_cantina": mesa_cantina,
}


def build_all():
    out = {}
    for name, fn in SPRITES.items():
        out[name] = fn()
        save(out[name], f"assets/props/{name}.png")
    out["portao"] = portao_sheet()
    save(out["portao"], "assets/props/portao.png")  # 4 frames de 64x36: fechado, abrindo, abrindo, aberto
    return out
