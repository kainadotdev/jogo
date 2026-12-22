"""Etapa 4 — Itens e elementos de investigação (ícones 16x16)."""
from common import Cv, P, hx, shade, outline, save, INK

PAL = {"k": "#3a2a26", "b": "#d9a15b", "p": "#ee7fb0", "y": "#f4e04d", "w": "#fbfbf5", "l": "#9aa3b5",
       "n": "#2f5fb0", "m": "#6f93d8", "s": "#a9acb8", "g": "#8b8e99", "d": "#5c5f6b", "q": "#5ef08a",
       "e": "#2f9b5a", "r": "#d9453b", "c": "#f2d9b8", "o": "#7d5a3a", "t": "#555a6a", "h": "#b4f5c8",
       "a": "#f08a24", "i": "#1b1b26", "z": "#8ad0ff"}

MAPS = {
    "rosquinha": ["................", "................", ".....kkkkkk.....", "...kkbbbbbbkk...", "..kbbppppppbbk..", ".kbppyppwpppbbk.",
                  ".kbppppppppppbk.", ".kbpppkkkkpppbk.", ".kbppkk..kkppbk.", ".kbpwpkkkkpppbk.", ".kbppppppyppbk..",
                  "..kbbppwppbbk...", "...kkbbbbbbkk...", ".....kkkkkk.....", "................", "................"],
    "caderno_de_anotacoes": ["................", "..kkkkkkkkkkk...", "..knnnnnnnnnk...", ".skmmmmmmmmnk...", "..kmwwwwwwwnk...",
                             ".skmwlllllwnk...", "..kmwwwwwwwnk...", ".skmwllllwwnk...", "..kmwwwwwwwnk...", ".skmwlllwwwnk...",
                             "..kmwwwwwwwnk...", ".sknnnnnnnnnk...", "..kkkkkkkkkkk...", "................", "................", "................"],
    "cracha_temporario": [".......kk.......", ".......kk.......", "......kmmk......", "......kmmk......", "..kkkkkkkkkkkk..",
                          "..kwwwwwwwwwwk..", "..knnnnnnnnnnk..", "..kwwwwwwwwwwk..", "..kwcccwllllwk..", "..kwcccwwwwwwk..",
                          "..kwcccwllllwk..", "..kwwwwwwwwwwk..", "..kwwwwwwyyywk..", "..kkkkkkkkkkkk..", "................", "................"],
    "papel_rasgado": ["................", ".kkkkkkkkkkk....", ".kwwwwwwwwwwk...", ".kwllllllwwwwk..", ".kwwwwwwwwwk.k..",
                      ".kwllllwwwwwkk..", ".kwwwwwwwwwk....", ".kwlllllwwwwk...", ".kwwwwwwwwwwk...", ".kwllwwwwkkkk...",
                      ".kwwwwwkk.......", ".kwwwkk.........", ".kkkkk..........", "................", "................", "................"],
    "amostra_pedra": ["................", "...q........q...", ".....kkkkk......", "...kkgggggkk....", "..kgggddgggkk...", ".kgggdddggggk...",
                      ".kggggggggdggk..", ".kgdgggggqgggk..", ".kgggqqggggddk..", ".kkgggqqggdggk..", "..kkddgggggkk...",
                      "....kkkkkkkk....", "..q.........q...", "................", "................", "................"],
    # itens previstos no GDD 9.2 (power-ups) — ícones prontos, ainda sem conteúdo no jogo
    "lanterna": ["................", "......kkkk......", ".....kyyyyk.....", "....kzyyyyzk....", "....kkddddkk....", ".....kddddk.....",
                 ".....kttttk.....", ".....kddddk.....", ".....kttttk.....", ".....kddddk.....", ".....kttttk.....", ".....kddddk.....",
                 ".....kkkkkk.....", "................", "................", "................"],
    "celular_camera": ["................", "....kkkkkkkk....", "....kttttttk....", "....kzzzzzzk....", "....kzhhzzzk....", "....kzzzzzzk....",
                       "....kzzzzzzk....", "....kzzzzzzk....", "....kzzzzzzk....", "....kttttttk....", "....kttwwttk....", "....kttttttk....",
                       "....kkkkkkkk....", "................", "................", "................"],
    "chave_de_sala": ["................", "................", "....kkkk........", "...kyyyyk.......", "..kyyaayyk......", "..kyaaaayk......",
                      "..kyyaayyk......", "...kyyyykk......", "....kkkkyk......", ".......kyk......", ".......kyykk....", ".......kyk.k....",
                      ".......kyykk....", ".......kkk......", "................", "................"],
    "ferramenta_manutencao": ["................", "..........kkk...", ".........kssssk.", "........ksskkssk", ".......ksskk.ksk", "......ksskk..kk.",
                              ".....ksskk......", "....ksskk.......", "...kssskk.......", "..kssskk........", ".kssskk.........", ".kskk...........",
                              ".kkk............", "................", "................", "................"],
}


def from_map(rows):
    c = Cv(16, 16)
    for y, row in enumerate(rows):
        for x, ch in enumerate(row[:16]):
            if ch != ".":
                c.pt(x, y, hx(PAL[ch]))
    return c.img


def botton():
    c = Cv(16, 16)
    c.ell(2, 2, 13, 13, hx("#2f9b5a"), hx("#1f6b3e")); c.ell(4, 4, 11, 11, hx("#4fc27a"))
    c.pt(5, 5, hx("#b4f5c8")); c.pt(6, 4, hx("#b4f5c8")); c.rect(7, 6, 8, 9, P["yellow"]); c.rect(6, 7, 9, 8, P["yellow"])
    return outline(c.img, hx("#1b3a2a"))


def tampinha():
    c = Cv(16, 16)
    c.ell(2, 2, 13, 13, P["red"])
    for (x, y) in ((2, 7), (7, 2), (13, 7), (7, 13), (3, 3), (12, 3), (3, 12), (12, 12)):
        c.pt(x, y, hx("#f0897f"))
    c.ell(4, 4, 11, 11, hx("#b3332b")); c.ell(5, 5, 10, 10, hx("#ee6a5f")); c.pt(6, 6, hx("#ffd0ca"))
    return outline(c.img, hx("#4a1512"))


# ---- ícones de tipo de pista (quadro de pistas) ----
def clue_icon(kind):
    c = Cv(16, 16)
    if kind == "objeto":      # lupa sobre caixa
        c.rect(2, 7, 10, 14, P["wood"]); c.frame(2, 7, 10, 14, P["wood2"]); c.hline(2, 10, 9, P["wood2"])
        c.ell(7, 1, 14, 8, P["z"] if False else hx("#8ad0ff"), P["slate"]); c.line(7, 8, 5, 10, P["slate"]); c.pt(9, 3, P["white"])
    elif kind == "pessoa":    # silhueta
        c.ell(5, 1, 10, 6, P["mist"]); c.rect(3, 8, 12, 14, P["blue"]); c.ell(3, 7, 12, 10, P["blue"]); c.hline(5, 10, 14, P["blue2"])
    elif kind == "local":     # pino de mapa
        c.ell(3, 1, 12, 9, P["red"]); c.poly([(4, 8), (11, 8), (7, 15)], P["red"]); c.ell(6, 3, 9, 6, P["white"])
    elif kind == "acontecimento":  # exclamação
        c.ell(2, 1, 13, 12, P["yellow"]); c.rect(7, 3, 8, 8, P["ink"]); c.rect(7, 10, 8, 11, P["ink"]); c.poly([(5, 11), (7, 15), (8, 11)], P["yellow"])
    elif kind == "anotacao":  # papel com lápis
        c.rect(2, 2, 11, 14, P["white"]); c.hline(4, 9, 5, P["silver"]); c.hline(4, 9, 8, P["silver"]); c.hline(4, 8, 11, P["silver"])
        c.line(14, 3, 8, 11, P["yellow"]); c.line(13, 3, 7, 11, P["orange"]); c.pt(7, 12, P["ink"])
    elif kind == "deducao":   # lâmpada
        c.ell(3, 1, 12, 10, P["yellow"]); c.rect(5, 10, 10, 12, P["silver"]); c.rect(6, 13, 9, 14, P["gray"]); c.pt(5, 4, P["white"]); c.pt(6, 3, P["white"])
    return outline(c.img)


def build_all():
    out = {}
    for n, rows in MAPS.items():
        out[n] = from_map(rows)
    out["botton_verde"] = botton()
    out["tampinha"] = tampinha()
    for n, im in out.items():
        save(im, f"assets/items/{n}.png")
    clue = {}
    for k in ("objeto", "pessoa", "local", "acontecimento", "anotacao", "deducao"):
        clue[k] = clue_icon(k)
        save(clue[k], f"assets/ui/icons/clue_{k}.png")
    return out, clue
