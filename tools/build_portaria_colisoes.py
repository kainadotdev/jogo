#!/usr/bin/env python3
"""Colisões das paredes da portaria interna (assets/maps/portaria_interior.png, 576x712).

Lê o mapa, detecta as paredes por cor (topo oliva + contorno escuro e as faces azulejadas com faixa azul), agrupa em
retângulos de 4 px e REESCREVE o nó `Paredes` de scenes/onboarding/registration_area.tscn (e data/portaria_paredes.json).
Ajustes manuais ficam em EXTRAS (acrescenta parede) e PORTAS (vãos que ficam livres). Coordenadas = nível
(pixel do mapa - (17, 3), pois o Sprite2D "Mapa" fica em (-17, -3)).

Uso:  python3 tools/build_portaria_colisoes.py          (reescreve a cena e o JSON)
      python3 tools/build_portaria_colisoes.py --preview /tmp/colisoes.png   (só gera uma imagem de conferência)
"""
import json, os, re, sys
import numpy as np
from PIL import Image
from scipy import ndimage as ndi

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
MAP = os.path.join(ROOT, "assets/maps/portaria_interior.png")
SCENE = os.path.join(ROOT, "scenes/onboarding/registration_area.tscn")
MAP_OFFSET = (-17, -3)           # posição do Sprite2D "Mapa" no nível
B = 4                            # bloco de agrupamento (px)

# retângulos EXTRAS de parede (nível): (x0, y0, x1, y1)
EXTRAS = [
    (200, 69, 392, 95),          # parede norte, trecho direito: face azulejada branca sem faixa azul (não detectada por cor)
    (22, 294, 70, 304),          # grade/ventilação ao lado do porteiro (fecha o vão à esquerda da catraca 1)
]
# vãos LIVRES (portas): (x0, y0, x1, y1) – nunca viram parede
PORTAS = [
    (229, 303, 258, 350),        # porta da sala de cadastro (soleira metálica na parede oeste da sala)
]


def wall_mask():
    a = np.array(Image.open(MAP).convert("RGBA")).astype(int)
    R, G, Bc, A = a[..., 0], a[..., 1], a[..., 2], a[..., 3]
    opaque = A > 200
    olive = opaque & (R >= 125) & (R <= 180) & (G >= 125) & (G <= 172) & (Bc >= 95) & (Bc <= 150) & (R - Bc >= 8) & (R - Bc <= 45) & (abs(R - G) <= 14)
    dark = opaque & (R + G + Bc < 150)
    navy = opaque & (Bc > R + 18) & (Bc < 130) & (R < 70)
    facew = opaque & (R >= 240) & (G >= 240) & (Bc >= 235)
    grout = opaque & (abs(R - 0x8d) <= 6) & (abs(G - 0x94) <= 6) & (abs(Bc - 0xa6) <= 6)
    brown = opaque & (abs(R - 0xa0) <= 8) & (abs(G - 0x75) <= 8) & (abs(Bc - 0x48) <= 8)
    lab, n = ndi.label(ndi.binary_closing(navy, iterations=1))
    sizes = ndi.sum(navy, lab, range(1, n + 1))
    band = np.isin(lab, [i + 1 for i, s in enumerate(sizes) if s >= 60])
    up = np.zeros_like(band)
    for d in range(1, 24):                       # a face azulejada fica até 23 px acima da faixa azul
        up[:-d] |= band[d:]
    face = (facew | grout | brown | navy) & (up | band)
    return olive | face | (dark & ndi.binary_dilation(olive | band, iterations=3))


def to_rects():
    wall = wall_mask()
    h, w = wall.shape
    ox, oy = MAP_OFFSET
    # extras e portas em pixels do mapa
    for (x0, y0, x1, y1) in EXTRAS:
        wall[y0 - oy:y1 - oy, x0 - ox:x1 - ox] = True
    for (x0, y0, x1, y1) in PORTAS:
        wall[y0 - oy:y1 - oy, x0 - ox:x1 - ox] = False
    wall = ndi.binary_opening(wall, structure=np.ones((3, 3)), iterations=1) | wall & ndi.binary_dilation(ndi.binary_opening(wall, structure=np.ones((3, 3))), iterations=2)
    for (x0, y0, x1, y1) in PORTAS:               # abre de novo (a dilatação pode ter fechado a borda)
        wall[y0 - oy:y1 - oy, x0 - ox:x1 - ox] = False
    gh, gw = h // B, w // B
    blk = wall[:gh * B, :gw * B].reshape(gh, B, gw, B).mean(axis=(1, 3)) >= 0.5
    rects, open_ = [], {}
    for y in range(gh + 1):
        runs = []
        if y < gh:
            x = 0
            while x < gw:
                if blk[y, x]:
                    s0 = x
                    while x < gw and blk[y, x]:
                        x += 1
                    runs.append((s0, x))
                else:
                    x += 1
        new = {}
        for r in runs:
            new[r] = open_.pop(r) if r in open_ else y
        for r, ys in open_.items():
            rects.append((r[0] * B + ox, ys * B + oy, r[1] * B + ox, y * B + oy))
        open_ = new
    return rects


def write_scene(rects):
    s = open(SCENE).read()
    # 1) sub_resources antigos de parede (ids pw_*) saem; novos entram depois do último sub_resource existente
    s = re.sub(r'\[sub_resource type="RectangleShape2D" id="pw_[^"]*"\]\nsize = Vector2\([^)]*\)\n\n', "", s)
    sizes = sorted({(r[2] - r[0], r[3] - r[1]) for r in rects})
    subs = "".join('[sub_resource type="RectangleShape2D" id="pw_%dx%d"]\nsize = Vector2(%d, %d)\n\n' % (w, h, w, h) for w, h in sizes)
    first_node = s.index("[node name=")
    s = s[:first_node] + subs + s[first_node:]
    # 2) bloco do nó Paredes (e filhos) é refeito
    pat = re.compile(r'\[node name="Paredes" type="StaticBody2D" parent="\."[^\n]*\n(?:(?!\[node name="Entities")(?:.|\n))*?(?=\[node name="Entities")')
    nodes = '[node name="Paredes" type="StaticBody2D" parent="."]\n\n'
    for i, (x0, y0, x1, y1) in enumerate(rects):
        w, h = x1 - x0, y1 - y0
        nodes += '[node name="P%d" type="CollisionShape2D" parent="Paredes"]\nposition = Vector2(%g, %g)\nshape = SubResource("pw_%dx%d")\n\n' % (i + 1, x0 + w / 2, y0 + h / 2, w, h)
    s, n = pat.subn(nodes, s, count=1)
    assert n == 1, "nó Paredes não encontrado"
    open(SCENE, "w").write(s)
    json.dump(dict(note="Colisões das paredes (nível). Gerado por tools/build_portaria_colisoes.py",
                   rects=[dict(x=r[0], y=r[1], w=r[2] - r[0], h=r[3] - r[1]) for r in rects]),
              open(os.path.join(ROOT, "data/portaria_paredes.json"), "w"), indent=0)


def preview(rects, path):
    m = Image.open(MAP).convert("RGBA")
    bg = Image.new("RGBA", m.size, (40, 40, 40, 255)); bg.alpha_composite(m)
    ov = np.zeros((m.height, m.width, 4), np.uint8)
    ox, oy = MAP_OFFSET
    for (x0, y0, x1, y1) in rects:
        ov[y0 - oy:y1 - oy, x0 - ox:x1 - ox] = (255, 0, 0, 120)
    for (x0, y0, x1, y1) in PORTAS:
        ov[y0 - oy:y1 - oy, x0 - ox:x1 - ox] = (0, 255, 0, 90)
    bg.alpha_composite(Image.fromarray(ov))
    bg.crop((0, 0, 420, 712)).resize((840, 1424), Image.NEAREST).save(path)


if __name__ == "__main__":
    r = to_rects()
    print(len(r), "retângulos de parede")
    if "--preview" in sys.argv:
        preview(r, sys.argv[sys.argv.index("--preview") + 1])
    else:
        write_scene(r)
        print("cena e data/portaria_paredes.json atualizados")
