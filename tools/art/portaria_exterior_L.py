#!/usr/bin/env python3
"""Portaria exterior em L — reconstrução a partir das 45 fotografias (Camera.zip).

Geometria (mundo = pixel do PNG; x para leste, y para o sul; o campus fica a norte do muro e a oeste do gradil):

  TRECHO HORIZONTAL (muro): da quina azul (x 124..160) para o leste — muro branco com faixa vermelha (4 lixeiras),
  prédio ocre de cobertura branca ao fundo, vão com gradil verde, Museu de Minérios (recuado, 250 px antes da guarita),
  muro liso, GUARITA / passagem / muro do letreiro (arte original preservada, x >= 860), pista de paralelepípedo com
  marcações amarelas, blocos de concreto e o pórtico preto e amarelo no extremo leste.
  TRECHO VERTICAL: a calçada vira ao sul na quina e acompanha o gradil verde sobre canteiro vermelho, a ilha do totem
  do IFRN, o pilar de pedra, a RAMPA (superfície de piso inclinada, vista de cima, nervuras azul e branco),
  o prédio branco de janelas verdes, a parede de azulejo azul e a faixa de pedestres.

O trecho x >= 860 do muro (y < 320) vem do PNG original em tools/art/fontes/ (idempotente: sempre redesenha tudo).
Também gera os sprites dos objetos com y-sort e grava o layout (colisões, props) em portaria_exterior_layout.json.
"""
import json
import os
import random
import sys

from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import ROOT, draw_text3x5  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "fontes", "portaria_exterior_original.png")
MAP = os.path.join(ROOT, "assets/maps/portaria_exterior.png")
PROPS = os.path.join(ROOT, "assets/props")
LAYOUT = os.path.join(HERE, "portaria_exterior_layout.json")

OX = 444                      # deslocamento do desenho original (guarita fica em x = 416 + OX = 860)
W, H = 1504 + OX, 960
GUARITA_X = 416 + OX

# ---- trilhos do chão
CAMPUS_X1 = 140               # limite oeste da calçada (gradil/canteiro/rampa/prédios ficam a oeste disso)
SIDEWALK_X1 = 208             # fim da calçada vertical
CURB_X0, CURB_X1 = 208, 224   # meio-fio amarelo vertical
AVE_X1 = 424                  # avenida vertical: x 224..424
FAR_X1 = 472                  # calçada do outro lado
WALL_BASE = 96                # a calçada começa aqui (y)
CURB_Y0, CURB_Y1 = 176, 192
LANE_Y0, LANE_Y1 = 192, 308
ISLAND_Y0, ISLAND_Y1 = 308, 320
ARM_Y1 = 424                  # asfalto da avenida (braço horizontal): y 320..424

# ---- paleta
WH, WH_J, WH_S = (239, 241, 247), (200, 208, 224), (216, 222, 234)
CAP, CAP_D = (173, 185, 205), (146, 158, 180)
RED, RED_J, RED_D, RED_L = (172, 30, 36), (146, 22, 28), (118, 20, 26), (204, 52, 56)
OC, OC_L, OC_D = (216, 162, 64), (236, 190, 96), (178, 124, 46)
GR, GR_D, GR_L = (36, 112, 62), (20, 70, 42), (78, 152, 88)
BL, BL_L, BL_D = (28, 62, 166), (70, 112, 214), (16, 36, 108)
PK, PK_L, PK_D = (224, 124, 128), (242, 164, 164), (182, 84, 94)
SB, SB_W = (108, 170, 228), (232, 242, 250)
DK = (30, 34, 42)
YE, YE_L = (218, 178, 34), (244, 214, 80)
GRASS, GRASS_D, GRASS_L = (58, 122, 58), (40, 96, 46), (92, 160, 78)
ASPH, ASPH_D, ASPH_L = (62, 64, 72), (50, 52, 60), (78, 80, 88)

rnd = random.Random(21)


def box(d, x0, y0, x1, y1, c):
    """Retângulo meio-aberto [x0,x1) x [y0,y1)."""
    if x1 > x0 and y1 > y0:
        d.rectangle([x0, y0, x1 - 1, y1 - 1], fill=c)


def shade(c, f):
    return tuple(max(0, min(255, int(v * f))) for v in c)


class Cv:
    """Adaptador mínimo para draw_text3x5 (usa .pt)."""

    def __init__(self, im):
        self.im = im

    def pt(self, x, y, c):
        if 0 <= x < self.im.width and 0 <= y < self.im.height:
            self.im.putpixel((x, y), (c[0], c[1], c[2], 255))


def tile_fill(img, patch, x0, y0, x1, y1):
    """Preenche [x0,x1)x[y0,y1) repetindo o recorte; espelha em colunas alternadas para esconder a emenda."""
    pw, ph = patch.size
    flip = patch.transpose(Image.FLIP_LEFT_RIGHT)
    for yy in range(y0, y1, ph):
        for i, xx in enumerate(range(x0, x1, pw)):
            p = patch if i % 2 == 0 else flip
            w, h = min(pw, x1 - xx), min(ph, y1 - yy)
            img.paste(p.crop((0, 0, w, h)), (xx, yy))


# ====================================================================== chão
def paint_ground(img, src):
    d = ImageDraw.Draw(img)
    sidewalk = src.crop((1100, 112, 1260, 144)).convert("RGBA")       # calçada de blocos (período 160x32)
    cobbles = src.crop((1100, 206, 1280, 234)).convert("RGBA")        # paralelepípedo
    tactile = src.crop((1100, CURB_Y0, 1228, CURB_Y1)).convert("RGBA")

    # fundo: tudo escuro (o que está fora do percurso não é visitável)
    box(d, 0, 0, W, H, (14, 18, 16, 255))

    # campus (oeste): gramado
    box(d, 0, 0, CAMPUS_X1, H, GRASS)
    for _ in range(2600):
        x, y = rnd.randrange(0, CAMPUS_X1), rnd.randrange(0, H)
        d.point((x, y), fill=rnd.choice((GRASS_D, GRASS_L, GRASS)))

    # calçada horizontal (sob o muro) e vertical (sob o gradil)
    tile_fill(img, sidewalk, CAMPUS_X1, WALL_BASE, GUARITA_X, CURB_Y0)
    tile_fill(img, sidewalk, CAMPUS_X1, CURB_Y0, SIDEWALK_X1, H)
    # meio-fio amarelo (tátil) horizontal e vertical
    tile_fill(img, tactile, CAMPUS_X1, CURB_Y0, GUARITA_X, CURB_Y1)
    vt = tactile.transpose(Image.ROTATE_90)
    tile_fill(img, vt.resize((16, 128)), CURB_X0, CURB_Y1, CURB_X1, H)
    # pista de paralelepípedo (acesso de veículos): x 424.., y 192..308
    tile_fill(img, cobbles, AVE_X1, LANE_Y0, GUARITA_X, LANE_Y1)

    # avenida (asfalto): vertical x 224..424 (y >= 192) e braço horizontal y 320..424 (x >= 224)
    box(d, CURB_X1, LANE_Y0, AVE_X1, H, ASPH)
    box(d, CURB_X1, ISLAND_Y1, W, ARM_Y1, ASPH)
    for _ in range(9000):
        x, y = rnd.randrange(CURB_X1, W), rnd.randrange(LANE_Y0, ARM_Y1)
        if (x < AVE_X1) or (ISLAND_Y1 <= y < ARM_Y1):
            d.point((x, y), fill=rnd.choice((ASPH_D, ASPH_L)))
    for _ in range(9000):
        x, y = rnd.randrange(CURB_X1, AVE_X1), rnd.randrange(ARM_Y1, H)
        d.point((x, y), fill=rnd.choice((ASPH_D, ASPH_L)))
    # faixa vermelha da ciclovia e linha branca (foto 15) junto à ilha, e linhas de faixa
    box(d, AVE_X1, ISLAND_Y1 + 2, GUARITA_X + 700, ISLAND_Y1 + 14, (168, 56, 50))
    box(d, AVE_X1, ISLAND_Y1 + 14, GUARITA_X + 700, ISLAND_Y1 + 16, (226, 226, 226))
    box(d, CURB_X1 + 10, ARM_Y1 - 3, W, ARM_Y1 - 1, (226, 226, 226))
    for y in range(ARM_Y1 + 10, H, 28):
        box(d, 316, y, 319, y + 14, (226, 226, 226))                 # tracejado da avenida vertical
    for x in range(AVE_X1 + 20, W, 36):
        box(d, x, 372, x + 18, 374, (226, 226, 226))                 # tracejado do braço horizontal

    # ilha preta e amarela entre a pista e a avenida (foto 15)
    for x in range(AVE_X1, GUARITA_X, 1):
        c = DK if ((x // 8) % 2 == 0) else YE
        box(d, x, ISLAND_Y0, x + 1, ISLAND_Y1, c)

    # outro lado da avenida: calçada, sebe e escuridão além (fora do percurso)
    box(d, AVE_X1, ARM_Y1, W, ARM_Y1 + 46, (138, 138, 146))
    box(d, AVE_X1, ARM_Y1, FAR_X1, H, (138, 138, 146))
    box(d, AVE_X1, ARM_Y1 + 46, W, ARM_Y1 + 70, GR_D)
    box(d, FAR_X1, ARM_Y1 + 46, FAR_X1 + 24, H, GR_D)
    for _ in range(2600):
        x, y = rnd.randrange(AVE_X1, W), rnd.randrange(ARM_Y1 + 46, ARM_Y1 + 70)
        d.point((x, y), fill=rnd.choice((GR, GR_L, GR_D)))
    box(d, AVE_X1, ARM_Y1 + 70, W, H, (14, 18, 16))
    box(d, FAR_X1 + 24, ARM_Y1 + 70, W, H, (14, 18, 16))
    box(d, FAR_X1, ARM_Y1 + 70, FAR_X1 + 24, H, GR_D)


# ====================================================================== trecho horizontal (elevação do muro)
def paint_wall_run(img, src):
    """Elevação (como o resto do mapa: faces verticais de frente, piso de cima) do muro a oeste da guarita."""
    z = Image.new("RGBA", (GUARITA_X, WALL_BASE), (0, 0, 0, 0))
    d = ImageDraw.Draw(z)
    cv = Cv(z)

    # copa das árvores do campus atrás do muro (a mesma folhagem do muro do letreiro)
    fol = src.crop((1040, 0, 1190, 31)).convert("RGBA")
    dark = Image.eval(fol.convert("RGB"), lambda v: int(v * 0.62)).convert("RGBA")
    dark.putalpha(fol.getchannel("A"))
    box(d, 0, 0, GUARITA_X, 72, GR_D)
    for x in range(0, GUARITA_X, 150):
        z.paste(dark, (x, 31), dark)
        z.paste(dark, (x, 62), dark)
        z.paste(fol, (x, 0), fol)

    # ---- prédio ocre da portaria com cobertura metálica branca (x 176..302), vizinho ocre (x 360..470)
    box(d, 176, 18, 302, 38, OC)
    box(d, 176, 18, 302, 21, OC_L)
    box(d, 176, 18, 302, 24, OC_D)
    for x in (176, 236, 298):
        box(d, x, 24, x + 2, 38, OC_L)
    box(d, 172, 4, 306, 8, (246, 248, 252))
    box(d, 172, 8, 306, 17, (226, 231, 238))
    for x in range(176, 304, 6):
        box(d, x, 8, x + 1, 17, (206, 213, 224))
    box(d, 172, 17, 306, 19, (156, 164, 180))
    box(d, 306, 6, 310, 19, (196, 203, 215))
    box(d, 186, 24, 200, 38, (196, 52, 62))                  # cartaz vermelho (CRDE)
    box(d, 188, 26, 198, 32, (240, 200, 90))
    box(d, 191, 27, 195, 31, (196, 52, 62))
    for y in (34, 36):
        box(d, 188, y, 198, y + 1, (240, 214, 196))
    box(d, 206, 25, 218, 38, DK)
    box(d, 207, 26, 217, 30, (58, 68, 84))
    box(d, 244, 25, 270, 38, DK)
    box(d, 246, 26, 268, 32, (58, 68, 84))
    box(d, 222, 34, 228, 38, (190, 50, 50))                  # vaso
    box(d, 221, 28, 229, 35, GR)
    box(d, 223, 26, 227, 30, GR_L)
    box(d, 360, 6, 470, 38, OC)                              # vizinho ocre de faixa rosa (foto 5)
    box(d, 360, 6, 470, 9, OC_L)
    box(d, 360, 19, 470, 23, (214, 150, 172))
    box(d, 360, 23, 470, 25, shade((214, 150, 172), 0.82))
    box(d, 310, 30, 360, 38, (34, 150, 96))                  # telhado verde ao fundo
    box(d, 310, 30, 360, 32, (74, 190, 130))
    for x in (374, 400, 426):
        box(d, x, 25, x + 12, 34, (66, 78, 98))
        box(d, x, 25, x + 12, 27, (150, 166, 188))

    # ---- quina azul (painel de azulejo azul, foto 10-14) e muro branco de x 160 a 400
    d.polygon([(124, 72), (127, 22), (162, 28), (162, 72)], fill=BL)
    d.polygon([(124, 72), (127, 22), (131, 23), (128, 72)], fill=BL_L)
    for y in range(28, 72, 6):
        d.line([(128, y), (161, y + 1)], fill=BL_D)
    for x in range(131, 162, 6):
        d.line([(x, 26), (x, 72)], fill=BL_D)
    d.line([(127, 22), (162, 28)], fill=SB_W)
    box(d, 162, 38, 400, 72, WH)
    for x in range(164, 400, 8):
        box(d, x, 38, x + 1, 72, WH_J)
    for y in range(40, 72, 8):
        box(d, 162, y, 400, y + 1, WH_J)
    box(d, 162, 36, 400, 38, CAP)
    box(d, 162, 38, 400, 39, CAP_D)
    for _ in range(30):
        sx, sy = rnd.randrange(164, 260), rnd.randrange(42, 70)
        box(d, sx, sy, sx + rnd.choice((2, 4)), sy + 2, WH_S)
    box(d, 397, 36, 401, 72, (226, 214, 178))                # pilar cru no fim do muro
    box(d, 397, 36, 398, 72, (246, 238, 208))
    for x in range(130, 400, 3):                              # corrimão verde sobre o muro
        box(d, x, 30, x + 1, 36, GR)
    box(d, 130, 24, 400, 26, GR)
    box(d, 130, 26, 400, 27, GR_D)
    for x in (130, 178, 226, 274, 322, 370, 396):
        box(d, x, 24, x + 2, 37, GR_D)

    # ---- vão da entrada (gradil verde, interior escuro) x 400..470 e Museu de Minérios (RECUADO) x 560..690
    box(d, 400, 38, 470, 72, OC)
    box(d, 405, 46, 440, 72, (52, 44, 40))
    box(d, 405, 46, 440, 50, (196, 52, 36))
    box(d, 412, 64, 436, 72, (150, 128, 96))
    box(d, 470, 38, 560, 72, (74, 64, 56))                   # pátio recuado entre o vão e o museu
    box(d, 470, 38, 560, 40, (96, 84, 72))
    mx0, mx1 = 560, 690
    box(d, mx0, 0, mx1, 72, PK)
    box(d, mx0, 0, mx0 + 5, 72, PK_L)
    box(d, mx0 + 5, 0, mx0 + 8, 72, PK_D)
    box(d, mx0, 0, mx1, 3, PK_L)
    box(d, mx0 + 40, 40, mx1, 72, (206, 56, 72))
    box(d, mx0 + 40, 40, mx0 + 44, 72, (176, 44, 60))
    px0, py0, px1, py1 = mx0 + 50, 8, mx0 + 86, 66
    box(d, px0, py0, px1, py1, (24, 24, 30))
    box(d, px0 + 1, py0 + 1, px1 - 1, py1 - 1, (16, 16, 20))
    for yy in range(py0 + 2, py0 + 26, 5):
        xx = px0 + 2
        while xx < px1 - 3:
            w = rnd.choice((4, 5, 6))
            col = rnd.choice(((150, 142, 130), (112, 104, 96), (190, 176, 150), (96, 126, 150), (136, 104, 80), (200, 196, 190)))
            box(d, xx, yy, min(xx + w, px1 - 2), yy + 4, col)
            xx += w + 1
    draw_text3x5(cv, px0 + 4, py0 + 30, "MUSEU DE", (240, 236, 224))
    draw_text3x5(cv, px0 + 3, py0 + 37, "MINERIOS", (238, 154, 40))
    box(d, px0 + 3 + 4 * 3 + 1, py0 + 35, px0 + 3 + 4 * 3 + 2, py0 + 36, (238, 154, 40))
    draw_text3x5(cv, px0 + 4, py0 + 44, "DO RN", (240, 236, 224))
    xx = px0 + 2
    while xx < px1 - 3:
        w = rnd.choice((5, 7))
        box(d, xx, py0 + 50, min(xx + w, px1 - 2), py0 + 54, rnd.choice(((176, 150, 110), (150, 120, 190), (205, 200, 192), (120, 92, 70))))
        xx += w + 1
    box(d, px0 + 1, py1 - 7, px1 - 1, py1 - 1, (232, 166, 72))
    for xx in range(px0 + 4, px1 - 4, 7):
        box(d, xx, py1 - 5, xx + 3, py1 - 3, (120, 70, 20))
    box(d, px0, py0 - 2, px1, py0, (60, 60, 66))
    # gradil verde: vão + pátio + museu (hastes a cada 3 px; sobre o painel só a cada 9)
    for x in range(402, mx1, 3):
        if px0 + 1 < x < px1 - 1 and (x % 9):
            continue
        box(d, x, 36, x + 1, 72, GR)
    box(d, 400, 32, mx1, 34, GR)
    box(d, 400, 34, mx1, 35, GR_D)
    box(d, 400, 69, mx1, 71, GR)
    for x in (400, 440, 470, 560, 596, 640, mx1 - 4):
        box(d, x, 30, x + 2, 72, GR_D)

    # ---- muro branco liso com árvores atrás (x 690..860)
    box(d, mx1, 38, GUARITA_X, 72, WH)
    for x in range(mx1 + 2, GUARITA_X, 8):
        box(d, x, 38, x + 1, 72, WH_J)
    for y in range(40, 72, 8):
        box(d, mx1, y, GUARITA_X, y + 1, WH_J)
    box(d, mx1, 36, GUARITA_X, 38, CAP)
    box(d, mx1, 38, GUARITA_X, 39, CAP_D)
    for _ in range(40):
        sx, sy = rnd.randrange(mx1 + 4, GUARITA_X - 6), rnd.randrange(42, 70)
        box(d, sx, sy, sx + rnd.choice((2, 4)), sy + 2, WH_S)
    box(d, mx1 - 4, 36, mx1, 72, (226, 214, 178))

    # ---- faixa vermelha de azulejos contínua, de x 124 até a guarita
    box(d, 124, 72, GUARITA_X, 93, RED)
    for x in range(126, GUARITA_X, 6):
        box(d, x, 72, x + 1, 93, RED_J)
    for y in (78, 84, 90):
        box(d, 124, y, GUARITA_X, y + 1, RED_J)
    box(d, 124, 72, GUARITA_X, 73, RED_L)
    box(d, 124, 93, GUARITA_X, 96, RED_D)
    img.alpha_composite(z, (0, 0))


# ====================================================================== copas, gradil e canteiro (vistos de cima)
def crown(d, cx, cy, r):
    """Copa de árvore do campus vista de cima: sombra no chão, massa escura e manchas claras."""
    d.ellipse([cx - r + 3, cy - r + 6, cx + r + 3, cy + r + 6], fill=(34, 76, 42))
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=GR_D)
    d.ellipse([cx - r + 2, cy - r + 2, cx + r - 3, cy + r - 3], fill=GR)
    for _ in range(r * 3):
        a, b = rnd.randint(-r + 5, r - 5), rnd.randint(-r + 5, r - 5)
        if a * a + b * b < (r - 5) ** 2:
            d.ellipse([cx + a - 2, cy + b - 2, cx + a + 1, cy + b + 1], fill=rnd.choice((GR_L, (104, 176, 92), GR)))


def fence_v(d, y0, y1, x=110):
    """Gradil verde N-S visto de cima: trilho, topos das hastes (a cada 3 px) e postes."""
    box(d, x, y0, x + 3, y1, GR)
    box(d, x + 3, y0, x + 4, y1, GR_D)
    for y in range(y0, y1, 3):
        d.point((x - 2, y), fill=GR)
        d.point((x + 5, y), fill=GR_D)
    for y in range(y0, y1, 24):
        box(d, x - 1, y, x + 5, y + 3, GR_D)


def planter_v(d, y0, y1):
    """Canteiro de azulejo vermelho com sebe florida (fotos 12-21): topo verde (x 118..134) e face leste vermelha."""
    box(d, 118, y0, 134, y1, GR_D)
    for _ in range((y1 - y0) * 9):
        d.point((rnd.randrange(118, 134), rnd.randrange(y0, y1)), fill=rnd.choice((GR, GR_L, GR_D, (110, 170, 80))))
    for _ in range((y1 - y0) // 4):
        x, y = rnd.randrange(119, 133), rnd.randrange(y0, y1 - 1)
        d.point((x, y), fill=rnd.choice(((214, 70, 78), (240, 150, 60), (232, 96, 120))))
    box(d, 134, y0, 140, y1, RED)
    for y in range(y0 + 3, y1, 6):
        box(d, 134, y, 140, y + 1, RED_J)
    box(d, 134, y0, 135, y1, RED_L)
    box(d, 139, y0, 140, y1, RED_D)


def paint_vertical_leg(img):
    d = ImageDraw.Draw(img)
    # copas do campus atrás do gradil (gramado já pintado)
    for cx, cy, r in [(34, 150, 26), (84, 214, 20), (40, 300, 28), (90, 372, 18), (36, 440, 24), (88, 500, 16),
                      (30, 560, 26), (84, 620, 20), (38, 690, 24)]:
        crown(d, cx, cy, r)
    box(d, 96, WALL_BASE, 110, 470, GR_D)                  # sebe atrás do gradil
    for _ in range(800):
        d.point((rnd.randrange(96, 110), rnd.randrange(WALL_BASE, 470)), fill=rnd.choice((GR, GR_L, GR_D)))

    # A) gradil verde sobre canteiro vermelho: da quina até o pilar de pedra
    fence_v(d, 100, 468)
    planter_v(d, 100, 466)

    # B) ilha do totem do IFRN (fotos 20-25): faixa de pedra, meio-fio azul e branco, plantas
    isl = [(170, 336), (208, 336), (208, 428), (186, 428)]
    d.polygon(isl, fill=(144, 112, 78))
    for _ in range(320):
        x, y = rnd.randrange(178, 207), rnd.randrange(344, 422)
        if x > 170 + (y - 336) * 16 // 92:
            d.point((x, y), fill=rnd.choice(((120, 90, 62), (168, 132, 92), GRASS, GRASS_D)))
    for k in range(11):                                       # agaves/plantas
        px, py = rnd.randrange(184, 204), rnd.randrange(346, 418)
        for dx, dy in ((0, -3), (-2, -2), (2, -2), (-3, 0), (3, 0), (0, 0)):
            d.point((px + dx, py + dy), fill=rnd.choice((GR, GR_L)))
    d.line(isl + [isl[0]], fill=SB, width=3)
    d.line([(170, 335), (208, 335)], fill=SB_W)
    box(d, 169, 335, 175, 341, RED)
    box(d, 204, 424, 210, 430, RED)

    # C) pilar de pedra com topo de tijolo e coluna azul (fotos 27-28)
    box(d, 106, 470, 126, 494, (152, 142, 128))
    for y in range(472, 494, 6):
        box(d, 106, y, 126, y + 1, (120, 110, 98))
    box(d, 106, 470, 126, 476, (176, 78, 56))
    for x in range(108, 126, 5):
        box(d, x, 470, x + 1, 476, (140, 56, 40))
    box(d, 126, 466, 134, 496, BL)
    box(d, 126, 466, 128, 496, BL_L)
    box(d, 132, 466, 134, 496, BL_D)

    # D) RAMPA: superfície de piso inclinada, vista de cima (fotos 27-30, 44-45)
    ramp = [(168, 490), (168, 722), (116, 710), (116, 506)]
    mask = Image.new("L", img.size, 0)
    ImageDraw.Draw(mask).polygon(ramp, fill=255)
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ld = ImageDraw.Draw(layer)
    for x in range(116, 168):                                 # mais claro no alto (oeste), mais escuro na base (leste)
        t = (x - 116) / 52.0
        ld.line([(x, 488), (x, 724)], fill=(int(212 - 40 * t), int(166 - 34 * t), int(92 - 24 * t), 255))
    for _ in range(900):                                      # reboco irregular e rachaduras
        x, y = rnd.randrange(116, 168), rnd.randrange(490, 722)
        ld.point((x, y), fill=rnd.choice(((168, 126, 70), (222, 178, 104), (150, 110, 62))))
    for y in range(514, 706, 18):                             # nervuras azul e branco: sobem a rampa (perpendiculares ao muro)
        ld.rectangle([116, y, 168, y + 4], fill=SB)
        ld.line([(116, y), (168, y)], fill=SB_W)
        ld.line([(116, y + 5), (168, y + 5)], fill=(56, 112, 170))
        ld.line([(116, y + 6), (168, y + 6)], fill=(132, 96, 56))
    img.paste(layer, (0, 0), Image.composite(layer.getchannel("A"), Image.new("L", img.size, 0), mask))
    d.line([(168, 490), (168, 722)], fill=SB, width=3)       # borda da base (meio-fio azul e branco)
    d.line([(166, 490), (166, 722)], fill=SB_W)
    d.line([(168, 490), (116, 506)], fill=SB, width=2)       # extremidades em cunha
    d.line([(168, 722), (116, 710)], fill=SB, width=2)
    d.line([(168, 489), (116, 505)], fill=SB_W)
    d.line([(168, 721), (116, 709)], fill=SB_W)
    box(d, 112, 506, 118, 710, (232, 226, 210))              # coroamento do muro de arrimo no alto da rampa
    box(d, 118, 506, 119, 710, (178, 170, 152))

    # E) prédio branco de janelas verdes e portão (fotos 33-38): telhado + face leste em azulejo
    box(d, 12, 726, 122, 858, (170, 176, 188))
    box(d, 12, 726, 122, 730, (206, 210, 220))
    box(d, 12, 854, 122, 858, (126, 132, 146))
    for x in range(20, 116, 24):
        box(d, x, 744, x + 14, 756, (146, 152, 166))
    box(d, 122, 726, 142, 858, WH)
    for y in range(728, 858, 8):
        box(d, 122, y, 142, y + 1, WH_J)
    for x in (124, 132, 140):
        box(d, x, 726, x + 1, 858, WH_J)
    box(d, 122, 726, 124, 858, CAP)
    for wy in (740, 808):                                     # janelas com grade verde
        box(d, 125, wy, 140, wy + 16, GR_D)
        box(d, 126, wy + 1, 139, wy + 15, (60, 74, 84))
        for yy in range(wy + 2, wy + 15, 3):
            box(d, 126, yy, 139, yy + 1, GR)
    box(d, 122, 766, 142, 800, DK)                            # portão duplo de grade verde
    for yy in range(767, 800, 3):
        box(d, 122, yy, 142, yy + 1, GR)
    box(d, 122, 766, 142, 768, GR_D)
    box(d, 122, 798, 142, 800, GR_D)
    box(d, 125, 830, 139, 856, GR)                            # porta verde
    box(d, 127, 832, 137, 854, GR_D)
    box(d, 142, 726, 146, 858, (74, 74, 82))                  # sombra da face no piso
    box(d, 142, 830, 152, 842, RED)                           # vaso de azulejo vermelho com planta (foto 36)
    box(d, 143, 826, 151, 832, GR)
    box(d, 144, 824, 150, 828, GR_L)

    # F) parede de azulejo azul com prédio amarelo (fotos 37-43)
    box(d, 12, 858, 122, 960, OC)
    box(d, 12, 858, 122, 862, OC_L)
    for x in range(20, 116, 30):
        box(d, x, 872, x + 16, 884, OC_D)
    box(d, 122, 858, 142, 960, BL)
    for y in range(860, 960, 8):
        box(d, 122, y, 142, y + 1, BL_D)
    for x in (126, 134, 142):
        box(d, x - 4, 858, x - 3, 960, BL_D)
    box(d, 122, 858, 124, 960, BL_L)
    for gy in (872, 892):                                     # grades de ar-condicionado
        box(d, 123, gy, 141, gy + 12, (170, 174, 184))
        for yy in range(gy + 1, gy + 12, 3):
            box(d, 124, yy, 140, yy + 1, (118, 122, 134))
    box(d, 122, 926, 142, 958, GR)                            # portão verde
    for yy in range(927, 958, 3):
        box(d, 122, yy, 142, yy + 1, GR_D)
    box(d, 142, 858, 146, 960, (74, 74, 82))

    # G) faixa de pedestres e rampa tátil no fim do trecho (fotos 41-42)
    for x in range(232, 416, 16):
        box(d, x, 898, x + 9, 934, (232, 232, 232))
        box(d, x, 898, x + 9, 899, (200, 200, 200))
    box(d, 186, 890, 208, 942, YE)
    for y in range(892, 941, 4):
        for x in range(188, 207, 4):
            d.point((x, y), fill=(176, 140, 20))


# ====================================================================== marcações e objetos no chão (sem colisão)
def paint_ground_marks(img):
    d = ImageDraw.Draw(img)
    # caixa amarela da cova da árvore junto ao meio-fio (foto 5)
    box(d, 436, 158, 486, 172, YE)
    box(d, 439, 161, 483, 169, (138, 92, 58))
    box(d, 439, 161, 483, 163, (112, 74, 46))
    # marcações de vaga em L (fotos 1-3) e faixa contínua da pista (fotos 8-9, 15), sobre o paralelepípedo
    for x0 in (520, 600, 690):
        box(d, x0, LANE_Y0 + 8, x0 + 2, LANE_Y0 + 52, YE)
        box(d, x0, LANE_Y0 + 50, x0 + 56, LANE_Y0 + 52, YE)
    for x in range(AVE_X1, GUARITA_X + 560):
        if (x // 38) % 9 != 4:
            d.point((x, 258), fill=YE)
            d.point((x, 259), fill=YE)
    # sarjeta/bueiro da calçada (fotos 35, 43)
    box(d, 380, 168, 400, 174, (60, 62, 70))
    for x in range(382, 399, 3):
        box(d, x, 169, x + 1, 173, (30, 32, 38))


# ====================================================================== layout (colisões e objetos) para a cena
def build_layout():
    """Posições do mundo. O gerador da cena (tools/portaria_exterior_cena.py) lê este JSON."""
    o = OX
    sprites = {  # nome: (arquivo, base_x, base_y, offset_x, offset_y, z_index)
        "ArvoreQuina": ("portaria_arvore.png", 144, 101, -50, -108, 0),
        "Lixeiras": ("portaria_lixeiras.png", 322, 99, -24, -17, 0),
        "BlocoConcreto1": ("portaria_bloco.png", 520, 214, -7, -10, 0),
        "BlocoConcreto2": ("portaria_bloco.png", 548, 216, -7, -10, 0),
        "BlocoConcreto3": ("portaria_bloco.png", 606, 214, -7, -10, 0),
        "BlocoConcreto4": ("portaria_bloco.png", 640, 217, -7, -10, 0),
        "BlocoConcreto5": ("portaria_bloco.png", 700, 215, -7, -10, 0),
        "PosteAmarelo": ("portaria_balizador.png", 564, 214, -6, -44, 0),
        "Totem": ("portaria_totem.png", 196, 400, -9, -56, 0),
        "Toco": ("portaria_toco.png", 202, 568, -8, -13, 0),
        "ArvoreCalcada1": ("arvore.png", 196, 300, -22, -62, 0),
        "ArvoreCalcada2": ("arvore.png", 198, 650, -22, -62, 0),
        "ArvoreLonge": ("arvore.png", 448, 520, -22, -62, 0),
        "PosteBranco": ("portaria_poste_branco.png", 200, 902, -4, -70, 0),
        "PostePorticoEsq": ("portaria_portico_poste.png", 1390 + o, 240, -4, -78, 0),
        "PostePorticoDir": ("portaria_portico_poste.png", 1498 + o, 240, -4, -78, 0),
        "VigaPortico": ("portaria_portico_viga.png", 1386 + o, 163, 0, 0, 4),
    }
    # colisões em retângulos (centro x, centro y, largura, altura)
    def rect(x0, y0, x1, y1):
        return [(x0 + x1) / 2, (y0 + y1) / 2, x1 - x0, y1 - y0]
    cols = {
        "MuroNorte": rect(0, -16, GUARITA_X + 5, WALL_BASE),
        "CampusGradil": rect(0, WALL_BASE, 140, 490),
        "Rampa": rect(0, 490, 168, 722),
        "PredioBranco": rect(0, 722, 152, 858),
        "ParedeAzul": rect(0, 858, 146, H),
        "IlhaTotem": rect(172, 336, 208, 428),
        "OutroLado": rect(AVE_X1, ARM_Y1 + 6, W + 16, H + 16),
        "LimiteEsq": rect(-16, 0, 0, H),
        "LimiteSul": rect(0, H, W, H + 16),
        "LimiteDir": rect(W, 0, W + 16, H),
        "ArvoreQuina": rect(140, 98, 148, 104),
        "Lixeiras": rect(299, 94, 345, 100),
        "ArvoreCalcada1": rect(192, 297, 200, 303),
        "ArvoreCalcada2": rect(194, 647, 202, 653),
        "Toco": rect(195, 563, 209, 569),
        "BlocoConcreto1": rect(514, 209, 526, 214), "BlocoConcreto2": rect(542, 211, 554, 216),
        "BlocoConcreto3": rect(600, 209, 612, 214), "BlocoConcreto4": rect(634, 212, 646, 217),
        "BlocoConcreto5": rect(694, 210, 706, 215), "PosteAmarelo": rect(559, 209, 569, 214),
        "PosteBranco": rect(197, 899, 203, 903),
        "PostePorticoEsq": rect(1387 + o, 235, 1393 + o, 240),
        "PostePorticoDir": rect(1495 + o, 235, 1501 + o, 240),
    }
    # colisões da arte original, deslocadas (o muro esquerdo foi substituído por "MuroNorte")
    old = {
        "BlocoAzulEsq": (583, 40, 86, 112), "PortaEsq": (673, 40, 94, 112), "CatracaVisual": (768, 40, 96, 112),
        "BaiaDireita": (896, 40, 160, 112), "BlocoAzulDir": (984, 40, 86, 112), "MuroDireito": (1248, 40, 512, 112),
        "ConeEsq": (594.5, 155, 7, 6), "ConeDir": (1010.5, 155, 7, 6), "Portaria": (480.75, 29, 118.5, 90),
    }
    for k, (x, y, w, h) in old.items():
        cols[k] = [x + o, y, w, h]
    return {
        "size": [W, H], "ox": o,
        "spawn": [469 + o, 152], "entrada": [475 + o, 106], "entrada_size": [58, 12], "saida_alvo": [475 + o, 132],
        "sprites": {k: list(v) for k, v in sprites.items()}, "colisoes": cols,
    }


def main():
    src = Image.open(SRC).convert("RGBA")
    img = Image.new("RGBA", (W, H), (0, 0, 0, 255))
    paint_ground(img, src)
    img.alpha_composite(src.crop((416, 0, 1504, 320)), (GUARITA_X, 0))     # guarita, passagem e muro do letreiro (original)
    paint_wall_run(img, src)
    paint_vertical_leg(img)
    paint_ground_marks(img)
    img.save(MAP)
    for im, n in ((tree(), "portaria_arvore.png"), (bins(), "portaria_lixeiras.png"), (pole(), "portaria_portico_poste.png"),
                  (beam(), "portaria_portico_viga.png"), (stump(), "portaria_toco.png"), (totem(), "portaria_totem.png"),
                  (white_pole(), "portaria_poste_branco.png"), (block(), "portaria_bloco.png"), (bollard(), "portaria_balizador.png")):
        save_prop(im, n)
    with open(LAYOUT, "w") as f:
        json.dump(build_layout(), f, indent=1)
    print("ok:", MAP, img.size)



# ====================================================================== sprites com y-sort
PROPS_DIR = PROPS
def save_prop(im, name):
    os.makedirs(PROPS, exist_ok=True)
    im.save(os.path.join(PROPS, name))


def tree():
    """Árvore magra de folhagem seca com vagens marrons (fotos 1-3, 12-14). Base do tronco em (50,108)."""
    im = Image.new("RGBA", (100, 110), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    TR, TRL = (96, 70, 54), (138, 108, 84)
    d.line([(50, 108), (49, 90), (51, 74), (47, 58)], fill=TR, width=4)
    d.line([(51, 74), (62, 60), (70, 48)], fill=TR, width=2)
    d.line([(48, 62), (36, 50), (28, 40)], fill=TR, width=2)
    d.line([(47, 58), (50, 40), (54, 28)], fill=TR, width=2)
    d.line([(51, 100), (51, 76)], fill=TRL)
    r = random.Random(5)
    for _ in range(120):                                   # vagens marrons/alaranjadas penduradas
        x, y = r.randrange(14, 90), r.randrange(8, 66)
        c = r.choice(((176, 112, 56), (150, 92, 48), (200, 138, 72), (126, 78, 44)))
        d.line([(x, y), (x + r.choice((-1, 0, 1)), y + r.randrange(3, 7))], fill=c)
    for _ in range(46):                                    # folhas verdes esparsas
        x, y = r.randrange(16, 88), r.randrange(10, 64)
        d.rectangle([x, y, x + 1, y + 1], fill=r.choice((GR, GR_L, (110, 160, 70))))
    return im


def bins():
    """Quatro lixeiras (bege, verde-água, azul, vinho) num suporte preto, ao pé do muro. Base em (24,17)."""
    im = Image.new("RGBA", (48, 18), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    cols = [(214, 202, 172), (40, 160, 160), (40, 104, 204), (184, 70, 90)]
    for i, c in enumerate(cols):
        x = 1 + i * 11
        box(d, x, 3, x + 10, 15, c)
        box(d, x, 3, x + 10, 5, shade(c, 1.18))
        box(d, x, 13, x + 10, 15, shade(c, 0.72))
        box(d, x + 1, 5, x + 3, 13, shade(c, 1.1))
        box(d, x + 4, 8, x + 7, 11, shade(c, 0.8))       # símbolo de reciclagem
        box(d, x - 1, 1, x + 11, 3, shade(c, 0.62))      # tampa
    box(d, 0, 15, 48, 16, DK)                              # barra do suporte
    box(d, 0, 16, 2, 18, DK)
    box(d, 46, 16, 48, 18, DK)
    box(d, 22, 16, 25, 18, DK)
    box(d, 8, 0, 15, 3, (204, 174, 134))                   # papelão em cima (foto 5)
    return im


def pole():
    """Poste do pórtico, faixas pretas e amarelas diagonais (fotos 8-9, 15). Base em (4,78)."""
    im = Image.new("RGBA", (8, 78), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for y in range(0, 74):
        c = DK if ((y // 4) % 2 == 0) else (234, 192, 36)
        box(d, 1, y, 7, y + 1, c)
    box(d, 0, 74, 8, 78, (92, 92, 100))
    return im


def beam():
    """Viga superior do pórtico, com as duas placas amarelas e a placa redonda de altura máxima (foto 15).
    As placas ficam afastadas dos postes (x 0..8 e 108..116) para que os postes apareçam inteiros."""
    w, h = 116, 46
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    cv = Cv(im)
    for x in range(0, w):
        c = DK if ((x // 4) % 2 == 0) else (234, 192, 36)
        box(d, x, 0, x + 1, 5, c)
    box(d, 0, 5, w, 6, (80, 70, 30))
    INK = (30, 30, 30)
    ox = 8
    box(d, ox + 3, 8, ox + 43, 43, (244, 204, 40))                    # Alunos, visitantes, embarque/desembarque
    box(d, ox + 3, 8, ox + 43, 9, (255, 232, 110))
    for i, t in enumerate(("ALUNOS", "VISIT.", "EMBARQ.", "DESEMB.")):
        draw_text3x5(cv, ox + 6, 12 + i * 7, t, INK)
    d.ellipse([ox + 46, 12, ox + 62, 28], fill=(250, 250, 250), outline=(210, 30, 36), width=2)   # 2,5 m
    draw_text3x5(cv, ox + 49, 18, "2.5", INK)
    box(d, ox + 64, 8, ox + 100, 43, (244, 204, 40))              # ATENÇÃO: entrada de veículos credenciados
    box(d, ox + 64, 8, ox + 100, 9, (255, 232, 110))
    draw_text3x5(cv, ox + 66, 12, "ATENCAO", INK)
    cv.pt(ox + 66 + 5 * 4 + 1, 10, INK)                                # til do Ã
    cv.pt(ox + 66 + 5 * 4 + 2, 9, INK)
    cv.pt(ox + 66 + 4 * 4 + 1, 17, INK)                                # cedilha do Ç
    for i, t in enumerate(("ENTRADA", "VEICULOS", "CREDENC.")):
        draw_text3x5(cv, ox + 66, 19 + i * 7, t, INK)
    return im




def stump():
    """Toco de árvore cortada no canto da calçada (fotos 44-45). Base em (8,13)."""
    im = Image.new("RGBA", (16, 14), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    box(d, 2, 5, 14, 13, (104, 80, 62))
    box(d, 2, 5, 4, 13, (136, 108, 84))
    box(d, 12, 5, 14, 13, (78, 58, 44))
    d.ellipse([1, 1, 14, 8], fill=(160, 128, 96), outline=(86, 64, 48))
    d.ellipse([4, 3, 11, 6], outline=(120, 92, 68))
    d.point((7, 4), fill=(120, 92, 68))
    return im


def totem():
    """Totem do IFRN Campus Natal-Central (fotos 20-25): coluna de concreto com painel branco e logotipo. Base em (9,56)."""
    im = Image.new("RGBA", (18, 58), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    box(d, 2, 2, 16, 57, (186, 190, 196))
    box(d, 2, 2, 5, 57, (214, 218, 222))
    box(d, 13, 2, 16, 57, (140, 146, 156))
    for i, (cx, cy) in enumerate(((5, 5), (8, 5), (11, 5), (5, 8), (8, 8), (11, 8))):
        box(d, cx, cy, cx + 2, cy + 2, [GR, (196, 52, 62), GR, GR, GR_L, GR][i])
    box(d, 5, 16, 14, 50, (244, 246, 248))
    for k in range(7):                                       # texto vertical (sugerido)
        box(d, 6 + (k % 2), 18 + k * 4, 12, 19 + k * 4, (60, 66, 80))
    box(d, 5, 16, 14, 17, (150, 156, 170))
    box(d, 0, 54, 18, 58, (120, 124, 132))
    return im


def white_pole():
    """Poste branco de concreto na calçada (fotos 41-42). Base em (4,70)."""
    im = Image.new("RGBA", (8, 72), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    box(d, 1, 0, 7, 70, (232, 232, 236))
    box(d, 1, 0, 3, 70, (250, 250, 252))
    box(d, 5, 0, 7, 70, (176, 178, 186))
    for _ in range(14):
        d.point((rnd.randrange(1, 7), rnd.randrange(2, 68)), fill=(160, 162, 170))
    box(d, 0, 68, 8, 72, (150, 150, 158))
    return im


def block():
    """Bloco de concreto bege usado de baliza junto ao meio-fio da pista (fotos 1-3). Base em (7,10)."""
    im = Image.new("RGBA", (14, 12), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    box(d, 1, 3, 13, 11, (214, 196, 150))
    box(d, 1, 3, 13, 6, (236, 222, 180))
    box(d, 1, 9, 13, 11, (160, 144, 104))
    box(d, 11, 3, 13, 11, (184, 168, 124))
    return im


def bollard():
    """Poste amarelo de sinalização sobre base de concreto (fotos 1-3, 11). Base em (6,44)."""
    im = Image.new("RGBA", (12, 46), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    box(d, 5, 0, 8, 38, (226, 196, 120))
    box(d, 5, 0, 6, 38, (244, 226, 160))
    box(d, 0, 36, 12, 46, (214, 196, 150))
    box(d, 0, 36, 12, 39, (236, 222, 180))
    box(d, 10, 36, 12, 46, (170, 152, 112))
    return im


def tree_green():
    """Árvore verde de copa redonda do jogo (assets/props/arvore.png), reutilizada para as calçadas."""
    return Image.open(os.path.join(PROPS, "arvore.png")).convert("RGBA")


if __name__ == "__main__":
    main()
