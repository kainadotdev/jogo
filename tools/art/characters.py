"""Etapa 1 — Personagens: sprite sheets 64x96 (4 colunas: parado, andar A, andar B, respiração;
4 linhas: baixo, esquerda, direita, cima), frame 16x24, origem nos pés. Facesets 48x48 com 4 emoções.
Os personagens nomeados usam o MESMO desenho (corpo, roupa, cabelo) das peças do jogador (parts.py),
com cores reais e acessórios próprios (óculos, gravata, avental, boné, bigode, pulseira...)."""
from PIL import Image
from common import hx, shade, mix, save, P, INK, Cv
import parts as PT

SPECS = {
    # KN — ficha DIACIN: loiro curto, olhos verdes, pele branca, casaco/camisa aberta sobre a farda, bottons
    "kn": dict(skin="#f6d9bd", hair="#e8c75a", hair_style="short", eyes="#3fae4f",
               outer="#4f9e5a", inner="#9aa3ad", pants="#4a5568", shoes="#e0c040",
               acc=["jacket_open", "buttons"]),
    # Maria — ficha DIACON: castanho crespo chanel, pele negra, olhos violeta, óculos, farda arrumada
    "maria": dict(skin="#7b4b34", hair="#4a2f22", hair_style="chanel", eyes="#8a5cd0",
                  outer="#f2f2f5", inner="#f2f2f5", pants="#5b5f73", shoes="#2d2d3a",
                  acc=["glasses", "tie"], tie="#7c4dc4"),
    # Sofia — ficha DIAREN: cabelo preto ondulado curto, pele parda, olhos laranja, estilo grunge
    "sofia": dict(skin="#b97b53", hair="#1e1a22", hair_style="wavy", eyes="#f08a24",
                  outer="#2a2630", inner="#d9442e", pants="#33303a", shoes="#c8402a",
                  acc=["stripe", "bracelet"], bracelet="#f08a24"),
    # provisórios
    "porteiro": dict(skin="#c58f66", hair="#3b3b46", hair_style="cap", eyes="#2d2d3a",
                     outer="#7d8794", inner="#7d8794", pants="#3d4658", shoes="#22222c",
                     acc=["mustache"], cap="#2e4a7d"),
    "cantina": dict(skin="#d9a27a", hair="#6b3f2a", hair_style="bun", eyes="#3a2a20",
                    outer="#f3f0e6", inner="#f3f0e6", pants="#6a5a8a", shoes="#2d2d3a",
                    acc=["apron"], apron="#e8b83a"),
    "player": dict(skin="#e3b48b", hair="#5a3a28", hair_style="short", eyes="#2f3f5a",
                   outer="#3b82d6", inner="#e8edf5", pants="#3a4256", shoes="#f2f2f5",
                   acc=["jacket_open"]),
    "atendente": dict(skin="#a86a45", hair="#2a1d1a", hair_style="bun", eyes="#3a2a20",
                      outer="#e9efe9", inner="#e9efe9", pants="#3a4256", shoes="#2d2d3a",
                      acc=["glasses", "lanyard"], gender="feminino"),
}

FEM = {"maria", "sofia", "cantina", "atendente"}


GLASSES = {"maria": "#4a3d66", "atendente": "#c9c2dc"}
CID = ["player"]


def _hex(c):
    return "#%02x%02x%02x" % tuple(c[:3])


def _setup(cid, s):
    CID[0] = cid
    st = s["hair_style"]
    PT._PAL.update(skin=hx(s["skin"]), hair=hx(s["hair"]), eye=hx(s["eyes"]))
    acc = s["acc"]
    outer = hx(s["outer"])
    details = []
    if "apron" in acc: details.append("apron")
    if "stripe" in acc: details.append("stripe")
    if cid in ("maria", "atendente", "porteiro"): details.append("collar")
    o = dict(torso=s["outer"], trim=_hex(shade(outer, 0.72)) if "tie" not in acc else _hex(shade(outer, 0.78)),
             sleeves="long", pants_len="long", pants=s["pants"], shoes=s["shoes"],
             inner=s["inner"] if ("jacket_open" in acc or "stripe" in acc) else None, details=details)
    style = {"short": "short", "chanel": "chanel", "wavy": "wavy", "cap": "short", "bun": "bun"}[st]
    return o, style, (cid in FEM), ("feminino" if cid in FEM else "masculino")


def _extras_front(c, s, sw):
    acc = s["acc"]
    if "tie" in acc:
        t = hx(s["tie"]); c.rect(7, 10, 8, 10, shade(t, 1.3)); c.rect(7, 11, 8, 14, t); c.pt(8, 14, shade(t, 0.8))
    if "lanyard" in acc:
        g = hx("#3fae4f"); c.rect(6, 10, 6, 14, g); c.rect(9, 10, 9, 14, g); c.rect(7, 14, 8, 15, hx("#f2f2f5")); c.pt(7, 15, hx("#9aa3ad"))
    if "apron" in acc:
        a = hx(s["apron"]); c.rect(5, 12, 10, 17, a); c.rect(5, 12, 10, 12, shade(a, 0.8)); c.rect(10, 13, 10, 17, shade(a, 0.86))
        c.pt(4, 13, shade(a, 0.8)); c.pt(11, 13, shade(a, 0.8)); c.rect(6, 15, 9, 15, shade(a, 0.9)); c.pt(7, 14, shade(a, 1.15))
    if "buttons" in acc:
        c.pt(5, 12, hx("#f2c94c")); c.pt(10, 14, hx("#4d8fe0")); c.pt(5, 15, hx("#e8e8f0"))
    if "bracelet" in acc:
        c.pt(3, 16 + sw[0], hx(s["bracelet"]))
    if "glasses" in acc:
        g = hx(GLASSES.get(CID[0], "#5a4c78"))
        for p in ((5, 6), (5, 7), (7, 6), (7, 7), (5, 8), (6, 8), (7, 8), (8, 6), (8, 7), (10, 6), (10, 7), (8, 8), (9, 8), (10, 8)):
            c.pt(*p, g)
        c.pt(7, 5, g) if False else None
    if "mustache" in acc:
        c.rect(6, 8, 9, 8, shade(hx(s["hair"]), 0.9)); c.pt(5, 9, shade(hx(s["hair"]), 0.8)) if False else None


def _cap_front(c, s):
    cap = hx(s["cap"])
    c.rect(4, 2, 11, 4, cap); c.rect(5, 2, 8, 2, shade(cap, 1.3)); c.rect(3, 5, 12, 5, shade(cap, 0.7)); c.rect(4, 5, 11, 5, shade(cap, 0.78))
    c.pt(7, 3, hx("#e6c84a")); c.pt(8, 3, hx("#e6c84a")); c.pt(11, 4, shade(cap, 0.8))
    c.pt(3, 6, shade(hx(s["hair"]), 1.0)); c.pt(12, 6, shade(hx(s["hair"]), 0.8))


def frame_front(cid, s, step):
    o, style, fem, gender = _setup(cid, s)
    c = Cv(16, 24); sw = PT.swing(step)
    PT.body_front(c, step, gender); PT.outfit_front(c, step, o, fem)
    _extras_front(c, s, sw)
    PT.hair_front(c, style)
    if s["hair_style"] == "cap": _cap_front(c, s)
    return c.outline().img


def frame_back(cid, s, step):
    o, style, fem, gender = _setup(cid, s)
    c = Cv(16, 24)
    PT.body_back(c, step, gender); PT.outfit_back(c, step, o, fem)
    acc = s["acc"]
    if "apron" in acc:
        a = hx(s["apron"]); c.rect(5, 14, 10, 14, a); c.pt(7, 15, a); c.pt(8, 15, a); c.pt(4, 13, shade(a, 0.8)); c.pt(11, 13, shade(a, 0.8))
    if "lanyard" in acc:
        c.rect(6, 10, 9, 10, hx("#3fae4f"))
    PT.hair_back(c, style)
    if s["hair_style"] == "cap":
        cap = hx(s["cap"]); c.rect(4, 2, 11, 4, cap); c.rect(5, 2, 8, 2, shade(cap, 1.3)); c.rect(4, 5, 11, 5, shade(cap, 0.75))
        c.rect(4, 6, 11, 7, shade(hx(s["hair"]), 1.0)); c.rect(4, 7, 11, 7, shade(hx(s["hair"]), 0.7))
    return c.outline().img


def frame_side(cid, s, step):
    o, style, fem, gender = _setup(cid, s)
    c = Cv(16, 24); acc = s["acc"]
    PT.body_side(c, step, gender); PT.outfit_side(c, step, o, fem)
    if "apron" in acc:
        a = hx(s["apron"]); c.rect(5, 12, 8, 17, a); c.rect(5, 12, 8, 12, shade(a, 0.8))
    if "tie" in acc:
        c.rect(5, 10, 5, 13, hx(s["tie"]))
    if "lanyard" in acc:
        c.rect(5, 10, 5, 14, hx("#3fae4f")); c.pt(5, 15, hx("#f2f2f5"))
    if "bracelet" in acc:
        arm = {1: 1, 2: -1}.get(step, 0); c.pt(7 + arm, 15, hx(s["bracelet"]))
    if "glasses" in acc:
        g = hx(GLASSES.get(CID[0], "#5a4c78"))
        for p in ((4, 7), (5, 6), (5, 8), (6, 7), (7, 7), (8, 7), (4, 6)):
            c.pt(*p, g)
    if "mustache" in acc:
        c.rect(4, 8, 5, 8, shade(hx(s["hair"]), 0.9))
    PT.hair_side(c, style)
    if s["hair_style"] == "cap":
        cap = hx(s["cap"]); c.rect(4, 2, 10, 4, cap); c.rect(5, 2, 8, 2, shade(cap, 1.3)); c.rect(2, 5, 5, 5, shade(cap, 0.72)); c.rect(4, 5, 5, 5, shade(cap, 0.8))
        c.rect(8, 5, 10, 7, hx(s["hair"])); c.pt(7, 3, hx("#e6c84a"))
    return c.outline().img


def breath_frame(idle):
    """Frame de 'respiração': tronco e cabeça 1px mais baixos (pernas fixas)."""
    out = Image.new("RGBA", idle.size, (0, 0, 0, 0))
    upper = idle.crop((0, 0, idle.width, 18))
    lower = idle.crop((0, 18, idle.width, idle.height))
    out.paste(lower, (0, 18))
    out.alpha_composite(upper, (0, 1))
    return out


def build_sheet(s, cid="player"):
    sheet = Image.new("RGBA", (64, 96), (0, 0, 0, 0))
    for col in range(3):
        down = frame_front(cid, s, col); back = frame_back(cid, s, col)
        left = frame_side(cid, s, col); right = left.transpose(Image.FLIP_LEFT_RIGHT)
        for row, fr in enumerate((down, left, right, back)):
            sheet.paste(fr, (col * 16, row * 24))
    for row in range(4):  # coluna 3 = respiração (a partir do parado)
        idle = sheet.crop((0, row * 24, 16, row * 24 + 24))
        sheet.paste(breath_frame(idle), (48, row * 24))
    return sheet


EMOTIONS = ["neutro", "feliz", "bravo", "surpreso"]


def faceset(s, emo="neutro", cid="player"):
    o, style, fem, gender = _setup(cid, s)
    c = Cv(24, 24); acc = s["acc"]
    PT.face_outfit(c, o)
    if "tie" in acc:
        c.rect(11, 19, 12, 23, hx(s["tie"]))
    if "apron" in acc:
        c.rect(7, 21, 16, 23, hx(s["apron"]))
    if "lanyard" in acc:
        g = hx("#3fae4f"); c.rect(9, 19, 9, 23, g); c.rect(14, 19, 14, 23, g)
    PT.face_body(c, emo, gender)
    if "glasses" in acc:
        g = hx(GLASSES.get(CID[0], "#5a4c78"))
        for x0 in (7, 13):
            c.rect(x0, 10, x0 + 3, 10, g); c.rect(x0, 13, x0 + 3, 13, g); c.rect(x0, 10, x0, 13, g); c.rect(x0 + 3, 10, x0 + 3, 13, g)
        c.rect(11, 11, 12, 11, g)
    if "mustache" in acc:
        c.rect(9, 14, 14, 14, shade(hx(s["hair"]), 0.9))
    PT.face_hair(c, {"short": "short", "chanel": "chanel", "wavy": "wavy", "cap": "short", "bun": "bun"}[s["hair_style"]])
    if s["hair_style"] == "cap":
        cap = hx(s["cap"]); c.rect(5, 3, 18, 6, cap); c.rect(5, 3, 9, 3, shade(cap, 1.3)); c.rect(4, 7, 19, 7, shade(cap, 0.72))
        c.rect(5, 8, 6, 10, hx(s["hair"])); c.rect(17, 8, 18, 10, hx(s["hair"])); c.rect(10, 4, 13, 5, hx("#e6c84a"))
    return c.outline().img.resize((48, 48), Image.NEAREST)


def build_all():
    sheets, faces = {}, {}
    for cid, spec in SPECS.items():
        sheets[cid] = build_sheet(spec, cid)
        save(sheets[cid], f"assets/characters/{cid}.png")
        for emo in EMOTIONS:
            f = faceset(spec, emo, cid)
            name = cid if emo == "neutro" else f"{cid}_{emo}"
            save(f, f"assets/ui/faces/{name}.png")
            faces[name] = f
    # sombra projetada (elipse suave) — usada sob jogador e NPCs
    sh = Cv(16, 6)
    sh.ell(1, 1, 14, 4, (0, 0, 0, 70)); sh.ell(3, 2, 12, 3, (0, 0, 0, 40))
    save(sh.img, "assets/characters/shadow.png")
    PT._PAL.update(skin=None, hair=None, eye=None)
    return sheets, faces
