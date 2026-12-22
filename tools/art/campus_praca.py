#!/usr/bin/env python3
"""Cena do campus logo depois da portaria (referência: capturas do jogo e do Google Earth): praça de piso vermelho-tijolo
com faixas de piso tátil, pátio de areia com árvore e poste, fachada dos fundos da portaria à esquerda (porta de volta),
piso de pedra cinza à direita com faixa amarela e cones. Saída: assets/maps/campus_praca.png (640x420)."""
import os, sys, math
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import ROOT
W, H = 640, 420
rng = np.random.default_rng(8)
yy, xx = np.mgrid[0:H, 0:W]
a = np.zeros((H, W, 3), float)
def noise(m): return rng.normal(0, m, (H, W))
def box(x0, y0, x1, y1): return (xx >= x0) & (xx < x1) & (yy >= y0) & (yy < y1)
def put(m, col): a[m] = col
# ---- base: calçada de concreto cinza
a[:] = np.array([150, 150, 154]) + noise(3)[..., None]
# ---- praça de tijolo (x 184..408)
m = box(184, 0, 408, H)
g = ((xx % 16 == 0) | (yy % 16 == 0))
col = np.array([150, 88, 90]) + noise(3)[..., None]
col = np.where(g[..., None], np.array([126, 68, 72]), col)
col = np.where(((xx % 16 == 1) & ~g)[..., None] | ((yy % 16 == 1) & ~g)[..., None], col * 1.06, col)
a[m] = col[m]
# manchas/folhas secas (discretas)
for _ in range(40):
    x, y = rng.integers(190, 400), rng.integers(4, H - 4)
    a[y, x] = (118, 108, 56); a[y + 1, x + 1] = (96, 88, 44)
# ---- piso tátil amarelo nas bordas da praça
for x0 in (184, 400):
    m = box(x0, 0, x0 + 8, H)
    ty, tx = yy % 4, xx % 4
    c = np.array([232, 192, 36]) + noise(2)[..., None]
    c = np.where(((tx == 1) & (ty == 1))[..., None], np.array([252, 226, 100]), c)
    c = np.where(((tx == 0) | (ty == 0))[..., None], c * 0.82, c)
    a[m] = c[m]
# ---- pátio de areia à esquerda (x 96..184) com meio-fio
m = box(96, 0, 184, 300)
a[m] = (np.array([232, 214, 160]) + noise(4)[..., None])[m]
for _ in range(500):
    x, y = rng.integers(96, 184), rng.integers(0, 300); a[y, x] = (210, 190, 134)
put(box(176, 0, 184, 300), (92, 90, 96)); put(box(176, 0, 177, 300), (140, 138, 146))   # meio-fio entre areia e praça
# ---- canteiro/muro de tijolinho (baixo à esquerda)
for y in range(300, 340):
    for x in range(0, 184):
        by = (y - 300) // 6; bx = (x + (by % 2) * 6) // 12
        c = (150, 100, 72) if ((y - 300) % 6 and (x + (by % 2) * 6) % 12) else (104, 70, 52)
        a[y, x] = np.array(c) + ((bx * 7 + by * 3) % 5 - 2) * 3
put(box(0, 340, 184, 342), (80, 60, 48))
# ---- piso de concreto liso (patamar sudoeste)
m = box(0, 342, 184, H); a[m] = (np.array([170, 172, 168]) + noise(3)[..., None])[m]
put(box(0, 342, 184, 344), (126, 128, 124))
# ---- fachada dos fundos da portaria (x 0..96, y 140..262): parede branca, janelas, beiral cinza e porta
put(box(0, 130, 96, 146), (118, 122, 132))
for y in range(130, 146):
    if y % 3 == 0: a[y, 0:96] = (96, 100, 112)
put(box(0, 146, 96, 262), (236, 238, 244)); a[146:262, 0:96] += noise(2)[146:262, 0:96, None]
put(box(0, 146, 96, 148), (190, 192, 204)); put(box(0, 258, 96, 262), (168, 170, 182)); put(box(94, 146, 96, 262), (176, 178, 190))
for wy in (160, 214):
    put(box(14, wy, 46, wy + 26), (60, 66, 80)); put(box(16, wy + 2, 44, wy + 24), (74, 124, 150)); put(box(29, wy + 2, 31, wy + 24), (60, 66, 80))
    put(box(16, wy + 2, 44, wy + 8), (118, 168, 192)); put(box(12, wy + 26, 48, wy + 28), (170, 172, 184))
# porta (x 80..96, y 194..230): batente, vidro, maçaneta
put(box(78, 192, 98, 232), (70, 74, 88)); put(box(81, 195, 95, 229), (86, 140, 168)); put(box(81, 195, 95, 205), (124, 176, 202)); put(box(87, 195, 89, 229), (70, 74, 88))
put(box(92, 212, 94, 218), (230, 230, 236)); put(box(76, 230, 100, 234), (170, 172, 184))                         # soleira
# telhado do prédio ao norte (x 0..88, y 0..124)
put(box(0, 0, 88, 124), (116, 122, 138))
for y in range(0, 124, 5): a[y:y + 1, 0:88] = (84, 90, 106); a[y + 1:y + 2, 0:88] = (140, 146, 162)
put(box(0, 122, 88, 130), (98, 100, 112)); put(box(86, 0, 88, 124), (72, 76, 90))
# ---- pedra cinza à direita (x 416..640): lajes grandes, faixa amarela e linha vermelha
for y in range(H):
    for x in range(416, W):
        by = y // 20; bx = (x + (by % 2) * 22) // 44
        edge = (y % 20 in (0, 19)) or ((x + (by % 2) * 22) % 44 in (0, 43))
        base = 158 + ((bx * 5 + by * 3) % 5 - 2) * 3
        a[y, x] = (96, 96, 102) if edge else (base, base, base + 4)
put(box(416, 0, 418, H), (200, 36, 40))                                       # linha vermelha
put(box(568, 0, 576, H), (222, 184, 40)); put(box(568, 0, 569, H), (252, 226, 100))   # faixa amarela
# ---- árvore + poste + plantas em vaso
def tree(cx, cy, r):
    d = np.hypot(xx - cx, yy - cy); m = d < r
    lit = np.clip(((xx - cx) * -0.7 + (yy - cy) * -0.7) / r, -1, 1)
    c = np.stack([30 + lit * 16, 92 + lit * 44, 46 + lit * 16], -1)
    a[m] = c[m]; a[m & (d >= r - 1.5)] = (16, 54, 30)
sh = np.hypot(xx - 150, yy - 72) < 20; a[sh & (a.sum(2) > 300)] *= 0.82
tree(140, 62, 17)
put(box(135, 106, 139, 114), (36, 34, 40)); put(box(136, 84, 138, 106), (50, 50, 58)); put(box(132, 80, 142, 84), (250, 236, 170))   # poste
def pot(cx, cy):
    put(box(cx - 7, cy - 6, cx + 7, cy + 4), (170, 112, 40)); put(box(cx - 7, cy - 6, cx + 7, cy - 4), (210, 150, 60))
    for k in range(12):
        ang = k / 12 * 6.28
        x, y = int(cx + math.cos(ang) * 11), int(cy - 14 + math.sin(ang) * 9)
        put(box(x - 2, y - 2, x + 2, y + 2), (36, 120 + k * 4 % 40, 48))
pot(392, 64); pot(392, 300); pot(200, 380)
# cones laranja
def cone(cx, cy):
    for i in range(12):
        w = 1 + i // 2; put(box(cx - w, cy + i, cx + w + 1, cy + i + 1), (238, 108, 22))
    put(box(cx - 3, cy + 5, cx + 4, cy + 7), (250, 250, 250)); put(box(cx - 5, cy + 12, cx + 6, cy + 14), (50, 40, 30))
cone(448, 372); cone(470, 392)
# ---- sombras suaves do prédio e das árvores
for y in range(262, 270): a[y, 0:96] *= 0.8 + (y - 262) * 0.02
out = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
out.save(os.path.join(ROOT, "assets/maps/campus_praca.png")); print(out.size)
