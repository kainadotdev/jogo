"""Utilitários e paleta mestra do DVD. Toda arte usa estas cores (identidade visual única):
verdes institucionais (IFRN) + tons quentes de Natal/RN (sol, terracota, areia) + azul-marinho de UI."""
import os
import random
from PIL import Image, ImageDraw

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def hx(s):
    s = s.lstrip("#")
    return tuple(int(s[i:i + 2], 16) for i in (0, 2, 4)) + (255,)


def shade(c, f):
    return tuple(max(0, min(255, int(v * f))) for v in c[:3]) + (255,)


def mix(a, b, t):
    return tuple(int(a[i] * (1 - t) + b[i] * t) for i in range(3)) + (255,)


PALETTE = {
    # neutros
    "ink": "#1b1b26", "navy": "#232738", "slate": "#3a4256", "gray": "#5c6275", "silver": "#9aa3b5",
    "mist": "#cdd3df", "white": "#fbfbf5",
    # verdes (instituição + vegetação)
    "g0": "#14301f", "g1": "#1f5a35", "g2": "#2f8a4a", "g3": "#4fbf6a", "g4": "#9be59b", "lime": "#c7f07a",
    # quentes
    "sand": "#e8d4a0", "beige": "#e9dcc0", "beige2": "#c9b690", "terra": "#b5533c", "brick": "#8c3f33",
    "orange": "#f08a24", "yellow": "#f4d04d", "red": "#d9453b", "pink": "#ee7fb0", "tan": "#d9a15b",
    "wood": "#a07548", "wood2": "#6b4a33", "wood3": "#3d2b22",
    # azuis / roxo
    "sky": "#6fb5f0", "blue": "#3b82d6", "blue2": "#2f5fb0", "deep": "#22304f", "purple": "#7c4dc4",
    # pisos
    "asph": "#3b3f4d", "asph2": "#4a4f5e", "walk": "#c9c3b5", "walk2": "#b3ad9e", "paver": "#b85a45",
}
P = {k: hx(v) for k, v in PALETTE.items()}
INK = P["ink"]
CLEAR = (0, 0, 0, 0)


class Cv:
    """Canvas RGBA com primitivas de pixel art."""

    def __init__(self, w, h):
        self.w, self.h = w, h
        self.img = Image.new("RGBA", (w, h), CLEAR)
        self.px = self.img.load()
        self.d = ImageDraw.Draw(self.img)

    def pt(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = c

    def rect(self, x0, y0, x1, y1, c):
        self.d.rectangle([x0, y0, x1, y1], fill=c)

    def frame(self, x0, y0, x1, y1, c):
        self.d.rectangle([x0, y0, x1, y1], outline=c)

    def ell(self, x0, y0, x1, y1, c, out=None):
        self.d.ellipse([x0, y0, x1, y1], fill=c, outline=out)

    def line(self, x0, y0, x1, y1, c):
        self.d.line([x0, y0, x1, y1], fill=c)

    def poly(self, pts, c):
        self.d.polygon(pts, fill=c)

    def hline(self, x0, x1, y, c):
        for x in range(x0, x1 + 1):
            self.pt(x, y, c)

    def vline(self, x, y0, y1, c):
        for y in range(y0, y1 + 1):
            self.pt(x, y, c)

    def paste(self, other, x, y):
        im = other.img if isinstance(other, Cv) else other
        self.img.alpha_composite(im, (x, y))

    def outline(self, color=INK):
        outline(self.img, color)
        return self

    def text(self, x, y, s, c, scale=1):
        draw_text3x5(self, x, y, s, c, scale)


def outline(img, color=INK):
    w, h = img.size
    src = img.copy().load()
    px = img.load()
    for y in range(h):
        for x in range(w):
            if src[x, y][3] == 0:
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    nx, ny = x + dx, y + dy
                    if 0 <= nx < w and 0 <= ny < h and src[nx, ny][3] > 0:
                        px[x, y] = color
                        break
    return img


def speckle(cv, box, colors, density, seed):
    """Pontos aleatórios determinísticos (textura de grama, asfalto, areia...)."""
    rng = random.Random(seed)
    x0, y0, x1, y1 = box
    n = int((x1 - x0 + 1) * (y1 - y0 + 1) * density)
    for _ in range(n):
        cv.pt(rng.randint(x0, x1), rng.randint(y0, y1), rng.choice(colors))


# ---- fonte 3x5 maiúscula (placas, logo, teclas) -----------------------------------
_F3 = {
    "A": "010101111101101", "B": "110101110101110", "C": "011100100100011", "D": "110101101101110",
    "E": "111100110100111", "F": "111100110100100", "G": "011100101101011", "H": "101101111101101",
    "I": "111010010010111", "J": "001001001101010", "K": "101101110101101", "L": "100100100100111",
    "M": "101111111101101", "N": "110101101101101", "O": "010101101101010", "P": "110101110100100",
    "Q": "010101101110011", "R": "110101110101101", "S": "011100010001110", "T": "111010010010010",
    "U": "101101101101111", "V": "101101101101010", "W": "101101111111101", "X": "101101010101101",
    "Y": "101101010010010", "Z": "111001010100111",
    "0": "111101101101111", "1": "010110010010111", "2": "110001010100111", "3": "110001010001110",
    "4": "101101111001001", "5": "111100110001110", "6": "011100111101111", "7": "111001010010010",
    "8": "111101111101111", "9": "111101111001110", " ": "000000000000000", "-": "000000111000000",
    ".": "000000000000010", "!": "010010010000010", "+": "000010111010000", "/": "001001010100100",
    ":": "000010000010000", "?": "110001010000010",
}


def draw_text3x5(cv, x, y, s, color, scale=1):
    cx = x
    for ch in s.upper():
        g = _F3.get(ch)
        if g is None:
            cx += 4 * scale
            continue
        for i, bit in enumerate(g):
            if bit == "1":
                px, py = cx + (i % 3) * scale, y + (i // 3) * scale
                for dx in range(scale):
                    for dy in range(scale):
                        cv.pt(px + dx, py + dy, color)
        cx += 4 * scale
    return cx


def text_width(s, scale=1):
    return len(s) * 4 * scale - scale


def save(img, rel):
    path = os.path.join(ROOT, rel)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    img.save(path)
    return path
