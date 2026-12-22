"""Etapa 6 — Efeitos visuais e animações: indicadores de interação (balões), brilho de pista,
poeira de passos, explosão de coleta."""
from common import Cv, P, hx, shade, save, INK, outline


def bubble():
    c = Cv(16, 16)
    c.rect(1, 1, 14, 11, P["white"]); c.frame(1, 1, 14, 11, INK)
    for (x, y) in ((1, 1), (14, 1), (1, 11), (14, 11)):
        c.px[x, y] = (0, 0, 0, 0)
    c.poly([(6, 11), (9, 11), (7, 14)], P["white"]); c.pt(7, 14, INK); c.pt(6, 12, INK); c.pt(9, 12, INK); c.pt(7, 13, P["white"])
    c.hline(6, 9, 11, P["white"])
    return c


def sheet_of(frames):
    s = Cv(16 * len(frames), 16)
    for i, f in enumerate(frames):
        s.paste(f.img if isinstance(f, Cv) else f, i * 16, 0)
    return s.img


def talk():
    out = []
    for n in (1, 2, 3, 3):
        c = bubble()
        for i in range(n):
            c.rect(4 + i * 3, 6, 5 + i * 3, 7, P["slate"])
        out.append(c)
    return sheet_of(out)


def look():
    out = []
    for f in range(4):
        c = bubble()
        c.ell(4, 3, 9, 8, hx("#8ad0ff"), P["slate"]); c.line(9, 8, 11, 10, P["slate"])
        c.pt(5 + (f % 2), 4, P["white"])
        out.append(c)
    return sheet_of(out)


def alert():
    out = []
    for f in range(4):
        c = bubble()
        col = P["red"] if f % 2 == 0 else hx("#ff7a70")
        c.rect(7, 3, 8, 7, col); c.rect(7, 9, 8, 9, col)
        out.append(c)
    return sheet_of(out)


def lock():
    out = []
    for f in range(4):
        c = bubble()
        c.rect(5, 6, 10, 10, P["yellow"]); c.frame(5, 6, 10, 10, P["orange"]); c.rect(7, 8, 8, 9, P["ink"])
        c.pt(6, 4, P["slate"]); c.pt(9, 4, P["slate"]); c.hline(6, 9, 3, P["slate"]); c.vline(5, 4, 5, P["slate"]); c.vline(10, 4, 5, P["slate"])
        if f == 3:
            c.pt(6, 7, P["white"])
        out.append(c)
    return sheet_of(out)


def sparkle():
    out = []
    for r in (1, 3, 5, 3):
        c = Cv(16, 16)
        cx = cy = 8
        for d in range(-r, r + 1):
            col = P["white"] if abs(d) <= r // 2 else P["yellow"]
            c.pt(cx + d, cy, col); c.pt(cx, cy + d, col)
        c.pt(cx, cy, P["white"])
        if r >= 3:
            for (dx, dy) in ((1, 1), (-1, 1), (1, -1), (-1, -1)):
                c.pt(cx + dx, cy + dy, hx("#fff3a8"))
        out.append(c)
    return sheet_of(out)


def dust():
    s = Cv(8 * 3, 8)
    for i, (r, a) in enumerate(((1, 200), (2, 150), (3, 80))):
        col = (232, 224, 205, a)
        cx, cy = 4 + i * 8, 5
        s.ell(cx - r, cy - r + (1 if r > 1 else 0), cx + r, cy + r, col)
        if i == 2:
            s.pt(cx - 3, cy - 2, (232, 224, 205, 60)); s.pt(cx + 3, cy - 1, (232, 224, 205, 60))
    return s.img


def burst():
    s = Cv(24 * 4, 24)
    import math
    for f in range(4):
        cx, cy = 12 + f * 24, 12
        r = 3 + f * 3
        for k in range(8):
            a = k * math.pi / 4
            x, y = int(cx + math.cos(a) * r), int(cy + math.sin(a) * r)
            col = P["yellow"] if k % 2 == 0 else P["white"]
            s.pt(x, y, col)
            if f < 3:
                s.pt(x + (1 if math.cos(a) > 0.3 else 0), y, col)
        if f < 2:
            s.pt(cx, cy, P["white"]); s.pt(cx - 1, cy, P["yellow"]); s.pt(cx + 1, cy, P["yellow"]); s.pt(cx, cy - 1, P["yellow"]); s.pt(cx, cy + 1, P["yellow"])
    return s.img


def build_all():
    out = {"ind_talk": talk(), "ind_look": look(), "ind_alert": alert(), "ind_lock": lock(),
           "fx_sparkle": sparkle(), "fx_dust": dust(), "fx_burst": burst()}
    for n, im in out.items():
        save(im, f"assets/fx/{n}.png")
    return out
