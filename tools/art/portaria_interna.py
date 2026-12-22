#!/usr/bin/env python3
"""Atualização da portaria (interna): lê assets/maps/portaria_interior_original.png (arte do projeto, preservada) e
(1) abre a porta da sala de cadastro na parede divisória; (2) leve iluminação/sombreamento; (3) gera sprites novos
(grade do porteiro, mesas, cadeiras) e a atendente (sprite + faces); (4) extrai retângulos de colisão das paredes
(data/portaria_paredes.json). Saída: assets/maps/portaria_interior.png."""
import json, os, sys
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import Cv, P, hx, shade, mix, speckle, save, ROOT
from onboarding import wrap

SRC = os.path.join(ROOT, "assets/maps/portaria_interior_original.png")
OUT = os.path.join(ROOT, "assets/maps/portaria_interior.png")
DOOR = (385, 256, 432, 303)      # x0,y0,x1,y1 (inclusivo): abertura de 48 px na parede divisória (imagem 960x640)
OFFSET = (-31, -249)             # imagem -> mundo (Mapa centralizado em (449,71))


def interior_image():
    im = Image.open(SRC).convert("RGB")
    a = np.array(im).astype(int)
    x0, y0, x1, y1 = DOOR
    a[y0:y1 + 1, x0:x1 + 1] = a[y0:y1 + 1, x0 + 96:x1 + 97]          # piso da sala (mesma grade de 16 px) cobre o vão
    # batentes: duas vigas claras acima/abaixo do vão + soleira metálica (alinhadas à parede)
    for yy, hl in ((y0 - 4, True), (y1 + 1, False)):
        for dy in range(4):
            y = yy + dy
            a[y, x0:x1 + 1] = (150, 152, 150) if dy in (1, 2) else (104, 106, 104) if dy == 3 and hl else (176, 178, 176) if dy == 0 else (90, 92, 90)
        a[yy:yy + 4, x0:x0 + 2] = (64, 66, 60); a[yy:yy + 4, x1 - 1:x1 + 1] = (64, 66, 60)
    sx = (x0 + x1) // 2 - 6
    for y in range(y0, y1 + 1):
        a[y, sx:sx + 12] = (170, 176, 184); a[y, sx] = (212, 218, 226); a[y, sx + 11] = (112, 118, 128)
        a[y, sx + 3] = (150, 156, 164); a[y, sx + 8] = (150, 156, 164)
    for y in (y0 + 3, y1 - 3):
        a[y - 1:y + 1, sx + 4:sx + 8] = (80, 84, 92)

    # ---- ENTRADA PARA O CAMPUS (superior direita, acima da sala de cadastro): vão na parede leste + corredor de saída
    ex0, ey0, ey1 = 784, 56, 119                       # vão de 64 px (y 56..119) na parede externa leste
    BR, BRL = np.array([148, 86, 88]), np.array([122, 66, 70])
    a[ey0 - 16:ey1 + 17, 784:880] = (40, 42, 34)       # massa de parede ao redor do corredor
    for y in range(ey0 - 16, ey1 + 17):                 # bisel claro nas bordas interna/externa
        a[y, 784:880][(y < ey0 - 13) | (y > ey1 + 13)] = (84, 86, 66)
    for y in range(ey0, ey1 + 1):
        for x in range(784, 872):
            g = (x % 16 == 15) or (y % 16 == 15)
            a[y, x] = tuple((BRL if g else BR + ((x * 7 + y * 3) % 5 - 2)).astype(int))
    for y in range(ey0, ey1 + 1):                       # piso tátil amarelo na soleira
        for x in range(786, 796):
            a[y, x] = (236, 196, 36) if (x + y) % 4 else (250, 224, 96)
    a[ey0 - 16:ey0, 872:880] = (40, 42, 34); a[ey0:ey1 + 1, 872:880] = (40, 42, 34); a[ey1 + 1:ey1 + 17, 872:880] = (40, 42, 34)
    for y in (ey0 - 1, ey1 + 1):
        a[y, 784:872] = (62, 64, 50)
    # setas no piso indicando a saída (como nas suas capturas)
    for cx_, cy_ in ((806, 88), (838, 88)):
        for i in range(7):                                # ponta da seta apontando para leste
            a[cy_ - (6 - i):cy_ + (6 - i) + 1, cx_ + 2 + i] = (110, 190, 214)
        a[cy_ - 2:cy_ + 3, cx_ - 8:cx_ + 3] = (110, 190, 214)
    # iluminação discreta: poças de luz suaves no teto (multiplicação leve) – só sobre o piso claro
    h, w = a.shape[:2]
    yy_, xx_ = np.mgrid[0:h, 0:w]
    floor = (a.sum(axis=2) > 520)
    for cx, cy, rx, ry, k in ((208, 330, 190, 230, 0.05), (610, 400, 210, 180, 0.05), (208, 90, 150, 70, 0.04)):
        g = np.exp(-(((xx_ - cx) / rx) ** 2 + ((yy_ - cy) / ry) ** 2) * 1.8)
        a = np.where(floor[..., None], a + (g[..., None] * k * (255 - a)).astype(int), a)
    # sombra ao pé das paredes sobre o piso (gradiente de 6 px)
    wall = (a[..., 0] < 100) & (a[..., 2] < a[..., 0] - 4) & (a[..., 0] - a[..., 2] < 14)
    from scipy import ndimage as ndi
    dist = ndi.distance_transform_edt(~wall)
    f = 1 - 0.10 * np.clip(1 - dist / 7.0, 0, 1)
    a = np.where((floor & (dist < 7))[..., None], (a * f[..., None]).astype(int), a)
    out = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    out.save(OUT)
    return out


def wall_rects():
    """Retângulos (imagem) das paredes escuras: máscara por cor (R-B entre 5 e 14, R<100), ignorando o preto de fora."""
    a = np.array(Image.open(OUT).convert("RGB")).astype(int)
    wall = (a[..., 0] < 100) & (a[..., 0] - a[..., 2] >= 5) & (a[..., 0] - a[..., 2] <= 14) & (a[..., 0] > 20)
    # fecha microfuros e remove ruído de 1 px
    from scipy import ndimage as ndi
    wall = ndi.binary_closing(wall, iterations=2)
    wall = ndi.binary_opening(wall, iterations=2)
    # o vão da porta nunca é parede
    x0, y0, x1, y1 = DOOR
    wall[y0 - 4:y1 + 5, x0:x1 + 1] = False
    B = 8                                    # blocos de 8 px (maioria) -> retângulos limpos, sem serrilhado
    h, w = wall.shape
    gh, gw = h // B, w // B
    blk = wall[:gh * B, :gw * B].reshape(gh, B, gw, B).mean(axis=(1, 3)) >= 0.5
    rects, open_ = [], {}
    for y in range(gh + 1):
        runs = []
        if y < gh:
            row = blk[y]; x = 0
            while x < gw:
                if row[x]:
                    s0 = x
                    while x < gw and row[x]:
                        x += 1
                    runs.append((s0, x))
                else:
                    x += 1
        new = {}
        for r in runs:
            new[r] = open_.pop(r) if r in open_ else y
        for r, ys in open_.items():
            rects.append((r[0] * B, ys * B, r[1] * B, y * B))
        open_ = new
    return rects


# ------------------------------------------------------------------ sprites novos
def grade_porteiro():
    """Grade/portão baixo (32x24) que fecha a cabine do porteiro: postes, barras verdes, trinco e fita zebrada no pé."""
    c = Cv(32, 24)
    G, G2 = P["g1"], P["g0"]
    c.rect(0, 6, 31, 8, P["silver"]); c.hline(0, 31, 6, P["white"]); c.hline(0, 31, 8, P["gray"])         # trilho superior
    c.rect(0, 20, 31, 21, P["silver"]); c.hline(0, 31, 21, P["gray"])                                      # trilho inferior
    for x in range(3, 30, 3):
        c.rect(x, 8, x, 20, G); c.pt(x, 7, P["g3"]); c.pt(x, 5, P["g3"]); c.pt(x, 6, G2)                      # barras com ponta
    c.rect(11, 8, 20, 20, mix(G, P["g3"], 0.12)); c.frame(11, 8, 20, 20, G2)                              # folha do portão
    c.line(11, 8, 20, 20, G2); c.line(20, 8, 11, 20, G2)
    c.rect(18, 12, 19, 15, P["yellow"]); c.pt(18, 12, P["white"])                                         # trinco/cadeado
    for x in (0, 29):                                                                                      # postes
        c.rect(x, 3, x + 2, 22, P["mist"]); c.vline(x, 3, 22, P["white"]); c.vline(x + 2, 3, 22, P["silver"]); c.rect(x - 0, 2, x + 2, 3, P["white"])
    for x in range(4, 28, 4):
        c.rect(x, 22, x + 1, 23, P["yellow"] if (x // 4) % 2 else P["ink"])                                 # faixa de aviso
    return wrap(c, 30)


def mesa_cadastro():
    """Mesa principal (80x38): tampo claro, monitor (visto por trás), webcam/câmera de foto, papéis e gavetas."""
    c = Cv(80, 38)
    c.rect(2, 22, 77, 33, mix(P["wood2"], P["wood"], 0.4)); c.rect(4, 24, 75, 32, shade(P["wood2"], 1.08))   # frente
    for x in (26, 52):
        c.vline(x, 24, 32, P["wood3"])
    for x in (13, 39, 65):
        c.rect(x, 26, x + 8, 28, P["silver"]); c.hline(x, x + 8, 26, P["white"])                              # puxadores
    c.rect(0, 14, 79, 23, P["beige"]); c.hline(0, 79, 14, P["white"]); c.hline(0, 79, 23, P["beige2"])        # tampo
    c.rect(1, 17, 78, 20, shade(P["beige"], 1.05))
    c.rect(22, 3, 52, 14, P["slate"]); c.rect(23, 4, 51, 13, P["navy"]); c.hline(23, 51, 4, P["gray"])        # monitor (costas)
    c.rect(34, 14, 40, 16, P["gray"]); c.rect(30, 15, 44, 16, P["slate"])                                     # pé
    c.rect(35, 7, 39, 9, P["g3"])                                                                              # led/logo
    c.rect(58, 7, 66, 15, P["ink"]); c.rect(59, 8, 65, 14, P["slate"]); c.ell(60, 9, 64, 13, hx("#0f141f")); c.pt(61, 10, hx("#9fd8ff"))   # câmera
    c.rect(61, 15, 63, 17, P["gray"])
    c.rect(6, 16, 18, 21, P["white"]); c.hline(7, 16, 18, P["silver"]); c.rect(9, 14, 21, 19, P["mist"]); c.hline(10, 19, 16, P["silver"])   # papéis
    c.rect(70, 15, 75, 20, P["blue2"]); c.rect(71, 13, 74, 15, P["slate"])                                    # carimbo
    return wrap(c, 76)


def mesa_sala(variant):
    c = Cv(48, 30)
    c.rect(2, 16, 45, 27, P["wood2"]); c.rect(4, 18, 43, 26, shade(P["wood2"], 1.1)); c.vline(24, 18, 26, P["wood3"])
    c.rect(0, 9, 47, 18, P["beige"]); c.hline(0, 47, 9, P["white"]); c.hline(0, 47, 18, P["beige2"])
    if variant == "pc":
        c.rect(14, 1, 34, 9, P["slate"]); c.rect(15, 2, 33, 8, P["navy"]); c.rect(22, 9, 26, 11, P["gray"]); c.rect(8, 12, 22, 15, P["mist"]); c.rect(38, 11, 43, 15, P["white"])
    else:
        c.rect(6, 4, 20, 14, P["white"]); c.hline(8, 18, 8, P["silver"]); c.hline(8, 16, 11, P["silver"]); c.rect(26, 10, 36, 15, P["sand"])
        c.rect(38, 6, 44, 14, P["slate"]); c.rect(39, 7, 43, 10, hx("#8ad0ff"))
    return wrap(c, 44)


def cadeira(kind):
    if kind == "atendente":
        c = Cv(24, 26)
        c.rect(4, 3, 19, 16, P["deep"]); c.rect(5, 4, 18, 15, P["blue2"]); c.hline(5, 18, 4, P["blue"])        # encosto alto
        c.rect(1, 12, 3, 20, P["slate"]); c.rect(20, 12, 22, 20, P["slate"])                                    # braços
        c.rect(5, 17, 18, 21, P["deep"]); c.rect(9, 21, 14, 23, P["gray"]); c.hline(5, 18, 23, P["slate"])
        return wrap(c, 22)
    c = Cv(16, 20)
    c.rect(2, 2, 13, 9, P["slate"]); c.rect(3, 3, 12, 8, P["blue2"]); c.hline(3, 12, 3, P["blue"])
    c.rect(2, 10, 13, 14, P["slate"]); c.rect(3, 15, 4, 18, P["gray"]); c.rect(11, 15, 12, 18, P["gray"])
    return wrap(c, 14)


def porta_sala_decor():
    """Placa de sala (reaproveita a placa 'CADASTRO' existente) – nada novo."""
    return None


def atendente():
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import characters as ch
    spec = dict(skin="#a86a45", hair="#2a1d1a", hair_style="bun", eyes="#3a2a20", outer="#e9efe9", inner="#e9efe9",
                pants="#3a4256", shoes="#2d2d3a", acc=["glasses"])
    save(ch.build_sheet(spec, "atendente"), "assets/characters/atendente.png")
    for emo in ch.EMOTIONS:
        f = ch.faceset(spec, emo, "atendente")
        save(f, "assets/ui/faces/%s.png" % ("atendente" if emo == "neutro" else "atendente_" + emo))


def nuvens():
    """Faixa de nuvens (480x24) + gradiente do céu (416x34). As nuvens ficam atrás do mapa e só aparecem pelo céu."""
    import random
    random.seed(11)
    strip = Cv(480, 24)
    WH, SH = (252, 253, 255, 255), (208, 228, 245, 255)
    for cx, cy, w in ((40, 8, 46), (150, 14, 30), (250, 7, 54), (360, 13, 34), (440, 9, 38)):
        for dx, dy, ww in ((0, 0, w // 2), (-w // 4, 2, w // 2 - 2), (w // 5, 3, w // 2 - 4)):
            x0 = cx + dx - ww // 2
            for yy in range(5):
                inset = [4, 1, 0, 0, 2][yy]
                strip.hline(x0 + inset, x0 + ww - inset, cy + dy + yy - 2, SH if yy == 4 else WH)
    save(strip.img, "assets/maps/nuvens.png")
    return strip.img


def main():
    out = interior_image()
    rects = wall_rects()
    wx, wy = OFFSET
    data = [dict(x=r[0] + wx, y=r[1] + wy, w=r[2] - r[0], h=r[3] - r[1]) for r in rects]
    json.dump(dict(note="Colisões das paredes (mundo, retângulos). Gerado por tools/art/portaria_interna.py", rects=data),
              open(os.path.join(ROOT, "data/portaria_paredes.json"), "w"), indent=0)
    save(grade_porteiro(), "assets/onboarding/grade_porteiro.png")
    save(mesa_cadastro(), "assets/onboarding/mesa_cadastro.png")
    save(mesa_sala("pc"), "assets/onboarding/mesa_sala_pc.png")
    save(mesa_sala("papeis"), "assets/onboarding/mesa_sala_papeis.png")
    save(cadeira("atendente"), "assets/onboarding/cadeira_atendente.png")
    save(cadeira("espera"), "assets/onboarding/cadeira_espera.png")
    atendente()
    nuvens()
    print("ok:", len(rects), "retângulos de parede")


if __name__ == "__main__":
    main()
