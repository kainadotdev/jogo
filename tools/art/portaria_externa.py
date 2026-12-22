#!/usr/bin/env python3
"""Exterior da portaria: parte de assets/maps/portaria_final_original.png (arte do projeto) e (1) separa o céu
(pixels do céu ficam transparentes; as nuvens animadas passam ATRÁS do mapa, então nunca cobrem prédios);
(2) gera assets/maps/ceu.png (gradiente); (3) redesenha SÓ a região da entrada (guarita, porta de vidro, rampa,
piso tátil, soleira e sombras). Saída: assets/maps/portaria_final.png (1504x320, mesmas coordenadas)."""
import os, sys
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import ROOT

SRC = os.path.join(ROOT, "assets/maps/portaria_final_original.png")
OUT = os.path.join(ROOT, "assets/maps/portaria_final.png")
SKY_W, SKY_H = 416, 36
rng = np.random.default_rng(3)


def sky_mask(a):
    r, g, b = a[..., 0].astype(int), a[..., 1].astype(int), a[..., 2].astype(int)
    blue = (b > r + 25) & (b > g + 5) & (b > 170)
    blue[SKY_H:, :] = False; blue[:, SKY_W:] = False
    pad = np.zeros((blue.shape[0] + 1, blue.shape[1]), bool); pad[1:] = blue; pad[0, :SKY_W] = True
    filled = ndi.binary_fill_holes(pad)[1:]
    cloud = filled & ~blue
    cloud[:14, 276:296] = False                       # antena (parte do prédio) continua opaca
    return blue | cloud


def ceu(a, mask):
    r, g, b = a[..., 0].astype(int), a[..., 1].astype(int), a[..., 2].astype(int)
    pure = (b > r + 25) & (b > g + 5) & (b > 170)
    out = np.zeros((SKY_H, SKY_W, 4), np.uint8)
    last = (118, 176, 226)
    for y in range(SKY_H):
        sel = pure[y, :SKY_W]
        if sel.sum() > 8:
            last = tuple(int(np.median(a[y, :SKY_W][sel][:, c])) for c in range(3))
        out[y, :, :3] = last; out[y, :, 3] = 255
    Image.fromarray(out).save(os.path.join(ROOT, "assets/maps/ceu.png"))


def paint_entrance(a):
    """a: RGBA uint8 (H,W,4). Redesenho coerente da entrada principal (x 384–612, y 30–192)."""
    H, W = a.shape[:2]
    def R(x0, y0, x1, y1, c, al=255):
        a[y0:y1 + 1, x0:x1 + 1] = (*c, al)
    def noise(x0, y0, x1, y1, amt=3):
        n = rng.integers(-amt, amt + 1, (y1 - y0 + 1, x1 - x0 + 1, 1))
        a[y0:y1 + 1, x0:x1 + 1, :3] = np.clip(a[y0:y1 + 1, x0:x1 + 1, :3].astype(int) + n, 0, 255)
    # ---- fachada da guarita (x 416–545, y 36–95): reboco claro, beiral, rodapé e janela de atendimento
    PL, PL2, TAN, TAN2 = (214, 212, 220), (190, 188, 198), (200, 168, 112), (166, 134, 88)
    R(416, 36, 545, 95, PL); noise(416, 36, 545, 95, 2)
    R(416, 36, 545, 43, (150, 150, 156)); R(416, 36, 545, 37, (186, 186, 192)); R(416, 43, 545, 45, (112, 112, 120))   # beiral
    R(416, 46, 545, 47, (236, 234, 240))
    for x in range(423, 540, 22): R(x, 48, x, 90, PL2)                                                              # juntas verticais
    R(416, 86, 545, 91, (170, 168, 178)); R(416, 86, 545, 86, (232, 230, 236)); R(416, 92, 545, 95, (92, 90, 100))     # rodapé
    for x0, x1 in ((416, 422), (539, 545)):                                                                         # quinas de pedra
        R(x0, 36, x1, 95, TAN); R(x0, 36, x0, 95, (226, 196, 140)); R(x1, 36, x1, 95, TAN2)
    wx0, wy0, wx1, wy1 = 446, 52, 514, 82                                                                           # janela
    R(wx0 - 3, wy0 - 3, wx1 + 3, wy1 + 3, (236, 234, 240)); R(wx0 - 3, wy1 + 3, wx1 + 3, wy1 + 5, (150, 148, 160))
    R(wx0, wy0, wx1, wy1, (70, 86, 112))
    for y in range(wy0, wy1 + 1):
        t = (y - wy0) / (wy1 - wy0); R(wx0, y, wx1, y, (int(86 + 50 * (1 - t)), int(112 + 60 * (1 - t)), int(150 + 50 * (1 - t))))
    R(wx0, wy0, wx1, wy0 + 1, (60, 74, 98)); R(wx0 + 33, wy0, wx0 + 35, wy1, (236, 234, 240))                       # montante central
    for k in range(6):                                                                                              # reflexos diagonais
        for i in range(10): 
            x, y = wx0 + 6 + k * 2 + i, wy1 - 3 - i
            if wx0 <= x <= wx1 and wy0 <= y <= wy1: a[y, x] = (196, 222, 244, 255)
    R(wx0, wy1 - 5, wx1, wy1, (54, 64, 84)); R(wx0 + 4, wy1 - 4, wx1 - 4, wy1 - 3, (170, 150, 120))                   # balcão visto por dentro
    R(528, 60, 534, 66, (60, 180, 100)); R(529, 61, 533, 65, (110, 230, 150))                                        # luzinha de status
    # ---- porta de vidro dupla (x 548–606, y 38–95)
    dx0, dx1, dy0, dy1 = 548, 606, 38, 95
    R(dx0 - 2, dy0 - 3, dx1 + 2, dy1, (88, 90, 100)); R(dx0 - 2, dy0 - 3, dx1 + 2, dy0 - 2, (186, 188, 196))
    R(dx0, dy0, dx1, dy1, (64, 70, 84))
    R(dx0 + 1, dy0 + 1, dx1 - 1, dy0 + 10, (96, 126, 160))                                                          # bandeira
    for x0, x1 in ((dx0 + 2, dx0 + 27), (dx0 + 31, dx1 - 2)):
        R(x0, dy0 + 13, x1, dy1 - 7, (110, 146, 182))
        for y in range(dy0 + 13, dy1 - 6):
            t = (y - dy0 - 13) / (dy1 - dy0 - 20); R(x0, y, x1, y, (int(124 - 30 * t), int(162 - 30 * t), int(198 - 30 * t)))
        for i in range(12): 
            for off in (4, 12):
                x, y = x0 + off + i, dy1 - 12 - i
                if x <= x1 and y >= dy0 + 14: a[y, x] = (206, 230, 248, 255)
        R(x0, dy1 - 6, x1, dy1, (74, 78, 90)); R(x0, dy1 - 6, x1, dy1 - 6, (150, 154, 166))                          # chapa de proteção
        R(x0, dy0 + 13, x0, dy1 - 7, (176, 180, 190)); R(x1, dy0 + 13, x1, dy1 - 7, (176, 180, 190))
    R(dx0 + 28, dy0 + 10, dx0 + 30, dy1, (176, 180, 190)); R(dx0 + 27, dy0 + 36, dx0 + 27, dy0 + 46, (236, 236, 240)); R(dx0 + 31, dy0 + 36, dx0 + 31, dy0 + 46, (236, 236, 240))
    # ---- soleira de concreto e transição calçada → entrada
    R(416, 96, 612, 98, (176, 176, 182)); R(416, 96, 612, 96, (214, 214, 220)); R(416, 98, 612, 98, (120, 120, 130))
    # ---- rampa vermelha (x 400–545, y 99–111): limpa, com chanfro e faixas antiderrapantes
    R(402, 99, 545, 110, (176, 52, 52)); noise(402, 99, 545, 110, 3)
    R(402, 99, 545, 99, (128, 36, 38)); R(402, 110, 545, 110, (208, 86, 82)); R(402, 99, 402, 110, (200, 78, 76)); R(545, 99, 545, 110, (128, 36, 38))
    for x in range(410, 544, 6): R(x, 102, x + 2, 108, (160, 44, 46))
    # ---- piso tátil amarelo, alinhado à rampa (x 384–560, y 111–127 e x 545–606, y 99–111)
    def tactile(x0, y0, x1, y1):
        R(x0, y0, x1, y1, (232, 192, 36))
        for y in range(y0 + 1, y1, 4):
            for x in range(x0 + 1, x1, 4):
                R(x, y, x + 1, y + 1, (250, 224, 96)); R(x + 2, y + 2, x + 2, y + 2, (176, 138, 18))
        R(x0, y0, x1, y0, (186, 150, 22)); R(x0, y1, x1, y1, (170, 134, 20)); R(x0, y0, x0, y1, (210, 174, 30)); R(x1, y0, x1, y1, (170, 134, 20))
    tactile(386, 111, 559, 126); tactile(545, 99, 606, 111); tactile(386, 99, 401, 111)
    # ---- sombras suaves (beiral sobre a parede e parede sobre o piso)
    for i, f in enumerate((0.72, 0.82, 0.9, 0.96)):
        y = 99 + 12 + i
        if y < 130: a[y, 560:640, :3] = (a[y, 560:640, :3] * 1.0).astype(np.uint8)
    for y, f in ((100, 0.88), (101, 0.93)):
        a[y, 403:545, :3] = (a[y, 403:545, :3] * f).astype(np.uint8)


def main():
    a = np.array(Image.open(SRC).convert("RGBA"))
    mask = sky_mask(a)
    ceu(a, mask)
    paint_entrance(a)
    a[mask, 3] = 0
    Image.fromarray(a).save(OUT)
    print("céu transparente:", int(mask.sum()), "px")


if __name__ == "__main__":
    main()
