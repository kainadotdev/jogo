"""Mesas e cadeira de LADO (viradas para a esquerda) da sala de cadastro.

"Virada para a esquerda" = o atendente fica no lado leste da mesa, olhando para o oeste (para quem entra pela
porta). O eixo comprido da mesa é vertical (y). Para virar para a direita, espelhe o Sprite2D (flip_h): o
retângulo do sprite não muda, então a colisão e o offset servem para os dois lados.

Gera:
  assets/onboarding/mesa_cadastro_esq.png    26 de largura útil x 56 de comprimento (câmera da foto, monitor, carimbo)
  assets/onboarding/mesa_trabalho_pc_esq.png / _papeis_esq.png / _notebook_esq.png   22 x 40
  assets/onboarding/cadeira_lateral_esq.png  cadeira vista de lado (encosto no leste)
Convenção de âncora (nó = base da mesa, ponto central do pé): ver ANCORAS no fim / scenes/onboarding/registration_area.tscn.
"""
from common import Cv, P, hx, shade, mix, save

H_FACE = 12        # altura da lateral (face sul) da mesa
MON = 10           # sobra de monitor acima do tampo


def _shadow_wrap(c, fx0, fy0, fx1, fy1):
    """Contorno + sombra retangular suave no chão, sob a pegada (fx0..fx1, fy0..fy1)."""
    c.outline()
    out = Cv(c.w, c.h)
    out.rect(fx0 + 1, fy0 + 2, min(fx1 + 2, c.w - 1), min(fy1 + 1, c.h - 1), (0, 0, 0, 44))
    out.paste(c, 0, 0)
    return out.img


def _desk_base(c, x0, y0, wd, ln, lip=0):
    """Tampo + face sul da mesa (madeira com gavetas). (x0,y0) = canto NO do tampo."""
    x1, y1 = x0 + wd - 1, y0 + ln - 1
    c.rect(x0, y0, x1, y1, P["beige"])
    c.rect(x0 + 1, y0 + 1, x1 - 1, y1 - 1, shade(P["beige"], 1.04))
    c.vline(x0, y0, y1, P["white"])                       # quina oeste iluminada
    c.vline(x1, y0, y1, P["beige2"])                      # quina leste em sombra
    c.hline(x0, x1, y0, P["white"])
    if lip:                                               # ressalto de atendimento (lado dos visitantes)
        c.rect(x0, y0, x0 + lip - 1, y1, mix(P["wood2"], P["wood"], 0.4))
        c.vline(x0, y0, y1, P["tan"]); c.vline(x0 + lip - 1, y0, y1, P["wood3"])
    # face sul (lateral da mesa): madeira, painel interno e puxador
    fy0, fy1 = y1 + 1, y1 + H_FACE
    c.rect(x0, fy0, x1, fy1, mix(P["wood2"], P["wood"], 0.4))
    c.rect(x0 + 2, fy0 + 2, x1 - 2, fy1 - 2, shade(P["wood2"], 1.1))
    c.hline(x0, x1, fy0, P["wood3"])
    mx = (x0 + x1) // 2
    c.rect(mx - 2, fy0 + 4, mx + 2, fy0 + 5, P["silver"]); c.hline(mx - 2, mx + 2, fy0 + 4, P["white"])
    return x1, y1


def _monitor(c, x, ytop, ybot):
    """Monitor visto de lado (tela virada para o leste, para quem trabalha): lâmina fina + pé."""
    c.rect(x - 2, ybot, x + 3, ybot + 1, P["gray"])                       # base
    c.rect(x, ytop, x + 2, ybot, P["slate"]); c.vline(x, ytop, ybot, P["gray"])
    c.vline(x + 2, ytop + 1, ybot - 1, P["navy"])
    c.vline(x + 3, ytop + 2, ybot - 2, hx("#2b6bd6"))                       # brilho da tela


def _keyboard(c, x, y, ln):
    c.rect(x, y, x + 4, y + ln - 1, P["mist"]); c.vline(x, y, y + ln - 1, P["white"]); c.vline(x + 4, y, y + ln - 1, P["silver"])
    for yy in range(y + 1, y + ln - 1, 2):
        c.pt(x + 2, yy, P["gray"])


def mesa_trabalho(variant):
    """Mesa de trabalho (22 x 40) vista de cima/3-4, virada para a esquerda. Canvas 24 x 66."""
    c = Cv(24, 66)
    y0 = MON + 2                                          # topo do tampo
    x1, y1 = _desk_base(c, 1, y0, 22, 40)
    if variant == "pc":
        _monitor(c, 9, y0 + 8, y0 + 18)
        _keyboard(c, 15, y0 + 14, 11)
        c.rect(3, y0 + 3, 6, y0 + 6, P["blue2"]); c.hline(3, 6, y0 + 3, P["blue"])   # caneca
        c.rect(3, y0 + 28, 9, y0 + 35, P["white"]); c.hline(4, 8, y0 + 30, P["silver"]); c.hline(4, 8, y0 + 32, P["silver"])
    elif variant == "papeis":
        c.rect(4, y0 + 4, 11, y0 + 14, P["white"]); c.hline(5, 10, y0 + 7, P["silver"]); c.hline(5, 10, y0 + 10, P["silver"])
        c.rect(6, y0 + 16, 12, y0 + 24, P["sand"]); c.hline(7, 11, y0 + 19, P["tan"])
        c.rect(14, y0 + 4, 20, y0 + 10, P["blue2"]); c.hline(14, 20, y0 + 4, P["blue"])      # pasta/arquivo
        c.rect(14, y0 + 11, 20, y0 + 15, P["red"]); c.hline(14, 20, y0 + 11, shade(P["red"], 1.25))
        c.rect(15, y0 + 26, 19, y0 + 32, P["slate"]); c.rect(16, y0 + 27, 18, y0 + 28, P["g3"])    # telefone
        c.rect(3, y0 + 30, 8, y0 + 36, P["mist"])
    else:                                                  # notebook
        c.rect(11, y0 + 13, 17, y0 + 25, P["silver"]); c.vline(11, y0 + 13, y0 + 25, P["white"]); c.vline(17, y0 + 13, y0 + 25, P["gray"])
        c.rect(8, y0 + 12, 10, y0 + 25, P["slate"]); c.vline(10, y0 + 13, y0 + 24, hx("#2b6bd6")); c.vline(8, y0 + 12, y0 + 25, P["gray"])
        c.rect(3, y0 + 3, 9, y0 + 8, P["white"]); c.hline(4, 8, y0 + 5, P["silver"])
        c.rect(15, y0 + 30, 20, y0 + 36, P["sand"]); c.hline(15, 20, y0 + 30, P["tan"])
        c.rect(3, y0 + 31, 6, y0 + 34, P["blue2"]); c.hline(3, 6, y0 + 31, P["blue"])
    # pegada no chão: tampo deslocado para baixo pela altura da lateral
    return _shadow_wrap(c, 1, y0 + H_FACE, 22, y0 + 40 + H_FACE - 1)


def mesa_cadastro():
    """Mesa principal do cadastro (26 x 56), virada para a esquerda: balcão para os visitantes, câmera da foto
    apontada para o oeste, monitor de lado, teclado do lado do atendente, papéis e carimbo. Canvas 30 x 82."""
    c = Cv(30, 82)
    y0 = MON + 2
    x1, y1 = _desk_base(c, 1, y0, 28, 56, lip=5)
    # câmera de foto (virada para o visitante)
    c.rect(6, y0 + 8, 11, y0 + 15, P["ink"]); c.rect(7, y0 + 9, 10, y0 + 14, P["slate"]); c.hline(7, 10, y0 + 9, P["gray"])
    c.rect(5, y0 + 10, 6, y0 + 13, P["gray"]); c.pt(5, y0 + 11, hx("#9fd8ff")); c.pt(5, y0 + 12, hx("#0f141f"))   # lente
    c.rect(8, y0 + 16, 9, y0 + 18, P["gray"])                                                                      # tripé
    c.hline(6, 11, y0 + 19, P["slate"])
    # monitor de lado + teclado e mouse
    _monitor(c, 16, y0 + 22, y0 + 33)
    _keyboard(c, 22, y0 + 26, 13)
    # papéis, carimbo e caneca
    c.rect(8, y0 + 40, 15, y0 + 50, P["white"]); c.hline(9, 14, y0 + 43, P["silver"]); c.hline(9, 14, y0 + 46, P["silver"])
    c.rect(10, y0 + 38, 17, y0 + 47, P["mist"]); c.hline(11, 16, y0 + 41, P["silver"])
    c.rect(21, y0 + 44, 25, y0 + 49, P["blue2"]); c.rect(22, y0 + 42, 24, y0 + 44, P["slate"])
    c.rect(21, y0 + 4, 24, y0 + 7, P["red"]); c.hline(21, 24, y0 + 4, shade(P["red"], 1.25))                 # caneca
    return _shadow_wrap(c, 1, y0 + H_FACE, 28, y0 + 56 + H_FACE - 1)


def cadeira_lateral():
    """Cadeira de escritório de lado, encosto no leste (para quem olha para a esquerda). Canvas 16 x 24; base no chão."""
    c = Cv(16, 24)
    c.rect(10, 2, 13, 15, P["deep"]); c.rect(11, 3, 13, 14, P["blue2"]); c.vline(10, 2, 15, P["slate"]); c.hline(11, 13, 3, P["blue"])
    c.rect(2, 14, 12, 18, P["deep"]); c.rect(3, 15, 11, 17, P["blue2"]); c.hline(3, 11, 15, P["blue"])
    c.rect(6, 19, 7, 21, P["gray"])
    c.rect(2, 22, 11, 22, P["slate"]); c.pt(2, 23, P["ink"]); c.pt(7, 23, P["ink"]); c.pt(11, 23, P["ink"])
    c.outline()
    out = Cv(16, 24)
    out.ell(1, 21, 13, 23, (0, 0, 0, 44))
    out.paste(c, 0, 0)
    return out.img


def build():
    save(mesa_cadastro(), "assets/onboarding/mesa_cadastro_esq.png")
    for v in ("pc", "papeis", "notebook"):
        save(mesa_trabalho(v), "assets/onboarding/mesa_trabalho_%s_esq.png" % v)
    save(cadeira_lateral(), "assets/onboarding/cadeira_lateral_esq.png")


if __name__ == "__main__":
    build()
    print("mesas laterais: ok")
