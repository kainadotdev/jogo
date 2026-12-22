"""Fonte bitmap própria 'DVD Pixel' (maiúsculas 5x7, minúsculas com x-height 5, acentos do português).
Gera assets/ui/fonts/dvd_pixel.fnt + .png (formato BMFont, importado nativamente pelo Godot)."""
import os
from PIL import Image
from common import ROOT, save

# (linha inicial, linhas separadas por '/'). Linha 0 = topo da maiúscula; baseline após a linha 6.
G = {}


def add(ch, start, rows):
    G[ch] = (start, rows.split("/"))


UP = {
    "A": ".###./#...#/#...#/#####/#...#/#...#/#...#", "B": "####./#...#/#...#/####./#...#/#...#/####.",
    "C": ".####/#..../#..../#..../#..../#..../.####", "D": "####./#...#/#...#/#...#/#...#/#...#/####.",
    "E": "#####/#..../#..../####./#..../#..../#####", "F": "#####/#..../#..../####./#..../#..../#....",
    "G": ".####/#..../#..../#.###/#...#/#...#/.###.", "H": "#...#/#...#/#...#/#####/#...#/#...#/#...#",
    "I": "###/.#./.#./.#./.#./.#./###", "J": "..###/...#./...#./...#./...#./#..#./.##..",
    "K": "#...#/#..#./#.#../##.../#.#../#..#./#...#", "L": "#..../#..../#..../#..../#..../#..../#####",
    "M": "#...#/##.##/#.#.#/#.#.#/#...#/#...#/#...#", "N": "#...#/##..#/#.#.#/#..##/#...#/#...#/#...#",
    "O": ".###./#...#/#...#/#...#/#...#/#...#/.###.", "P": "####./#...#/#...#/####./#..../#..../#....",
    "Q": ".###./#...#/#...#/#...#/#.#.#/#..#./.##.#", "R": "####./#...#/#...#/####./#.#../#..#./#...#",
    "S": ".####/#..../#..../.###./....#/....#/####.", "T": "#####/..#../..#../..#../..#../..#../..#..",
    "U": "#...#/#...#/#...#/#...#/#...#/#...#/.###.", "V": "#...#/#...#/#...#/#...#/#...#/.#.#./..#..",
    "W": "#...#/#...#/#...#/#.#.#/#.#.#/##.##/#...#", "X": "#...#/#...#/.#.#./..#../.#.#./#...#/#...#",
    "Y": "#...#/#...#/.#.#./..#../..#../..#../..#..", "Z": "#####/....#/...#./..#../.#.../#..../#####",
}
for k, v in UP.items():
    add(k, 0, v)
DIG = {
    "0": ".###./#...#/#..##/#.#.#/##..#/#...#/.###.", "1": "..#../.##../..#../..#../..#../..#../.###.",
    "2": ".###./#...#/....#/...#./..#../.#.../#####", "3": "####./....#/....#/.###./....#/....#/####.",
    "4": "...#./..##./.#.#./#..#./#####/...#./...#.", "5": "#####/#..../####./....#/....#/#...#/.###.",
    "6": ".###./#..../#..../####./#...#/#...#/.###.", "7": "#####/....#/...#./..#../.#.../.#.../.#...",
    "8": ".###./#...#/#...#/.###./#...#/#...#/.###.", "9": ".###./#...#/#...#/.####/....#/....#/.###.",
}
for k, v in DIG.items():
    add(k, 0, v)
LOW = {  # (start, rows)
    "a": (2, ".###./....#/.####/#...#/.####"), "b": (0, "#..../#..../####./#...#/#...#/#...#/####."),
    "c": (2, ".###./#...#/#..../#...#/.###."), "d": (0, "....#/....#/.####/#...#/#...#/#...#/.####"),
    "e": (2, ".###./#...#/#####/#..../.####"), "f": (0, "..##./.#..#/.#.../###../.#.../.#.../.#..."),
    "g": (2, ".####/#...#/#...#/#...#/.####/....#/.###."), "h": (0, "#..../#..../#.##./##..#/#...#/#...#/#...#"),
    "i": (0, "#/././##/.#/.#/.#/.#".replace("/./", "/ /")), "j": (0, "..#/ /..#/..#/..#/..#/..#/..#/##."),
    "k": (0, "#..../#..../#..#./#.#../##.../#.#../#..#."), "l": (0, "##../.#../.#../.#../.#../.#../.##."),
    "m": (2, "##.#./#.#.#/#.#.#/#.#.#/#.#.#"), "n": (2, "#.##./##..#/#...#/#...#/#...#"),
    "o": (2, ".###./#...#/#...#/#...#/.###."), "p": (2, "####./#...#/#...#/#...#/####./#..../#...."),
    "q": (2, ".####/#...#/#...#/#...#/.####/....#/....#"), "r": (2, "#.##./##..#/#..../#..../#...."),
    "s": (2, ".####/#..../.###./....#/####."), "t": (1, ".#.../###../.#.../.#.../.#..#/..##."),
    "u": (2, "#...#/#...#/#...#/#..##/.##.#"), "v": (2, "#...#/#...#/#...#/.#.#./..#.."),
    "w": (2, "#...#/#...#/#.#.#/#.#.#/.#.#."), "x": (2, "#...#/.#.#./..#../.#.#./#...#"),
    "y": (2, "#...#/#...#/#...#/.####/....#/#...#/.###."), "z": (2, "#####/...#./..#../.#.../#####"),
}
for k, (s, r) in LOW.items():
    add(k, s, r)
# 'i' com ponto na linha 0 e haste a partir da linha 2; 'ı' sem ponto
add("i", 0, "#/ /#/#/#/#/#")
add("\u0131", 2, "#/#/#/#/#")
P = {
    ".": (6, "#"), ",": (6, "#/#"), ":": (3, "#/ /#"), ";": (3, "#/ /#/#"), "!": (0, "#/#/#/#/#/ /#"),
    "?": (0, ".###./#...#/....#/...#./..#../ /..#.."), "-": (3, "###"), "_": (7, "#####"),
    "+": (3, ".#./###/.#."), "=": (3, "#####/ /#####"), "(": (0, "..#/.#./#../#../#../.#./..#"),
    ")": (0, "#../.#./..#/..#/..#/.#./#.."), "[": (0, "##/#./#./#./#./#./##"), "]": (0, "##/.#/.#/.#/.#/.#/##"),
    "/": (0, "....#/....#/...#./..#../.#.../#..../#...."), "%": (0, "##..#/##.#./...#./..#../.#.#./#..##/#..##"),
    "'": (0, "#/#"), "\"": (0, "#.#/#.#"), "*": (2, "#.#/.#./#.#"), "<": (1, "..#/.#./#../.#./..#"),
    ">": (1, "#../.#./..#/.#./#.."), "\u00b7": (4, "#"), "\u2022": (3, ".#./###/.#."), "\u2026": (6, "#.#.#"),
    "\u2014": (3, "#####"), "\u2013": (3, "###"), "\u201c": (0, "#.#/#.#"), "\u201d": (0, "#.#/#.#"),
    "\u2018": (0, "#/#"), "\u2019": (0, "#/#"), "\u00b0": (0, ".#./#.#/.#."), "&": (0, ".##../#..#./.##../#..#./#...#/#..#./.##.#"),
    "#": (0, ".#.#./#####/.#.#./.#.#./#####/.#.#."),
}
for k, (s, r) in P.items():
    add(k, s, r)

ACCENTS = {  # (linhas relativas ao topo do acento)
    "acute": ["..#", ".#."], "grave": ["#..", ".#."], "circ": [".#.", "#.#"], "tilde": [".#.#", "#.#."],
    "diaer": [" ", "#.#"],
}
ACC = {"á": ("a", "acute"), "à": ("a", "grave"), "â": ("a", "circ"), "ã": ("a", "tilde"), "ä": ("a", "diaer"),
       "é": ("e", "acute"), "ê": ("e", "circ"), "í": ("\u0131", "acute"), "ó": ("o", "acute"), "ô": ("o", "circ"),
       "õ": ("o", "tilde"), "ú": ("u", "acute"), "ü": ("u", "diaer"), "ç": ("c", "cedil"),
       "Á": ("A", "acute"), "À": ("A", "grave"), "Â": ("A", "circ"), "Ã": ("A", "tilde"), "É": ("E", "acute"),
       "Ê": ("E", "circ"), "Í": ("I", "acute"), "Ó": ("O", "acute"), "Ô": ("O", "circ"), "Õ": ("O", "tilde"),
       "Ú": ("U", "acute"), "Ç": ("C", "cedil")}
CELL_H = 11     # linhas 0-1 acento de maiúscula, 2-8 corpo, 9-10 descendentes
BASELINE = 9
LINE_H = 12
OFF = 2         # a linha 0 do glifo base fica na linha 2 da célula


def glyph_bitmap(ch):
    """Retorna (set de (x,y), largura) na célula CELL_H."""
    if ch in ACC:
        base, acc = ACC[ch]
        pts, w = glyph_bitmap(base)
        is_cap = ch.isupper()
        if acc == "cedil":
            for (x, y) in [(2, 9), (1, 10)]:
                pts.add((x, y))
            return pts, w
        rows = ACCENTS[acc]
        aw = max(len(r) for r in rows)
        w2 = max(w, aw)
        shift = (w2 - w) // 2
        pts = {(x + shift, y) for x, y in pts}
        ox = (w2 - aw + 1) // 2
        # maiúscula: acento nas linhas 0-1; minúscula: linhas 2-3 (acima do x-height que começa na 4)
        oy = 0 if is_cap else 2
        for ry, row in enumerate(rows):
            for rx, c in enumerate(row):
                if c == "#":
                    pts.add((ox + rx, oy + ry))
        return pts, w2
    if ch not in G:
        raise KeyError(f"glifo ausente: {ch!r}")
    start, rows = G[ch]
    pts = set()
    w = 1
    for ry, row in enumerate(rows):
        for rx, c in enumerate(row):
            if c == "#":
                pts.add((rx, OFF + start + ry))
                w = max(w, rx + 1)
    return pts, w


ALL_CHARS = sorted(set(list(G.keys()) + list(ACC.keys())) - {"\u0131"})


def glyph_image(ch):
    pts, w = glyph_bitmap(ch)
    im = Image.new("RGBA", (max(w, 1), CELL_H), (0, 0, 0, 0))
    for x, y in pts:
        if 0 <= y < CELL_H:
            im.putpixel((x, y), (255, 255, 255, 255))
    return im, w


def advance(ch, w):
    return 3 if ch == " " else w + 1


def build_bmfont(outdir="assets/ui/fonts", name="dvd_pixel"):
    chars = [" "] + ALL_CHARS
    chars = sorted(set(chars), key=ord)
    atlas = Image.new("RGBA", (256, 128), (0, 0, 0, 0))
    x = y = 0
    lines = []
    for ch in chars:
        im, w = glyph_image(ch) if ch != " " else (Image.new("RGBA", (1, CELL_H)), 2)
        if x + im.width + 1 > 256:
            x = 0
            y += CELL_H + 1
        atlas.paste(im, (x, y))
        lines.append(f"char id={ord(ch)} x={x} y={y} width={im.width} height={CELL_H} xoffset=0 yoffset=0 xadvance={advance(ch, w)} page=0 chnl=15")
        x += im.width + 1
    save(atlas, f"{outdir}/{name}.png")
    header = (f'info face="DVD Pixel" size=11 bold=0 italic=0 charset="" unicode=1 stretchH=100 smooth=0 aa=0 padding=0,0,0,0 spacing=1,1\n'
              f'common lineHeight={LINE_H} base={BASELINE} scaleW=256 scaleH=128 pages=1 packed=0\n'
              f'page id=0 file="{name}.png"\nchars count={len(chars)}\n')
    path = os.path.join(ROOT, outdir, f"{name}.fnt")
    with open(path, "w", encoding="utf-8") as f:
        f.write(header + "\n".join(lines) + "\n")
    return chars


def render(text, color=(255, 255, 255, 255), bg=(0, 0, 0, 0)):
    """Renderiza texto com a fonte (para prévia)."""
    im = Image.new("RGBA", (sum(advance(c, glyph_image(c)[1] if c != ' ' else 2) for c in text) + 2, CELL_H + 1), bg)
    x = 0
    for c in text:
        if c == " ":
            x += 3
            continue
        g, w = glyph_image(c)
        tinted = Image.new("RGBA", g.size, color)
        tinted.putalpha(g.split()[3])
        im.alpha_composite(tinted, (x, 0))
        x += advance(c, w)
    return im
