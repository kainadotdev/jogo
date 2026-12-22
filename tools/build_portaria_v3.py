#!/usr/bin/env python3
"""Portaria v3 — fiel às referências do IFRN CNAT (as imagens enviadas são o PADRÃO): usa os mapas de referência
como arte de fundo (nativo, sem reamostrar) e deriva colisões/entidades a partir deles.
  interior : assets/maps/portaria_interior.png  (552x552)  <- entradadentro
  praça    : assets/maps/campus_praca.png        (648x1152) <- tapetevermelho1 (entrada, portaria à esquerda)
  corredor : assets/maps/campus_corredor.png     (648x1152) <- tapetevermelho2 (continuação)
Mundo = pixel da imagem (Mapa em (0,0), sem deslocamento)."""
import json, os, re, shutil, sys
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
SRC = sys.argv[1] if len(sys.argv) > 1 else "/mnt/user-data/uploads"
def cp(a, b): shutil.copy(os.path.join(SRC, a), os.path.join(ROOT, "assets/maps", b))
cp("entradadentro_1.png", "portaria_interior.png"); cp("tapetevermelho1_1.png", "campus_praca.png"); cp("tapetevermelho2_1.png", "campus_corredor.png")

# =============================================================== colisões do interior (da própria imagem)
im = np.array(Image.open(os.path.join(ROOT, "assets/maps/portaria_interior.png")).convert("RGB")).astype(int)
H, W = im.shape[:2]
R, G, B = im[..., 0], im[..., 1], im[..., 2]
neutral = (np.abs(R - B) <= 9) & (np.abs(R - G) <= 9)
floor = neutral & (R >= 138)
brick = (R > 120) & (R - G > 30) & (G < 120) & (B < 130)                      # tijolo vermelho
yellow = (R > 190) & (G > 150) & (B < 110)                                   # piso tátil
walk = (floor | brick | yellow) & ~(B - R > 22)
walk[:, 505:] &= ~(R[:, 505:] < 120)                                                # faixa cinza escura à direita = fora
BLK = 6
gh, gw = H // BLK, W // BLK
wb = walk[:gh * BLK, :gw * BLK].reshape(gh, BLK, gw, BLK).mean(axis=(1, 3))
free = wb >= 0.5
free = ndi.binary_opening(free, iterations=1) | free & ndi.binary_dilation(ndi.binary_opening(free, iterations=1), iterations=1)
# porta da sala de cadastro (vão no batente da parede esquerda da sala): x 286..312, y 272..306 livres
free[272 // BLK:306 // BLK + 1, 286 // BLK:312 // BLK + 1] = True
near = ndi.binary_dilation(free, iterations=5)
solid = (~free) & near
rects, open_ = [], {}
for y in range(gh + 1):
    runs = []
    if y < gh:
        x = 0
        while x < gw:
            if solid[y, x]:
                s0 = x
                while x < gw and solid[y, x]: x += 1
                runs.append((s0, x))
            else: x += 1
    new = {}
    for r in runs: new[r] = open_.pop(r) if r in open_ else y
    for r, ys in open_.items(): rects.append((r[0] * BLK, ys * BLK, r[1] * BLK, y * BLK))
    open_ = new
wall_rects = [dict(x=a, y=b, w=c - a, h=d - b) for a, b, c, d in rects]
json.dump(dict(note="Colisões do interior (mundo=pixel da imagem). Gerado por tools/build_portaria_v3.py", rects=wall_rects), open(os.path.join(ROOT, "data/portaria_paredes.json"), "w"))
print("interior:", len(wall_rects), "retângulos de colisão")

# =============================================================== cena do interior (reescrita limpa)
old = open("/home/claude/area_v2_backup.tscn").read()
def block(name, parent=None):
    parts = re.split(r'(?=\n\[node )', old)
    for b in parts:
        m = re.match(r'\n\[node name="%s"[^\n]*?(?: parent="([^"]*)")?' % re.escape(name), b)
        if m and (parent is None or m.group(1) == parent): return b.strip('\n')
    raise KeyError(name)
def clean(t): return re.sub(r' unique_id=\d+', '', t)
subs = {}
for k in ("rs6", "rs7", "rs8", "rs9", "rs10", "rs12", "bndTop", "bndBot", "n32x6"):
    m = re.search(r'\[sub_resource type="RectangleShape2D" id="%s"\]\nsize = Vector2\(([^)]*)\)' % k, old)
    if m: subs[k] = m.group(1)
extra = {}
def sub(w, h):
    k = "w%gx%g" % (w, h); extra[k] = (w, h); return k
head = '''[gd_scene format=3 uid="uid://dsvtx75hgrkju"]

[ext_resource type="Script" uid="uid://b2tisgytrixa1" path="res://scripts/world/level_base.gd" id="1"]
[ext_resource type="Texture2D" path="res://assets/maps/portaria_interior.png" id="2_map"]
[ext_resource type="Script" uid="uid://dycyqh053nqfk" path="res://scripts/world/npc.gd" id="4"]
[ext_resource type="Script" uid="uid://dypkl8r8poy0h" path="res://scripts/onboarding/turnstile.gd" id="5"]
[ext_resource type="Script" uid="uid://d1sbha18vb3b1" path="res://scripts/onboarding/registration_sequence.gd" id="6"]
[ext_resource type="Script" uid="uid://cxcepd8ek4nj7" path="res://scripts/world/area_transition.gd" id="7"]
[ext_resource type="PackedScene" path="res://scenes/onboarding/character_creator.tscn" id="9"]
[ext_resource type="Texture2D" path="res://assets/onboarding/grade_porteiro.png" id="grade"]
[ext_resource type="Texture2D" path="res://assets/onboarding/mesa_cadastro.png" id="mesa"]
[ext_resource type="Texture2D" path="res://assets/onboarding/cadeira_atendente.png" id="cadA"]
[ext_resource type="Script" path="res://scripts/onboarding/registration_clerk.gd" id="sc_clerk"]
[ext_resource type="Script" path="res://scripts/world/ambient_student.gd" id="sc_stud"]
[ext_resource type="Script" path="res://scripts/world/screen_flash.gd" id="sc_flash"]

'''
N = ['[node name="RegistrationArea" type="Node2D"]\nscript = ExtResource("1")\nlevel_id = "registration_area"\n',
     '[node name="Mapa" type="Sprite2D" parent="."]\nz_index = -10\ntexture = ExtResource("2_map")\ncentered = false\n',
     '[node name="Bounds" type="StaticBody2D" parent="."]\n']
for n, x, y, w, h in (("Top", 276, -8, 600, 16), ("Bottom", 276, 560, 600, 16), ("Left", -8, 276, 16, 600), ("Right", 560, 276, 16, 600)):
    N.append('[node name="%s" type="CollisionShape2D" parent="Bounds"]\nposition = Vector2(%g, %g)\nshape = SubResource("%s")\n' % (n, x, y, sub(w, h)))
N.append('[node name="Paredes" type="StaticBody2D" parent="."]\n')
for i, r in enumerate(wall_rects):
    N.append('[node name="P%d" type="CollisionShape2D" parent="Paredes"]\nposition = Vector2(%g, %g)\nshape = SubResource("%s")\n' % (i + 1, r["x"] + r["w"] / 2, r["y"] + r["h"] / 2, sub(r["w"], r["h"])))
N.append('[node name="Entities" type="Node2D" parent="."]\ny_sort_enabled = true\n')
# porteiro (na ponta esquerda do balcão em L)
N.append('[node name="Porteiro" type="Area2D" parent="Entities" groups=["onb_doorman"]]\nposition = Vector2(84, 306)\nscript = ExtResource("4")\ncharacter_id = "porteiro"\ndialogue_id = "porteiro_cadastro"\n')
N.append('[node name="CollisionShape2D" type="CollisionShape2D" parent="Entities/Porteiro"]\nposition = Vector2(45, -4)\nshape = SubResource("rs6")\n')
# catracas (4) no salão de cima, logo abaixo da entrada vermelha
TY = 118
for i, cx in enumerate((272, 328, 384, 440)):
    n = "Catraca%d" % (i + 1)
    N.append('[node name="%s" type="Area2D" parent="Entities" groups=["onb_turnstile"]]\nposition = Vector2(%g, %g)\nscript = ExtResource("5")\n' % (n, cx, TY))
    N.append('[node name="CollisionShape2D" type="CollisionShape2D" parent="Entities/%s"]\nposition = Vector2(0, -10)\nshape = SubResource("rs7")\n' % n)
    N.append('[node name="Frame" type="StaticBody2D" parent="Entities/%s"]\n' % n)
    N.append('[node name="Housing" type="CollisionShape2D" parent="Entities/%s/Frame"]\nposition = Vector2(-11.5, -17)\nshape = SubResource("rs8")\n' % n)
    N.append('[node name="Post" type="CollisionShape2D" parent="Entities/%s/Frame"]\nposition = Vector2(14, -13)\nshape = SubResource("rs9")\n' % n)
    N.append('[node name="Blocker" type="StaticBody2D" parent="Entities/%s"]\n' % n)
    N.append('[node name="CollisionShape2D" type="CollisionShape2D" parent="Entities/%s/Blocker"]\nposition = Vector2(3, -16)\nshape = SubResource("rs10")\n' % n)
def grade(name, x, y):
    return ('[node name="%s" type="StaticBody2D" parent="Entities"]\nposition = Vector2(%g, %g)\n\n[node name="Shape" type="CollisionShape2D" parent="Entities/%s"]\nposition = Vector2(0, -3)\nshape = SubResource("n32x6")\n\n'
            '[node name="Sprite" type="Sprite2D" parent="Entities/%s"]\ntexture = ExtResource("grade")\ncentered = false\noffset = Vector2(-16, -24)\n') % (name, x, y, name, name)
for i, gx in enumerate((248, 300, 356, 412, 470)): N.append(grade("GradeLinha%d" % (i + 1), gx, TY + 8))      # fecham a linha das catracas
for i, gx in enumerate((66, 98)): N.append(grade("GradeCabine%d" % (i + 1), gx, 292))                         # portão da cabine do porteiro
# sala de cadastro (direita): mesa principal + atendente sentada
N.append('[node name="MesaCadastro" type="StaticBody2D" parent="Entities"]\nposition = Vector2(415, 402)\n\n[node name="Shape" type="CollisionShape2D" parent="Entities/MesaCadastro"]\nposition = Vector2(0, -5)\nshape = SubResource("%s")\n\n[node name="Sprite" type="Sprite2D" parent="Entities/MesaCadastro"]\ntexture = ExtResource("mesa")\ncentered = false\noffset = Vector2(-40, -38)\n' % sub(72, 10))
N.append('[node name="CadeiraAtendente" type="Sprite2D" parent="Entities"]\nposition = Vector2(415, 378)\ntexture = ExtResource("cadA")\ncentered = false\noffset = Vector2(-12, -26)\n')
N.append('[node name="Atendente" type="Area2D" parent="Entities"]\nposition = Vector2(415, 380)\nscript = ExtResource("sc_clerk")\ncharacter_id = "atendente"\n')
N.append('[node name="CollisionShape2D" type="CollisionShape2D" parent="Entities/Atendente"]\nposition = Vector2(0, -4)\nshape = SubResource("%s")\n' % sub(76, 56))
def aluno(name, x, y, gender, skin, hair, hcol, outfit, facing):
    return ('[node name="%s" type="StaticBody2D" parent="Entities"]\nposition = Vector2(%g, %g)\nscript = ExtResource("sc_stud")\ngender = "%s"\nskin = "%s"\nhair = "%s"\nhair_color = "%s"\noutfit = "%s"\nfacing = %d\n' % (name, x, y, gender, skin, hair, hcol, outfit, facing))
for a in (("AlunoSala1", 466, 318, "feminino", "morena", "coque", "preto", "farda", 2), ("AlunoSala2", 352, 452, "masculino", "parda", "curto", "castanho", "camiseta", 1),
          ("AlunoFila", 380, 440, "masculino", "escura", "raspado", "preto", "jaqueta_verde", 3),
          ("AlunoHall1", 76, 420, "feminino", "clara", "longo", "loiro", "farda", 1), ("AlunoHall2", 264, 372, "masculino", "palido", "cacheado", "castanho", "jaqueta_azul", 2),
          ("AlunoHall3", 190, 440, "feminino", "morena", "longo", "preto", "farda", 3), ("AlunoHall4", 208, 440, "masculino", "clara", "curto", "castanho", "camiseta", 3),
          ("AlunoHall5", 300, 80, "neutro", "parda", "cacheado", "castanho", "camiseta", 0), ("AlunoEscritorio", 66, 128, "masculino", "clara", "curto", "castanho", "farda", 3)):
    N.append(aluno(*a))
# zona de chegada (norte das catracas), sequência, criador, flash
N.append('[node name="AccessGoal" type="Area2D" parent="." groups=["onb_goal"]]\nposition = Vector2(364, 78)\ncollision_layer = 0\ncollision_mask = 2\n')
N.append('[node name="CollisionShape2D" type="CollisionShape2D" parent="AccessGoal"]\nshape = SubResource("%s")\n' % sub(228, 52))
N.append(clean(block("Sequence")))
N.append(clean(block("CreatorLayer")))
N.append(clean(block("CharacterCreator", "CreatorLayer")))
N.append('[node name="FlashLayer" type="CanvasLayer" parent="."]\nscript = ExtResource("sc_flash")\n')
# saída para a rua (inferior esquerda) e entrada para o campus (topo direito, tapete vermelho)
N.append('[node name="SaidaPortaria" type="Area2D" parent="."]\nposition = Vector2(62, 516)\nscript = ExtResource("7")\ntarget_level = "res://scenes/levels/portaria_exterior.tscn"\ntarget_position = Vector2(672, 116)\n')
N.append('[node name="CollisionShape2D" type="CollisionShape2D" parent="SaidaPortaria"]\nshape = SubResource("%s")\n' % sub(72, 14))
N.append('[node name="EntradaCampus" type="Area2D" parent="." ]\nposition = Vector2(436, 12)\nscript = ExtResource("7")\ntarget_level = "res://scenes/levels/campus_praca.tscn"\ntarget_position = Vector2(250, 935)\n')
N.append('[node name="CollisionShape2D" type="CollisionShape2D" parent="EntradaCampus"]\nshape = SubResource("%s")\n' % sub(130, 14))
N.append('[node name="PlayerSpawn" type="Marker2D" parent="."]\nposition = Vector2(86, 486)\n')
sd = ''.join('[sub_resource type="RectangleShape2D" id="%s"]\nsize = Vector2(%s)\n\n' % (k, v) for k, v in subs.items() if k in ("rs6", "rs7", "rs8", "rs9", "rs10", "n32x6"))
sd += ''.join('[sub_resource type="RectangleShape2D" id="%s"]\nsize = Vector2(%g, %g)\n\n' % (k, w, h) for k, (w, h) in extra.items())
open(os.path.join(ROOT, "scenes/onboarding/registration_area.tscn"), "w").write(head + sd + '\n'.join(N).replace('parent="." ]', 'parent="."]') + '\n')

# =============================================================== cenas do campus (praça = tapete 1, corredor = tapete 2)
def campus(path, level_id, w, h, blocks, extra_nodes, zones, spawn):
    shp = {}
    def s(ww, hh):
        k = "c%gx%g" % (ww, hh); shp[k] = (ww, hh); return k
    out = ['[node name="%s" type="Node2D"]\nscript = ExtResource("lvl")\nlevel_id = "%s"\nuse_camera_limits = true\ncamera_limits = Rect2i(0, 0, %d, %d)\n' % (level_id.title().replace("_", ""), level_id, w, h),
           '[node name="Mapa" type="Sprite2D" parent="."]\nz_index = -10\ntexture = ExtResource("tex")\ncentered = false\n',
           '[node name="Colisoes" type="StaticBody2D" parent="."]\n']
    for i, (x, y, ww, hh) in enumerate(blocks + [(-16, -16, 16, h + 32), (w, -16, 16, h + 32), (-16, -16, w + 32, 16), (-16, h, w + 32, 16)]):
        out.append('[node name="C%d" type="CollisionShape2D" parent="Colisoes"]\nposition = Vector2(%g, %g)\nshape = SubResource("%s")\n' % (i, x + ww / 2, y + hh / 2, s(ww, hh)))
    out.append('[node name="Entities" type="Node2D" parent="."]\ny_sort_enabled = true\n')
    for name, (x, y, ww, hh), tl, tp in zones:
        out.append('[node name="%s" type="Area2D" parent="."]\nposition = Vector2(%g, %g)\nscript = ExtResource("trans")\ntarget_level = "%s"\ntarget_position = Vector2(%g, %g)\n' % (name, x, y, tl, tp[0], tp[1]))
        out.append('[node name="CollisionShape2D" type="CollisionShape2D" parent="%s"]\nshape = SubResource("%s")\n' % (name, s(ww, hh)))
    out.append('[node name="PlayerSpawn" type="Marker2D" parent="."]\nposition = Vector2(%g, %g)\n' % spawn)
    hd = '[gd_scene format=3]\n\n[ext_resource type="Texture2D" path="res://assets/maps/%s.png" id="tex"]\n[ext_resource type="Script" path="res://scripts/world/level_base.gd" id="lvl"]\n[ext_resource type="Script" path="res://scripts/world/area_transition.gd" id="trans"]\n\n' % level_id
    hd += ''.join('[sub_resource type="RectangleShape2D" id="%s"]\nsize = Vector2(%g, %g)\n\n' % (k, a, b) for k, (a, b) in shp.items())
    open(os.path.join(ROOT, path), "w").write(hd + '\n'.join(out) + '\n')
PRACA = [(0, 600, 121, 266), (0, 140, 22, 370), (332, 0, 30, 606), (570, 0, 78, 906), (572, 960, 76, 170), (575, 1126, 73, 26), (290, 1126, 285, 26), (168, 0, 80, 76),
         (62, 436, 20, 12), (157, 656, 20, 12), (155, 190, 20, 12), (180, 208, 20, 12), (168, 466, 24, 18), (344, 636, 16, 34), (288, 290, 50, 24),
         (366, 894, 12, 10), (341, 916, 12, 10), (461, 870, 12, 10), (461, 916, 12, 10), (341, 1108, 12, 10), (438, 1108, 12, 10), (455, 935, 30, 150),
         (152, 283, 8, 8), (105, 452, 8, 8), (176, 682, 8, 8), (28, 530, 12, 16), (52, 530, 12, 16)]
campus("scenes/levels/campus_praca.tscn", "campus_praca", 648, 1152, PRACA, [],
       [("VoltaPortaria", (200, 975, 170, 14), "res://scenes/onboarding/registration_area.tscn", (436, 46)),
        ("ParaCorredor", (290, 6, 80, 12), "res://scenes/levels/campus_corredor.tscn", (290, 1110))], (250, 935))
CORR = [(240, 0, 95, 22), (0, 0, 28, 215), (0, 355, 28, 625), (0, 1078, 28, 74), (212, 62, 34, 140), (212, 255, 34, 52), (212, 350, 34, 632), (212, 1050, 34, 94),
        (330, 62, 32, 188), (330, 256, 32, 730), (330, 1050, 32, 94), (568, 36, 80, 190), (568, 278, 80, 114), (568, 470, 80, 118), (568, 660, 80, 44), (568, 782, 80, 200), (456, 648, 26, 100)]
campus("scenes/levels/campus_corredor.tscn", "campus_corredor", 648, 1152, CORR, [],
       [("ParaPraca", (290, 1146, 84, 10), "res://scenes/levels/campus_praca.tscn", (290, 40))], (290, 1110))
print("cenas escritas")
