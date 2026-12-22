#!/usr/bin/env python3
"""Gera TODOS os assets pixel art do DVD (arte original desenhada por código, sem imagens de terceiros).
    python3 tools/generate_assets.py
Depois, no Godot:  godot --headless --path . --import
                   godot --headless --path . --script res://tools/build_tileset.gd
                   godot --headless --path . --script res://tools/build_theme.gd
Módulos em tools/art/: characters, tiles, props, items, ui, pixfont, effects. Paleta mestra em art/common.py."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "art"))
from PIL import Image  # noqa: E402
import common  # noqa: E402
import characters, tiles, props, items, ui, pixfont, effects, athletics, parts, onboarding  # noqa: E402
from common import ROOT  # noqa: E402


def label_sheet(sections, width=1600, bg=(34, 38, 54, 255)):
    """Monta uma prévia: sections = [(titulo, [(imagem, escala)...])]."""
    y = 6
    placed = []
    for title, imgs in sections:
        x, rowh = 8, 0
        y += 12
        placed.append(("T", title, 8, y - 12))
        for im, sc in imgs:
            im2 = im.resize((im.width * sc, im.height * sc), Image.NEAREST) if sc != 1 else im
            if x + im2.width + 8 > width:
                x, y = 8, y + rowh + 6
                rowh = 0
            placed.append(("I", im2, x, y))
            x += im2.width + 8
            rowh = max(rowh, im2.height)
        y += rowh + 8
    sheet = Image.new("RGBA", (width, y + 6), bg)
    cv = common.Cv(1, 1)
    from common import Cv
    tc = Cv(width, y + 6)
    for kind, obj, px, py in placed:
        if kind == "T":
            common.draw_text3x5(tc, px, py + 2, obj, (255, 226, 122, 255), 1)
    sheet.alpha_composite(tc.img)
    for kind, obj, px, py in placed:
        if kind == "I":
            sheet.alpha_composite(obj, (px, py))
    return sheet


def main():
    chars = pixfont.build_bmfont()
    sheets, faces = characters.build_all()
    tl = tiles.build_all()
    pr = props.build_all()
    it, clue = items.build_all()
    u = ui.build_all()
    fx = effects.build_all()
    ath_tiles, ath_props, ath_runner, ath_ui = athletics.build_all()
    catalog = parts.build_all()
    onb = onboarding.build_all()
    print(f"personagens={len(sheets)} facesets={len(faces)} tiles={len(tiles.NAMES)} props={len(pr)} itens={len(it)} "
          f"ui={len(u)} fx={len(fx)} glifos={len(chars)}")

    def row0(sh):  # frente: 4 colunas da linha 0
        return sh.crop((0, 0, 64, 24))
    font_demo = Image.new("RGBA", (1, 1))
    texts = ["Missão concluída: O mistério do auditório", "Afinidade · Reputação · Suspeita — Ação, coração, ÓTIMO!"]
    tdemo = [pixfont.render(t, (255, 255, 255, 255), (35, 39, 56, 255)) for t in texts]
    sections = [
        ("1 PERSONAGENS (sprite sheets: parado, andar A, andar B, respiracao x 4 direcoes)", [(sh, 3) for sh in sheets.values()]),
        ("1 FACESETS (neutro, feliz, bravo, surpreso)", [(f, 2) for n, f in faces.items()]),
        ("2 TILESET DO CAMPUS (16x16, 32 tiles)", [(tl, 5)]),
        ("3 OBJETOS DO AMBIENTE", [(im, 2) for n, im in pr.items() if n not in ("portao",)] + [(pr["portao"], 2)]),
        ("4 ITENS E ICONES DE PISTA", [(im, 4) for im in it.values()] + [(im, 4) for im in clue.values()]),
        ("5 INTERFACE (pecas 9-slice, coracoes, hud, teclas, avisos)", [(u[k], 3) for k in u if k.startswith(("panel", "button", "tab", "slot", "inset", "list", "scroll"))]
         + [(u[k], 3) for k in u if k.startswith(("heart", "icon_", "check", "arrow", "key_", "toast_"))]),
        ("5 LOGO / FONTE", [(u["logo"], 3)] + [(t, 3) for t in tdemo]),
        ("6 EFEITOS E ANIMACOES (balões de interacao, brilho, poeira, coleta)", [(im, 4) for im in fx.values()]),
        ("7 MINIGAME DE ATLETISMO (tiles, props, corredor, UI)", [(ath_tiles, 4)] + [(im, 2) for im in ath_props.values()] + [(ath_runner, 4)]
         + [(im, 2) for k, im in ath_ui.items() if k.startswith(("count", "banner", "medal", "marker", "stopwatch", "bar", "speed"))]),
        ("5 ILUSTRACAO DO MENU E ICONE DO APP", [(u["menu_bg"], 1), (u["app_icon"], 3), (u["cursor"], 4)]),
    ]
    sheet = label_sheet(sections)
    common.save(sheet, "docs/assets_preview.png")
    print("prévia:", sheet.size)


if __name__ == "__main__":
    main()
