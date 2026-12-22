#!/usr/bin/env python3
"""Tapete vermelho / campus (v2): mapa contínuo 640x1280 (entrada embaixo, caminho vermelho subindo até o corredor do
campus) = anexos 2 e 3 em um só desenho. Chão em imagem (assets/maps/campus_praca.png) + props em sprites com y-sort
(árvores, postes, bancos, plantas) com colisão só no tronco/base. Reescreve scenes/levels/campus_praca.tscn."""
import math, os, re, sys
import numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "art"))
from common import Cv, P, ROOT
W, H = 640, 1280
rng = np.random.default_rng(12)
yy, xx = np.mgrid[0:H, 0:W]
def box(x0, y0, x1, y1): return (xx >= x0) & (xx < x1) & (yy >= y0) & (yy < y1)
def nz(m): return rng.normal(0, m, (H, W, 1))
a = np.zeros((H, W, 3), float)
# ---------------- base: pedra cinza em lajes grandes (32x16, fiadas desencontradas)
by = yy // 16; bx = (xx + (by % 2) * 16) // 32
edge = (yy % 16 == 0) | ((xx + (by % 2) * 16) % 32 == 0)
shade = 156 + ((bx * 5 + by * 3) % 5 - 2) * 2
a[:] = np.stack([shade, shade, shade + 4], -1) + nz(1.5)
a[edge] = (112, 112, 120)
a[(yy % 16 == 1) & ~edge] = a[(yy % 16 == 1) & ~edge] + 8
# ---------------- helpers de piso
def tactile(m):
    ty, tx = yy % 4, xx % 4
    c = np.array([232, 192, 36]) + nz(1.5)
    c = np.where(((tx == 1) & (ty == 1))[..., None], np.array([252, 226, 100]), c)
    c = np.where(((tx == 3) & (ty == 3))[..., None], np.array([176, 138, 20]), c)
    a[m] = c[m]
def sand(m):
    c = np.array([232, 214, 160]) + nz(2.5)
    a[m] = c[m]
def grass(m):
    c = np.array([94, 150, 70]) + nz(4)
    c += np.sin(xx * 0.35 + yy * 0.2)[..., None] * 2.5
    a[m] = c[m]
def border(m, w=4):
    from scipy import ndimage as ndi
    er = ndi.binary_erosion(m, iterations=w)
    ring = m & ~er
    tactile(ring)
    dark = ndi.binary_dilation(m, iterations=1) & ~m; a[dark] = (150, 120, 20)
# ---------------- tapete vermelho (x 256..368), tijolinho 8x4 consistente
CX0, CX1 = 256, 368
def carpet(m):
    r = (yy // 4); bxx = (xx + (r % 2) * 4) // 8
    mortar = (yy % 4 == 3) | ((xx + (r % 2) * 4) % 8 == 7)
    v = ((bxx * 7 + r * 13) % 5 - 2) * 2.2
    c = np.stack([150 + v, 88 + v * 0.6, 90 + v * 0.6], -1)
    c[mortar] = (124, 68, 72)
    c[(yy % 4 == 0) & ~mortar] += 8
    a[m] = c[m]
# ---------------- regiões
carpet_m = box(CX0, 24, CX1, 1196)
# alargamento do tapete na entrada (degraus amarelos como no anexo 2)
carpet_m |= box(208, 1130, CX1, 1196) | box(176, 1160, CX1, 1196)
carpet(carpet_m)
tactile(box(CX0 - 8, 24, CX0, 1130)); tactile(box(CX1, 24, CX1 + 8, 1130))
tactile(box(208 - 8, 1130, 208, 1196)); tactile(box(176 - 8, 1160, 176, 1196)); tactile(box(176, 1196, CX1 + 8, 1204)); tactile(box(CX1, 1130, CX1 + 8, 1204))
# canteiros laterais (areia) ao longo do tapete
strips = [box(376, 96, 424, 640), box(200, 96, 248, 640)]
for s in strips:
    sand(s); border(s, 4)
# pátio de areia (esquerda, parte baixa)
court = box(40, 700, 248, 1130)
sand(court); a[box(40, 700, 244, 1130) & ((xx + yy) % 7 == 0) & (rng.random((H, W)) < 0.18)] = (212, 192, 138)
for i, y0 in enumerate(range(700, 760, 12)):                       # degraus de pedra no canto noroeste (anexo 2)
    a[box(40 - 0, y0, 40 + 36 - i * 8, y0 + 12)] = (150, 150, 156)
a[box(36, 700, 40, 1130)] = (92, 92, 100); a[box(40, 1124, 244, 1130)] = (96, 96, 104)
tactile(box(244, 700, 248, 1130))
# gramado à direita (x 568..640) com cerca baixa amarela
gr = box(568, 0, 640, 900); grass(gr); border(gr, 4)
# faixas amarelas da via (x 488) e calçada
a[box(486, 0, 490, 1090)] = (222, 184, 40); a[box(486, 0, 487, 1090)] = (252, 226, 100)
# asfalto na parte baixa + faixas de pedestre / cones
asph = box(216, 1204, 600, 1280)
c = np.array([66, 66, 72]) + nz(3); a[asph] = c[asph]; a[box(216, 1204, 600, 1206)] = (90, 90, 98)
a[box(486, 1204, 490, 1280)] = (222, 184, 40)
# concreto liso à esquerda embaixo
conc = box(0, 1130, 176, 1280) | box(0, 1196, 216, 1280)
c = np.array([170, 172, 168]) + nz(2); a[conc] = c[conc]
a[box(0, 1130, 176, 1132)] = (126, 128, 124)
# faixas de pedestre (cruzamentos nos vãos dos canteiros)
for (x0, x1) in ((40, 196), (432, 560)):
    for y0 in (384, 414):
        a[box(x0, y0, x1, y0 + 14)] = (104, 104, 112)
        for xs in range(x0 + 6, x1 - 8, 18): a[box(xs, y0 + 2, xs + 10, y0 + 12)] = (238, 238, 240)
# soleira escura no topo (portão do campus)
a[box(240, 0, 384, 24)] = (74, 76, 84); a[box(240, 22, 384, 24)] = (120, 122, 132)
# ---------------- prédio dos fundos da portaria (x 24..136, y 960..1135) com porta frontal
a[box(24, 960, 136, 1060)] = (116, 122, 138)
for y in range(960, 1060, 5):
    a[y:y + 1, 24:136] = (84, 90, 106); a[y + 1:y + 2, 24:136] = (140, 146, 162)
a[box(24, 1058, 136, 1066)] = (98, 100, 112)
f = box(24, 1066, 136, 1124); a[f] = (238, 240, 246) + nz(1.5)[f]
a[box(24, 1066, 136, 1068)] = (190, 192, 204); a[box(134, 1066, 136, 1124)] = (176, 178, 190)
for wx in (40, 116):
    pass
for wx in (36,):
    a[box(wx, 1078, wx + 30, 1106)] = (60, 66, 80); a[box(wx + 2, 1080, wx + 28, 1104)] = (74, 124, 150); a[box(wx + 14, 1080, wx + 16, 1104)] = (60, 66, 80); a[box(wx + 2, 1080, wx + 28, 1086)] = (118, 168, 192)
a[box(98, 1076, 126, 1124)] = (70, 74, 88); a[box(101, 1079, 123, 1124)] = (86, 140, 168); a[box(101, 1079, 123, 1089)] = (124, 176, 202); a[box(111, 1079, 113, 1124)] = (70, 74, 88)
a[box(24, 1124, 136, 1136)] = (150, 100, 72)
for y in range(1124, 1136):
    for x in range(24, 136):
        by2 = (y - 1124) // 6; 
        if (y - 1124) % 6 == 0 or (x + (by2 % 2) * 6) % 12 == 0: a[y, x] = (104, 70, 52)
a[box(24, 1136, 136, 1144)] *= 0.78                                      # sombra no chão
a[box(96, 1124, 128, 1130)] = (170, 172, 184)                              # soleira da porta
# ---------------- sombras suaves e acabamento
a[box(CX0, 24, CX1, 30)] *= 0.86
img = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
img.save(os.path.join(ROOT, "assets/maps/campus_praca.png"))

# ================================================================= PROPS (sprites)
def save(c, name): c.save(os.path.join(ROOT, "assets/props/campus/%s.png" % name))
def tree(fruit=False, seed=0):
    r = np.random.RandomState(seed); w, h = 48, 58
    c = Image.new("RGBA", (w, h), (0, 0, 0, 0)); px = c.load(); d = ImageDraw.Draw(c)
    d.ellipse([6, 46, 42, 57], fill=(0, 0, 0, 56))                                   # sombra no chão
    d.rectangle([21, 34, 26, 53], fill=(86, 58, 40, 255)); d.rectangle([21, 34, 22, 53], fill=(120, 84, 56, 255)); d.rectangle([26, 34, 26, 53], fill=(58, 38, 28, 255))
    for yy_ in range(0, 46):
        for xx_ in range(0, 48):
            dd = math.hypot(xx_ - 24, yy_ - 22)
            rr = 21 + 1.6 * math.sin(math.atan2(yy_ - 22, xx_ - 24) * 5 + seed) + 1.0 * math.sin(math.atan2(yy_ - 22, xx_ - 24) * 9)
            if dd < rr:
                lit = max(-1, min(1, ((xx_ - 24) * -0.6 + (yy_ - 22) * -0.8) / 21))
                col = (int(36 + lit * 22), int(104 + lit * 50), int(48 + lit * 18), 255)
                px[xx_, yy_] = col
            elif dd < rr + 1.4: px[xx_, yy_] = (14, 52, 30, 255)
    for _ in range(70):                                                                 # folhagem em tufos
        ang = r.rand() * 6.28; q = r.rand() * 18
        x, y = int(24 + math.cos(ang) * q), int(22 + math.sin(ang) * q)
        light = r.rand() < 0.55
        for dx in range(-2, 3):
            for dy in range(-2, 2):
                if dx * dx + dy * dy <= 4 and 0 <= x + dx < w and 0 <= y + dy < h and px[x + dx, y + dy][3] and px[x + dx, y + dy][:3] != (14, 52, 30):
                    px[x + dx, y + dy] = (104, 184, 80, 255) if (light and dy <= 0) else (24, 70, 38, 255)
    if fruit:
        for _ in range(16):
            ang = r.rand() * 6.28; q = r.rand() * 17; x, y = int(24 + math.cos(ang) * q), int(22 + math.sin(ang) * q)
            px[x, y] = (232, 98, 52, 255); px[x + 1, y] = (255, 150, 80, 255)
    return c
def stump():
    c = Cv(20, 20); c.ell(1, 15, 18, 19, (0, 0, 0, 50)); c.rect(4, 6, 15, 16, P["wood2"]); c.rect(4, 6, 6, 16, P["wood"]); c.ell(3, 3, 16, 9, P["wood"]); c.ell(5, 4, 14, 8, P["tan"]); c.ell(7, 5, 12, 7, P["wood"])
    return c.outline().img
def shrub(kind="round"):
    c = Cv(20, 18); c.ell(1, 13, 18, 17, (0, 0, 0, 50))
    if kind == "round":
        c.ell(2, 3, 17, 15, P["g1"]); c.ell(3, 3, 14, 11, P["g2"]); c.ell(5, 4, 11, 8, P["g3"]); c.pt(7, 5, P["g4"])
    else:
        c.rect(7, 12, 11, 16, P["wood2"]); c.ell(4, 1, 15, 14, P["g1"]); c.ell(5, 2, 12, 10, P["g2"]); c.ell(7, 3, 11, 7, P["g3"])
    return c.outline().img
def plants(kind):
    c = Cv(18, 16); c.ell(1, 12, 16, 15, (0, 0, 0, 40))
    if kind == "agave":
        for ang in range(0, 360, 40):
            x = 9 + int(math.cos(math.radians(ang)) * 5); y = 8 + int(math.sin(math.radians(ang)) * 3); c.line(9, 9, x, y, P["g2"])
        c.ell(6, 6, 12, 11, P["g3"])
    else:
        c.ell(2, 5, 15, 13, P["g1"]); c.ell(3, 5, 13, 11, P["g2"])
        for x, y in ((5, 6), (9, 5), (12, 8), (7, 9)): c.pt(x, y, (170, 80, 210, 255)); c.pt(x + 1, y, (220, 150, 250, 255))
    return c.outline().img
def lamp():
    c = Cv(14, 46); c.ell(2, 41, 11, 45, (0, 0, 0, 50)); c.rect(6, 12, 7, 42, P["slate"]); c.rect(5, 40, 8, 43, P["gray"]); c.rect(3, 6, 10, 12, (250, 238, 180, 255)); c.rect(4, 7, 9, 10, (255, 252, 220, 255)); c.rect(2, 4, 11, 6, P["slate"])
    return c.outline().img
def bench():
    c = Cv(30, 18); c.ell(1, 14, 28, 17, (0, 0, 0, 50)); c.rect(2, 3, 27, 7, P["wood"]); c.rect(2, 3, 27, 4, P["tan"]); c.rect(2, 8, 27, 12, P["wood2"]); c.rect(3, 12, 5, 16, P["slate"]); c.rect(24, 12, 26, 16, P["slate"])
    return c.outline().img
def cone():
    c = Cv(12, 16); c.ell(1, 12, 10, 15, (0, 0, 0, 50)); 
    for i in range(10): c.rect(6 - 1 - i // 2, 2 + i, 6 + i // 2, 2 + i, P["orange"])
    c.rect(3, 8, 8, 9, (250, 250, 250, 255)); c.rect(1, 11, 10, 13, P["slate"])
    return c.outline().img
sprites = {"arvore_a": tree(False, 1), "arvore_b": tree(True, 5), "arvore_c": tree(False, 9), "toco": stump(), "arbusto": shrub("round"), "topiaria": shrub("topiary"),
           "agave": plants("agave"), "flores": plants("flores"), "poste": lamp(), "banco": bench(), "cone": cone()}
for k, v in sprites.items(): save(v, k)
SZ = {k: v.size for k, v in sprites.items()}
# ================================================================= colocações (pés) e colisões
placements = []
def put(name, x, y, box_=None): placements.append((name, x, y, box_))
TR = (10, 8)
# canteiro direito (anexo 2/3): árvores, tocos, arbustos e flores
for y, n in ((150, "arbusto"), (190, "topiaria"), (232, "toco"), (276, "arbusto"), (320, "flores"), (368, "toco"), (420, "topiaria"), (470, "arbusto"), (520, "toco"), (580, "flores"), (620, "arbusto")):
    put(n, 400, y, (12, 8) if n in ("toco", "arbusto", "topiaria") else None)
put("arvore_b", 416, 330, TR); put("arvore_a", 392, 560, TR)
# canteiro esquerdo
for y, n in ((140, "arbusto"), (210, "flores"), (260, "toco"), (330, "arbusto"), (460, "flores"), (520, "arbusto"), (590, "topiaria")):
    put(n, 224, y, (12, 8) if n in ("toco", "arbusto", "topiaria") else None)
put("arvore_a", 214, 480, TR); put("arvore_c", 230, 250, TR)
for y in (130, 260, 520, 660): put("poste", 380, y, (6, 6))
for y in (200, 440, 600): put("poste", 244, y, (6, 6))
put("banco", 224, 300, (26, 8)); put("banco", 224, 540, (26, 8)); put("banco", 416, 200, (26, 8)); put("banco", 416, 500, (26, 8))
# pátio de areia
for (n, x, y, b) in (("arvore_b", 92, 840, TR), ("arvore_a", 170, 930, TR), ("arvore_c", 190, 1040, TR), ("toco", 196, 800, (14, 8)), ("agave", 70, 760, None), ("agave", 150, 990, None),
                      ("agave", 200, 1060, None), ("flores", 66, 900, None), ("poste", 120, 780, (6, 6)), ("poste", 70, 880, (6, 6)), ("poste", 190, 880, (6, 6))):
    put(n, x, y, b)
# direita (grama) e entrada
for y in (150, 300, 460, 620, 780): put("arvore_a" if (y // 10) % 2 else "arvore_b", 604, y, TR)
put("arvore_c", 620, 220, TR); put("arvore_a", 596, 540, TR)
put("cone", 392, 1210, (8, 6)); put("cone", 330, 1226, (8, 6)); put("cone", 520, 1236, (8, 6)); put("cone", 560, 1240, (8, 6)); put("cone", 176, 1210, (8, 6))
# ================================================================= cena
shapes = {}
def sh(w, h):
    k = "s%dx%d" % (w, h); shapes[k] = (w, h); return k
N = []
N.append('[node name="CampusPraca" type="Node2D"]\nscript = ExtResource("lvl")\nlevel_id = "campus_praca"\nuse_camera_limits = true\ncamera_limits = Rect2i(0, 0, %d, %d)\n' % (W, H))
N.append('[node name="Mapa" type="Sprite2D" parent="."]\nz_index = -10\ntexture = ExtResource("tex")\ncentered = false\n')
N.append('[node name="Colisoes" type="StaticBody2D" parent="."]\n')
solids = [("LimiteEsq", -8, 0, 16, H), ("LimiteDir", W - 8, 0, 16, H), ("LimiteTopo", 0, 0, W, 24), ("LimiteBaixo", 0, H - 8, W, 16),
          ("Predio", 24, 960, 112, 176), ("CanteiroDirA", 376, 96, 48, 284), ("CanteiroDirB", 376, 430, 48, 210),
          ("CanteiroEsqA", 200, 96, 48, 284), ("CanteiroEsqB", 200, 430, 48, 210), ("Gramado", 560, 0, 80, 900),
          ("MuroPatioEsq", 32, 700, 8, 430), ("PatioNorte", 40, 696, 168, 4)]
for n, x, y, w, h in solids:
    N.append('[node name="%s" type="CollisionShape2D" parent="Colisoes"]\nposition = Vector2(%g, %g)\nshape = SubResource("%s")\n' % (n, x + w / 2, y + h / 2, sh(w, h)))
N.append('[node name="Entities" type="Node2D" parent="."]\ny_sort_enabled = true\n')
for i, (name, x, y, b) in enumerate(placements):
    w, h = SZ[name]
    node = "P%d_%s" % (i, name)
    N.append('[node name="%s" type="StaticBody2D" parent="Entities"]\nposition = Vector2(%g, %g)\n' % (node, x, y))
    if b: N.append('[node name="Shape" type="CollisionShape2D" parent="Entities/%s"]\nposition = Vector2(0, %g)\nshape = SubResource("%s")\n' % (node, -b[1] / 2, sh(*b)))
    N.append('[node name="Sprite" type="Sprite2D" parent="Entities/%s"]\ntexture = ExtResource("t_%s")\ncentered = false\noffset = Vector2(%g, %g)\n' % (node, name, -w // 2, -h))
sh(24, 16)
N.append('[node name="VoltarPortaria" type="Area2D" parent="."]\nposition = Vector2(112, 1132)\nscript = ExtResource("ent")\ntarget_level = "res://scenes/onboarding/registration_area.tscn"\ntarget_position = Vector2(569, -185)\ndisplay_name = "Portaria"\n')
N.append('[node name="CollisionShape2D" type="CollisionShape2D" parent="VoltarPortaria"]\nshape = SubResource("s24x16")\n')
N.append('[node name="PlayerSpawn" type="Marker2D" parent="."]\nposition = Vector2(112, 1156)\n')
head = '[gd_scene format=3]\n\n[ext_resource type="Texture2D" path="res://assets/maps/campus_praca.png" id="tex"]\n[ext_resource type="Script" path="res://scripts/world/level_base.gd" id="lvl"]\n[ext_resource type="Script" path="res://scripts/world/area_entrance.gd" id="ent"]\n'
for k in sprites: head += '[ext_resource type="Texture2D" path="res://assets/props/campus/%s.png" id="t_%s"]\n' % (k, k)
head += '\n' + ''.join('[sub_resource type="RectangleShape2D" id="%s"]\nsize = Vector2(%d, %d)\n\n' % (k, w, h) for k, (w, h) in shapes.items())
open(os.path.join(ROOT, "scenes/levels/campus_praca.tscn"), "w").write(head + '\n'.join(N))
# interior -> campus: chegada ao lado da porta
p = os.path.join(ROOT, "scenes/onboarding/registration_area.tscn"); s = open(p).read()
s = re.sub(r'(name="EntradaCampus"[^\n]*\n(?:[^\n]*\n)*?target_position = Vector2\()[^)]*(\))', lambda m: m.group(1) + "112, 1156" + m.group(2), s, count=1)
open(p, "w").write(s)
print("campus ok", len(placements), "props")
