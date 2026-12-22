#!/usr/bin/env python3
"""Finaliza o exterior da portaria (1504x320) SEM refazer o mapa: parte de assets/maps/portaria_base.png
(arte original) e só (1) preenche a área preta à esquerda com o Museu de Minérios + vizinhos + grades
(referência: docs/portaria_referencia_museu.png) e (2) aplica sombreamento discreto (multiplicação por fatores
fixos). Pixels que já tinham arte não são trocados, exceto pelo sombreamento. Saída: assets/maps/portaria.png."""
import os
import random
import numpy as np
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
BASE = os.path.join(ROOT, "assets/maps/portaria_base.png")
OUT = os.path.join(ROOT, "assets/maps/portaria.png")

W, H = 1504, 320
X1 = 415            # último x da área do museu (a guarita começa em 416)
WALL_TOP = 72       # topo (capa) do muro vermelho
GATE = (192, 223)   # vão já existente no muro: vira o portão
BASE_Y = 60         # chão dos prédios (pátio entre prédio e muro)

random.seed(7)
src = np.array(Image.open(BASE).convert("RGB")).astype(int)
was_black = (src.sum(axis=2) == 0)
layer = np.zeros((H, W, 4), dtype=int)   # arte nova (alpha 0/255)


def px(x, y, c):
    if 0 <= x < W and 0 <= y < H:
        layer[y, x] = (c[0], c[1], c[2], 255)


def rect(x0, y0, x1, y1, c):
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            px(x, y, c)


def sh(c, f):
    return tuple(max(0, min(255, int(v * f))) for v in c)


# ---- paleta (da referência + do mapa) --------------------------------------------------------
SKY_T, SKY_B = (118, 176, 226), (190, 222, 244)
YEL, YEL_D, YEL_L = (222, 192, 126), (192, 162, 100), (238, 224, 188)
PINK, PINK_D, PINK_L = (234, 186, 184), (206, 150, 156), (246, 210, 206)
WHT, WHT_D, CAP = (244, 242, 243), (214, 210, 216), (196, 192, 198)
GLASS, FRAME = (62, 66, 80), (236, 234, 238)
COURT = (112, 108, 116)
BAR, BAR_D, BAR_L = (176, 62, 104), (128, 40, 76), (214, 110, 144)

# 1) céu (gradiente com leve pontilhado) -----------------------------------------------------
for y in range(0, 62):
    t = min(1.0, y / 48)
    for x in range(0, X1 + 1):
        c = tuple(int(SKY_T[i] * (1 - t) + SKY_B[i] * t) for i in range(3))
        if (x + y) % 2 == 0 and 0.35 < t < 0.65:
            c = sh(c, 0.985)
        px(x, y, c)
for cx, cy in ((40, 6), (330, 14), (150, 3)):   # nuvenzinhas
    for dx, dy, w in ((0, 0, 14), (-3, 1, 20), (2, 2, 16)):
        rect(cx + dx, cy + dy, cx + dx + w, cy + dy, (238, 246, 252))

# 2) copa de árvore ao fundo (reaproveita a textura da copa existente em x>=992) --------------------
canopy = src[0:30, 1000:1115]
for x in range(300, X1 + 1):
    depth = 14 + int(7 * np.sin(x * 0.21) + 4 * np.sin(x * 0.53))
    if x > 392:
        depth += (x - 392) // 3
    for y in range(0, depth):
        px(x, y, tuple(canopy[y % 30, (x - 300) % 115]))

# 3) prédio vizinho à esquerda (amarelo + marquise branca) -------------------------------------
rect(0, 8, 169, BASE_Y, YEL)
rect(0, 8, 169, 9, YEL_L)
rect(0, 10, 169, 11, YEL_D)
rect(0, 12, 60, 17, (226, 228, 232))        # marquise
rect(0, 18, 60, 19, (150, 152, 160))
for x in range(0, 61, 4):
    px(x, 14, (200, 202, 208))
for wx in (112, 142):                        # janelas
    rect(wx, 25, wx + 22, 37, FRAME)
    rect(wx + 1, 26, wx + 21, 36, GLASS)
    rect(wx + 11, 26, wx + 11, 36, FRAME)
    rect(wx + 1, 26, wx + 21, 27, (90, 98, 116))
rect(0, 28, 169, 30, YEL_D)                  # sombra da laje sobre a parede
for x in range(0, 170):
    if x % 2 == 0:
        px(x, 31, YEL_D)

# 4) museu: ala branca, torre rosa, bloco principal, muro lateral ----------------------------
rect(170, 22, 206, BASE_Y, WHT)
rect(170, 20, 206, 22, CAP)
rect(170, 31, 206, 34, PINK)
rect(170, 45, 206, 48, (196, 40, 44))        # faixa vermelha
rect(200, 22, 206, BASE_Y, WHT_D)

rect(257, 14, 346, BASE_Y, WHT)              # bloco principal
rect(257, 12, 346, 14, CAP)
rect(257, 22, 346, 25, PINK)
rect(257, 25, 346, 26, PINK_D)
rect(330, 14, 346, BASE_Y, WHT_D)            # lado na sombra
for (wx0, wy0, wx1, wy1) in ((287, 28, 316, 37), (289, 48, 316, 57)):
    rect(wx0, wy0, wx1, wy1, FRAME)
    rect(wx0 + 1, wy0 + 1, wx1 - 1, wy1 - 1, GLASS)
    rect((wx0 + wx1) // 2, wy0 + 1, (wx0 + wx1) // 2, wy1 - 1, FRAME)
    rect(wx0, wy1 + 1, wx1, wy1 + 1, WHT_D)  # peitoril
rect(347, 24, 372, BASE_Y, WHT)               # anexo baixo à direita
rect(347, 22, 372, 24, CAP)
rect(347, 33, 372, 34, PINK_D)
rect(347, 44, 354, 47, (196, 40, 44))

rect(207, 4, 256, BASE_Y, PINK)              # torre rosa (cilíndrica)
rect(207, 2, 256, 4, PINK_L)
rect(207, 4, 209, BASE_Y, PINK_L)
rect(246, 4, 256, BASE_Y, PINK_D)
rect(243, 4, 245, BASE_Y, sh(PINK, 0.96))
for y in range(4, BASE_Y + 1):
    px(207, y, sh(PINK_L, 0.97))
# banner do museu (pôster escuro com cristal, mão e texto)
rect(213, 12, 235, 52, (26, 20, 24))
rect(213, 12, 235, 12, (80, 70, 74))
rect(220, 16, 229, 28, (120, 190, 176))
rect(222, 17, 226, 24, (170, 224, 206))
rect(223, 26, 228, 33, (214, 168, 134))
rect(222, 30, 230, 34, (196, 150, 118))
for i, (ty, w) in enumerate(((37, 14), (40, 12), (43, 6))):
    rect(216, ty, 216 + w, ty, (224, 144, 58))
rect(225, 43, 233, 43, (240, 236, 232))
rect(216, 46, 232, 52, (246, 246, 242))
rect(218, 48, 224, 50, (52, 150, 84))
rect(226, 48, 230, 50, (232, 200, 60))
rect(213, 12, 213, 52, (60, 50, 56))
rect(207, 60, 256, 60, PINK_D)

rect(373, 22, X1, BASE_Y, YEL)                # muro amarelo até a guarita
rect(373, 20, X1, 22, YEL_L)
rect(373, 22, X1, 24, YEL_D)
for x in range(380, X1, 6):                   # frestas de ventilação
    rect(x, 40, x + 3, 40, YEL_D)
    rect(x, 42, x + 3, 42, YEL_D)
rect(405, 22, X1, BASE_Y, YEL_D)

# 5) pátio (chão atrás da grade) ---------------------------------------------------------------
for y in range(BASE_Y + 1, WALL_TOP):
    for x in range(96, X1 + 1):
        n = random.randint(-3, 3)
        px(x, y, tuple(max(0, min(255, v + n)) for v in COURT))
for x in range(96, X1 + 1):
    px(x, BASE_Y + 1, sh(COURT, 0.78))      # sombra de contato dos prédios
    px(x, BASE_Y + 2, sh(COURT, 0.88))
# sombra da torre no pátio (luz à esquerda -> cai para a direita)
rect(257, BASE_Y + 3, 266, BASE_Y + 5, sh(COURT, 0.86))

# 6) grades: sobre o muro branco (x<96) e sobre o muro vermelho (x 96..415) ------------------
def fence(x0, x1, ytop, ybot, skip=None):
    rail1, rail2 = ytop + 2, ytop + (ybot - ytop) // 2
    for x in range(x0, x1 + 1):
        if skip and skip[0] <= x <= skip[1]:
            continue
        if (x - x0) % 4 == 0:
            for y in range(ytop, ybot + 1):
                px(x, y, BAR if y > ytop else BAR_L)
            px(x, ytop - 1, BAR_L)             # ponta da barra
            px(x + 1, ybot, BAR_D) if (x + 1) <= x1 else None
        # sombra da barra no pátio/parede (1px à direita)
    for rail in (rail1, rail2):
        for x in range(x0, x1 + 1):
            if skip and skip[0] <= x <= skip[1]:
                continue
            px(x, rail, BAR_D); px(x, rail + 1, BAR)
fence(0, 95, 18, 31)
fence(96, X1, 44, WALL_TOP - 1, skip=GATE)
# sombra projetada das barras sobre o pátio (somente onde há pátio)
for x in range(96, X1 + 1):
    if (x - 96) % 4 == 2 and not (GATE[0] <= x <= GATE[1]):
        for y in range(BASE_Y + 3, WALL_TOP):
            if layer[y, x, 3]:
                layer[y, x, :3] = [int(v * 0.86) for v in layer[y, x, :3]]
# pilares nas pontas e junto ao portão
for xp in (96, 192, 223, X1 - 1):
    rect(xp, 42, xp + 1, WALL_TOP - 1, BAR_D)
    px(xp, 41, BAR_L); px(xp + 1, 41, BAR_L)

# 7) portão no vão do muro (x192..223, y72..95) ------------------------------------------------
gx0, gx1 = GATE
rect(gx0, WALL_TOP, gx1, 95, (52, 50, 58))          # piso do vão
for y in range(WALL_TOP, 96):
    for x in range(gx0, gx1 + 1):
        if (x - gx0) % 3 == 1:
            px(x, y, BAR if y % 2 else BAR_D)
for y in (WALL_TOP + 3, 84, 93):
    rect(gx0, y, gx1, y, BAR_D)
for i in range(0, 24):                              # trave diagonal
    px(gx0 + 4 + i, WALL_TOP + 4 + i // 1 if WALL_TOP + 4 + i < 94 else 93, BAR_L)
rect(gx0, WALL_TOP, gx0 + 1, 95, (120, 22, 26))      # batentes de azulejo vermelho
rect(gx1 - 1, WALL_TOP, gx1, 95, (120, 22, 26))
rect(gx0, WALL_TOP - 1, gx1, WALL_TOP - 1, CAP)
px(gx0 + 12, 86, (240, 210, 70)); px(gx0 + 13, 86, (240, 210, 70))   # trinco

# ---- composição: nova arte só onde o mapa era preto -----------------------------------------
out = src.copy()
mask = was_black & (layer[:, :, 3] > 0)
mask[:, X1 + 1:] = False
out[mask] = layer[mask][:, :3]

# 8) sombreamento discreto (multiplicadores fixos; mantém a paleta) --------------------------
def darken(x0, y0, x1, y1, f, skip_yellow=True):
    for y in range(y0, min(y1 + 1, H)):
        for x in range(x0, min(x1 + 1, W)):
            r, g, b = out[y, x]
            if skip_yellow and r > 150 and g > 115 and b < 70:
                continue                             # piso tátil amarelo fica intacto
            out[y, x] = (int(r * f), int(g * f), int(b * f))

# muro/grade projeta sombra na calçada (ao longo de todo o mapa) e na face do muro
for i, f in enumerate((0.74, 0.82, 0.90, 0.96)):
    darken(0, 96 + i, W - 1, 96 + i, f)
darken(96, 73, X1, 74, 0.86)                          # sombra da grade na face do muro
darken(GATE[0], 73, GATE[1], 74, 0.9)
# cobertura da portaria: sombra sobre blocos azuis, listras e pavimento central
darken(608, 63, 625, 68, 0.80, False); darken(975, 63, 992, 68, 0.80, False)
for i, f in enumerate((0.80, 0.88, 0.95)):
    darken(626, 96 + 4 + i, 974, 96 + 4 + i, f)
# guarita: beiral escurece a fachada e tapete sofre sombra do beiral
darken(416, 33, 543, 36, 0.88, False)
darken(400, 96, 543, 101, 0.90)
# transição calçada -> rua: sombra de meio-fio na rua
for i, f in enumerate((0.72, 0.82, 0.91)):
    darken(0, 190 + i, W - 1, 190 + i, f)
# cones e placas azuis: sombrinha
for cx, cy in ((594, 160), (1010, 160)):
    darken(cx - 3, cy, cx + 4, cy + 1, 0.78, False)
for bx in (626, 960):
    darken(bx + 1, 146, bx + 15, 147, 0.80, False)

img = Image.fromarray(out.astype("uint8"), "RGB").convert("RGBA")
assert img.size == (W, H)
img.save(OUT)
print("portaria exterior gerada:", OUT)
