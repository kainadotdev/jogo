#!/usr/bin/env python3
"""Interior da portaria (v2) a partir de um mapa de tiles de 16 px: TODOS os blocos de chão têm o mesmo tamanho e as
paredes/portas caem em múltiplos de 16 (nada de blocos cortados). Gera assets/maps/portaria_interior.png (960x640),
data/portaria_paredes.json (colisões em coordenadas de mundo = imagem + (-31,-249)) e reposiciona as entidades
da cena registration_area.tscn / registration_room.tscn / campus_praca.tscn."""
import json, os, re
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
T = 16; TW, TH = 60, 40; W, H = TW * T, TH * T
OX, OY = -31, -249                       # imagem -> mundo
rng = np.random.default_rng(4)

# ------------------------------------------------------------------ layout (em tiles)
floor = np.zeros((TH, TW), bool)
def F(x0, y0, x1, y1): floor[y0:y1, x0:x1] = True          # [x0,x1) x [y0,y1)
F(2, 2, 24, 38)                 # salão (x 32..384, y 32..608)
F(24, 2, 44, 6)                 # corredor para o campus (x 384..704, y 32..96) — mais curto e estreito
F(26, 14, 38, 30)               # sala de cadastro MENOR (x 416..608, y 224..480)
F(24, 20, 26, 23)               # porta da sala (y 320..368)
solid_extra = np.zeros((TH, TW), bool)
def S(x0, y0, x1, y1): solid_extra[y0:y1, x0:x1] = True
S(2, 2, 11, 3)                  # face da parede norte (azulejo azul + CCTV)
S(6, 21, 8, 28); S(2, 28, 8, 30)  # balcão do porteiro em L (encostado na parede esquerda)
S(22, 24, 23, 28); S(22, 30, 23, 34)  # bancos de madeira (direita do salão)
S(2, 32, 3, 36)                 # banco (esquerda)
walk = floor & ~solid_extra
# ------------------------------------------------------------------ imagem
img = np.zeros((H, W, 3), float)
ty, tx = np.mgrid[0:H, 0:W]
tix, tiy = tx // T, ty // T
dist = ndi.distance_transform_cdt(~np.kron(floor, np.ones((T, T), bool)), metric="chessboard")   # px até o chão
# chão: cerâmica clara, junta de 1 px em x%16==15 / y%16==15 (mesma grade em todo o mapa)
var = ((tix * 7 + tiy * 13) % 5 - 2) * 2.0
base = np.array([199, 199, 205])[None, None, :] + var[..., None]
base = base + rng.normal(0, 1.2, (H, W, 1))
g = (tx % T == T - 1) | (ty % T == T - 1)
hl = (tx % T == 0) | (ty % T == 0)
fl = np.where(g[..., None], np.array([156, 156, 164]), np.where(hl[..., None], base + 10, base))
FL = np.kron(floor, np.ones((T, T), bool))
img[:] = np.array([12, 12, 10])
img[FL] = fl[FL]
# paredes no estilo da referência: contorno escuro, faixa cáqui com brilho, linha interna e massa oliva; faces azulejadas
wallpx = ~FL
img[wallpx] = (14, 14, 12)
img[wallpx & (dist <= 2 * T)] = (58, 60, 46)                     # massa
img[wallpx & (dist <= 11)] = (92, 90, 70)                        # linha interna escura
img[wallpx & (dist <= 8)] = (150, 148, 118)                      # faixa cáqui
img[wallpx & (dist <= 3)] = (176, 174, 142)                      # brilho da faixa
img[wallpx & (dist <= 1)] = (60, 58, 44)                         # contorno junto ao chão
# faces (parede voltada para o sul): azulejo claro, junta, rodapé; o resto vira faixa cáqui
tile_dist = ndi.distance_transform_cdt(~floor, metric="chessboard")
for tyy in range(TH - 1):
    for txx in range(TW):
        if (not floor[tyy, txx]) and floor[tyy + 1, txx] and tile_dist[tyy, txx] == 1 and not solid_extra[tyy, txx]:
            x0, y0 = txx * T, tyy * T
            blk = np.zeros((T, T, 3)) + np.array([214, 216, 222])
            blk[:, T - 1] = (160, 162, 172); blk[T // 2, :] = (176, 178, 188); blk[0:2, :] = (92, 90, 70)
            blk[T - 5:T, :] = (138, 134, 108); blk[T - 5, :] = (176, 172, 142)            # rodapé
            blk += ((txx * 5 + tyy) % 3 - 1) * 2
            img[y0:y0 + T, x0:x0 + T] = blk
# detalhes de parede (face norte do salão e do corredor)
def fdev(x, y, w, h, col, hi=None):
    img[y:y + h, x:x + w] = (40, 40, 44); img[y + 1:y + h - 1, x + 1:x + w - 1] = col
    if hi is not None: img[y + 1, x + 1:x + w - 1] = hi
fdev(200, 18, 40, 11, (236, 238, 242), (252, 252, 255))          # ar-condicionado
for gx in range(204, 236, 4): img[25:28, gx] = (150, 154, 162)
fdev(300, 18, 12, 12, (60, 62, 72)); img[20:23, 302:310] = (150, 200, 150)    # interfone
fdev(348, 17, 8, 13, (200, 40, 40), (240, 90, 80))               # extintor
fdev(256, 18, 30, 11, (226, 214, 170), (246, 238, 200))          # mural de avisos
for (px_, py_, c_) in ((260, 21, (250, 250, 250)), (268, 22, (236, 120, 100)), (276, 21, (250, 250, 250))): img[py_:py_ + 6, px_:px_ + 6] = c_
fdev(520, 18, 10, 10, (250, 250, 250)); img[22:24, 524:526] = (40, 40, 44)       # relógio do corredor
# sombra suave no chão ao pé das paredes
dd = ndi.distance_transform_edt(FL)
sh = 1 - 0.14 * np.clip(1 - dd / 8.0, 0, 1)
img[FL] *= sh[FL][:, None]
# luz de teto (poças suaves, só sobre o piso)
for lcx, lcy, lrx, lry, lk in ((208, 120, 150, 70, 0.05), (208, 420, 170, 190, 0.05), (512, 350, 100, 130, 0.05), (540, 64, 120, 30, 0.05)):
    gg = np.exp(-(((tx - lcx) / lrx) ** 2 + ((ty - lcy) / lry) ** 2) * 1.8)
    img[FL] += (gg[..., None] * lk * (255 - img))[FL]
# inlays de piso (mesmos 16 px)
def dark_tile(x, y):
    x0, y0 = x * T, y * T
    img[y0:y0 + T, x0:x0 + T] = np.array([150, 150, 157]); img[y0 + T - 1, x0:x0 + T] = (118, 118, 126); img[y0:y0 + T, x0 + T - 1] = (118, 118, 126)
for (a, b, w_, h_) in ((9, 22, 4, 4), (15, 22, 4, 4)):
    for i in range(w_):
        for j in range(h_):
            if i in (0, w_ - 1) or j in (0, h_ - 1): dark_tile(a + i, b + j)
for x in range(8, 20): dark_tile(x, 31)
# tapete da saída (parte inferior do salão, onde o jogador sai)
for x in range(20, 24):
    for y in (36, 37):
        x0, y0 = x * T, y * T
        img[y0:y0 + T, x0:x0 + T] = (124, 60, 60); img[y0:y0 + T, x0 + T - 1] = (84, 36, 38); img[y0 + T - 1, x0:x0 + T] = (84, 36, 38)
# corredor do campus: piso vermelho + soleira tátil + setas
for x in range(38, 44):
    for y in range(2, 6):
        x0, y0 = x * T, y * T
        img[y0:y0 + T, x0:x0 + T] = (148, 86, 88) + rng.integers(-2, 3); img[y0 + T - 1, x0:x0 + T] = (122, 66, 70); img[y0:y0 + T, x0 + T - 1] = (122, 66, 70)
for y in range(32, 96):
    for x in range(38 * T, 38 * T + 8):
        img[y, x] = (236, 196, 36) if (x + y) % 4 else (250, 224, 96)
def arrow(cx, cy):
    for i in range(7): img[cy - (6 - i):cy + (6 - i) + 1, cx + 2 + i] = (110, 190, 214)
    img[cy - 2:cy + 3, cx - 8:cx + 3] = (110, 190, 214)
arrow(650, 64); arrow(680, 64)
# soleira da porta da sala (faixa metálica)
for y in range(320, 368): img[y, 396:404] = (170, 176, 184); img[y, 396] = (212, 218, 226)
# parede norte (face): azulejo azul + CCTV + painéis
x0, x1, y0, y1 = 32, 176, 32, 48
for y in range(y0, y1):
    for x in range(x0, x1):
        img[y, x] = (28, 36, 104) if (x % 8 and y % 8) else (16, 20, 62)
img[34:44, 44:68] = (14, 14, 16); img[35:43, 46:66] = (28, 30, 36)
for px in (90, 112): img[34:44, px:px + 16] = (64, 66, 120); img[35:43, px + 1:px + 15] = (84, 92, 170)
# balcão em L
CB = np.array([156, 154, 124])
def block(xa, ya, xb, yb, col, outline=(40, 40, 32)):
    img[ya:yb, xa:xb] = outline; img[ya + 1:yb - 1, xa + 1:xb - 1] = col
    img[ya + 1, xa + 1:xb - 1] = np.array(col) + 18
block(96, 336, 128, 464, CB); block(32, 448, 128, 480, CB)
img[464:480, 33:127] = img[464:480, 33:127] * 0.9
block(104, 352, 120, 366, (28, 30, 36)); block(106, 354, 118, 364, (40, 44, 54))   # monitor
img[400:408, 100:116] = (232, 232, 236)                                            # papéis
# bancos de madeira
def bench(xa, ya, w_, h_):
    img[ya:ya + h_, xa:xa + w_] = (40, 30, 24)
    for j in range(ya + 2, ya + h_ - 2, 5):
        img[j:j + 4, xa + 2:xa + w_ - 2] = (168, 104, 60); img[j, xa + 2:xa + w_ - 2] = (204, 140, 88)
bench(354, 384, 14, 64); bench(354, 480, 14, 64); bench(34, 512, 14, 64)
Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).save(os.path.join(ROOT, "assets/maps/portaria_interior.png"))

# ------------------------------------------------------------------ colisões (tiles sólidos próximos do chão)
solid = ((~floor) & (ndi.distance_transform_cdt(~floor, metric="chessboard") <= 2)) | solid_extra
rects = []; open_ = {}
for y in range(TH + 1):
    runs = []
    if y < TH:
        x = 0
        while x < TW:
            if solid[y, x]:
                s0 = x
                while x < TW and solid[y, x]: x += 1
                runs.append((s0, x))
            else: x += 1
    new = {}
    for r in runs: new[r] = open_.pop(r) if r in open_ else y
    for r, ys in open_.items(): rects.append((r[0] * T, ys * T, r[1] * T, y * T))
    open_ = new
data = [dict(x=a + OX, y=b + OY, w=c - a, h=d - b) for a, b, c, d in rects]
json.dump(dict(note="Colisões (mundo). Gerado por tools/build_interior_v2.py", rects=data), open(os.path.join(ROOT, "data/portaria_paredes.json"), "w"))
print(len(data), "retângulos")

# ------------------------------------------------------------------ cenas
def L(ix, iy): return (ix - OX - 561 + 561 + 0, iy)   # (não usado)
def ent(ix, iy): return (ix + 530, iy - 176)          # imagem -> local em Entities
def world(ix, iy): return (ix + OX, iy + OY)
p = os.path.join(ROOT, "scenes/onboarding/registration_area.tscn"); s = open(p).read()
def drop(name, parent="Entities"):
    global s
    blocks = re.split(r'(?=\n\[node )', s); out = []
    for b in blocks:
        m = re.match(r'\n\[node name="([^"]+)"[^\]]*? parent="([^"]*)"', b)
        if m and ((m.group(1) == name and m.group(2) == parent) or m.group(2).startswith(parent + "/" + name)): continue
        out.append(b)
    s = ''.join(out)
def setpos(name, parent, pos):
    global s
    pat = r'(\[node name="%s"[^\n]*? parent="%s"[^\n]*\]\nposition = Vector2\()[^)]*(\))' % (re.escape(name), re.escape(parent))
    s, n = re.subn(pat, lambda m: m.group(1) + "%g, %g" % pos + m.group(2), s, count=1)
    assert n == 1, name
# remover grades/alunos/mesas antigos e recriar
for n in ("GradePorteiro", "GradeEsq1", "GradeEsq2", "GradeDir", "GradeEntre1", "GradeEntre2", "GradeEntre3", "MesaSala3", "Cadeira3", "AlunoSala3", "GradeCabine1", "GradeCabine2", "AlunoHall3", "AlunoHall4", "AlunoHall5", *["GradeLinha%d" % i for i in range(1, 8)]):
    drop(n)
# Paredes
blocks = re.split(r'(?=\n\[node )', s)
s = ''.join(b for b in blocks if not re.match(r'\n\[node name="P\d+" type="CollisionShape2D" parent="Paredes"', b))
new = []; subs = {}
for i, r in enumerate(data):
    k = "pw%dx%d" % (r["w"], r["h"]); subs[k] = (r["w"], r["h"])
    new.append('[node name="P%d" type="CollisionShape2D" parent="Paredes"]\nposition = Vector2(%g, %g)\nshape = SubResource("%s")\n' % (i + 1, r["x"] + r["w"] / 2, r["y"] + r["h"] / 2, k))
# grades (portão da cabine + linha das catracas)
def grade(name, ix, iy):
    x, y = ent(ix, iy)
    return ('[node name="%s" type="StaticBody2D" parent="Entities"]\nposition = Vector2(%g, %g)\n\n[node name="Shape" type="CollisionShape2D" parent="Entities/%s"]\nposition = Vector2(0, -3.0)\nshape = SubResource("n32x6")\n\n'
            '[node name="Sprite" type="Sprite2D" parent="Entities/%s"]\ntexture = ExtResource("grade")\ncentered = false\noffset = Vector2(-16, -24)\n') % (name, x, y, name, name)
G = []
for i, cx in enumerate((48, 80)): G.append(grade("GradeCabine%d" % (i + 1), cx, 336))                      # portão da cabine (fecha a abertura norte)
for i, cx in enumerate((48, 80, 144, 208, 272, 336, 368)): G.append(grade("GradeLinha%d" % (i + 1), cx, 200))   # fecha a linha das catracas

def aluno(name, ix, iy, gender, skin, hair, hcol, outfit, facing):
    x, y = ent(ix, iy)
    return ('[node name="%s" type="StaticBody2D" parent="Entities"]\nposition = Vector2(%g, %g)\nscript = ExtResource("sc_stud")\ngender = "%s"\nskin = "%s"\nhair = "%s"\nhair_color = "%s"\noutfit = "%s"\nfacing = %d\n'
            % (name, x, y, gender, skin, hair, hcol, outfit, facing))
NPCS = '\n'.join((aluno("AlunoHall3", 150, 452, "feminino", "morena", "longo", "preto", "farda", 2),
                  aluno("AlunoHall4", 172, 452, "masculino", "clara", "curto", "castanho", "jaqueta_azul", 1),
                  aluno("AlunoHall5", 334, 300, "neutro", "parda", "cacheado", "castanho", "camiseta", 3)))
# mesa 1/2, alunos, cadeiras
def setname_pos(name, ix, iy): setpos(name, "Entities", ent(ix, iy))
for i, cx in enumerate((112, 176, 240, 304)): setname_pos("Catraca%d" % (i + 1), cx, 192)
setname_pos("Porteiro", 64, 404)
setname_pos("Balcao", -3000, -3000)
setname_pos("MesaCadastro", 512, 400); setname_pos("CadeiraAtendente", 512, 378); setname_pos("Atendente", 512, 380)
setname_pos("MesaSala1", 548, 300); setname_pos("Cadeira1", 548, 269); setname_pos("AlunoSala1", 548, 282)
setname_pos("MesaSala2", 452, 290); setname_pos("Cadeira2", 452, 259); setname_pos("AlunoSala2", 452, 272)
setname_pos("AlunoFila", 462, 438); setname_pos("AlunoHall1", 68, 540); setname_pos("AlunoHall2", 336, 512)
setname_pos("Room", 65, 192) if False else None
# EntradaCampus, AccessGoal
wx, wy = world(690, 64)
s = re.sub(r'(\[node name="EntradaCampus"[^\]]*\]\nposition = Vector2\()[^)]*(\))', lambda m: m.group(1) + "%g, %g" % (wx, wy) + m.group(2), s, count=1)
gx, gy = world(208, 112)
s = re.sub(r'(parent="AccessGoal"[^\]]*\]\nposition = Vector2\()[^)]*(\)\nshape = SubResource\(")rs11', lambda m: m.group(1) + "%g, %g" % (gx - 240, gy - 112) + m.group(2) + "goalv2", s, count=1)
subs["goalv2"] = (330, 120)
s = s.replace('\n[node name="RegistrationArea"', '\n' + ''.join('[sub_resource type="RectangleShape2D" id="%s"]\nsize = Vector2(%g, %g)\n\n' % (k, w, h) for k, (w, h) in subs.items() if ('id="%s"' % k) not in s) + '[node name="RegistrationArea"', 1)
# Bounds.Right (livre no corredor: y world -217..-153 => manter corpo, abrir o vão)
s = re.sub(r'(name="Right" type="CollisionShape2D" parent="Bounds"[^\]]*\]\nposition = Vector2\()[^)]*(\)\nshape = SubResource\(")\w+', lambda m: m.group(1) + "900, -216.5" + m.group(2) + "bndTop", s, count=1)
s = re.sub(r'(name="RightBaixo" type="CollisionShape2D" parent="Bounds"\]\nposition = Vector2\()[^)]*(\))', lambda m: m.group(1) + "900, 128.5" + m.group(2), s, count=1)
s = s.rstrip('\n') + '\n\n' + '\n'.join(new) + '\n' + '\n'.join(G) + '\n' + NPCS + '\n'
# Porteiro: zona de interação para a frente do balcão (leste)
s = re.sub(r'(parent="Entities/Porteiro"[^\]]*\]\nposition = Vector2\()[^)]*(\)\nshape = SubResource\("rs6"\))', lambda m: m.group(1) + "45, -8" + m.group(2), s, count=1)
open(p, "w").write(s)

# sala: props relativos ao nó Room (global = img (65,192))
pr = os.path.join(ROOT, "scenes/onboarding/registration_room.tscn"); t = open(pr).read()
def rpos(name, ix, iy):
    global t
    x, y = ix - 65, iy - 192
    blocks = re.split(r'(?=\n\[node )', t); done = False
    for i, b in enumerate(blocks):
        if re.match(r'\n?\[node name="%s"' % name, b.lstrip('\n') and b) or b.lstrip('\n').startswith('[node name="%s"' % name):
            blocks[i], n = re.subn(r'position = Vector2\([^)]*\)', 'position = Vector2(%g, %g)' % (x, y), b, count=1); done = n == 1; break
    t = ''.join(blocks)
    assert done, name
rpos("RelogioSala", 512, 234); rpos("QuadroSala", 470, 240); rpos("ArmarioSala", 594, 262)
rpos("VasoSala1", 600, 472); rpos("VasoSala2", 432, 466); rpos("BebedouroSala", 600, 330); rpos("BancoSala", 572, 460)
open(pr, "w").write(t)
# campus: ao voltar, aparece dentro do corredor
pc = os.path.join(ROOT, "scenes/levels/campus_praca.tscn"); c = open(pc).read()
wx2, wy2 = world(600, 64)
c = re.sub(r'target_position = Vector2\([^)]*\)', 'target_position = Vector2(%g, %g)' % (wx2, wy2), c, count=1)
open(pc, "w").write(c)
print("cenas atualizadas")
