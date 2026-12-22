"""Catraca tripé do IFRN CNAT na escala do DVD (jogador 16x24).

Gera:
  assets/onboarding/catraca_estados.png      4 frames 32x40  (corpo fixo: espera | negado A | negado B | liberado)
  assets/onboarding/catraca_braco_tras.png   ARM_FRAMES frames 41x41 (braços que passam ATRÁS do corpo)
  assets/onboarding/catraca_braco_frente.png ARM_FRAMES frames 41x41 (braços na frente do corpo + cubo)
  assets/audio/sfx/catraca_giro.wav          catraca girando (cliques de roquete + trava)

Os frames do mecanismo cobrem 120 graus (um terço de volta). Os três braços são desenhados JUNTOS em cada
frame, a partir do mesmo eixo, então giram como um conjunto rígido. O eixo é inclinado a 45 graus (catraca
tripé real); a projeção 3D abaixo é só uma conta para desenhar os pixels 2D (nenhum modelo 3D vai ao jogo).

Mantém a mesma âncora/colisões da catraca antiga (frame 32x40, offset (-16,-40) no nó):
corpo em x 0..9, faixa de passagem em x 10..27, poste em x 28..31.
"""
import math
import os
import struct
import wave

from common import Cv, P, hx, shade, ROOT, save, INK, CLEAR

FW, FH = 32, 40                 # frame do corpo
ARM_FRAMES = 24                 # frames do mecanismo para 120 graus (5 graus cada)
ARM_CANVAS = 41                 # canvas quadrado do mecanismo (centro = cubo)
ARM_CENTER = 20
HUB = (9, 23)                   # pixel do cubo, em coordenadas do frame do corpo
ARM_LEN = 17                    # braço horizontal vai do cubo (x=9) até x=26, junto ao poste (x=28)
KX, KY = 0.05, 0.18             # inclinação da projeção (vista 3/4 do jogo)
AXIS = math.sqrt(0.5)           # eixo a 45 graus

STEEL = [P["white"], P["mist"], P["mist"], P["silver"], P["silver"], P["gray"], P["gray"], P["slate"]]
LED = {0: hx("#4a5062"), 1: hx("#ff4a40"), 2: hx("#a8322d"), 3: hx("#5ef08a")}


def _wrap(c, shadow_w=30):
    """Contorno + sombra no chão (mesmo molde das outras props)."""
    c.outline()
    out = Cv(c.w, c.h)
    x0 = (c.w - shadow_w) // 2
    out.ell(x0, c.h - 4, x0 + shadow_w, c.h - 1, (0, 0, 0, 50))
    out.paste(c, 0, 0)
    return out


# ------------------------------------------------------------------ corpo fixo
def _screen(c, f):
    bg = {0: hx("#10141f"), 1: hx("#4a1210"), 2: hx("#2a0f0e"), 3: hx("#0f3a22")}[f]
    c.rect(2, 3, 7, 10, P["slate"])               # moldura
    c.rect(3, 4, 6, 9, bg)                        # vidro
    c.hline(2, 7, 3, P["gray"])
    if f == 0:                                    # leitor facial: enquadramento + rosto
        for (x, y) in ((3, 4), (6, 4), (3, 9), (6, 9)):
            c.pt(x, y, P["blue2"])
        c.rect(4, 5, 5, 6, P["sky"]); c.hline(3, 6, 8, P["blue"])
    elif f in (1, 2):                             # X
        col = P["red"] if f == 1 else hx("#8a2a25")
        for (x, y) in ((3, 5), (6, 5), (4, 6), (5, 6), (4, 7), (5, 7), (3, 8), (6, 8)):
            c.pt(x, y, col)
    else:                                         # visto
        col = hx("#5ef08a")
        for (x, y) in ((3, 7), (4, 8), (5, 7), (6, 6), (6, 5)):
            c.pt(x, y, col)
    c.rect(4, 11, 5, 11, P["silver"])             # haste


def _body(c, f):
    # coluna de inox (8 px de largura útil) com brilho e junta
    for i, col in enumerate(STEEL):
        c.vline(1 + i, 16, 35, col)
    c.vline(2, 18, 31, P["white"])
    c.hline(1, 8, 26, P["silver"]); c.hline(1, 8, 27, P["gray"])
    c.hline(1, 8, 34, P["slate"]); c.hline(1, 8, 35, P["navy"])      # rodapé
    # placa do cubo (de onde sai o eixo dos braços)
    c.rect(7, 20, 8, 26, P["slate"]); c.vline(8, 20, 26, P["navy"])
    # tampa preta + LED
    c.rect(1, 12, 8, 15, P["navy"]); c.hline(1, 8, 12, P["slate"]); c.hline(1, 8, 13, P["slate"])
    led = LED[f]
    c.hline(2, 7, 14, led)
    if f in (1, 3):
        c.hline(3, 6, 13, shade(led, 1.15))
    c.pt(2, 14, shade(led, 0.75)); c.pt(7, 14, shade(led, 0.75))
    _screen(c, f)
    # poste direito (fim da faixa), com lâmpada de estado
    for i, col in enumerate([P["white"], P["mist"], P["silver"], P["gray"]]):
        c.vline(28 + i, 19, 36, col)
    c.rect(28, 16, 31, 18, P["navy"]); c.hline(28, 31, 16, P["slate"])
    c.hline(29, 30, 17, led)
    c.hline(28, 31, 35, P["slate"])


def turnstile_sheet():
    """4 frames 32x40: 0 espera | 1 negado A | 2 negado B | 3 liberado. Sem braços (ver mecanismo)."""
    sheet = Cv(FW * 4, FH)
    for f in range(4):
        c = Cv(FW, FH)
        _body(c, f)
        sheet.paste(_wrap(c), f * FW, 0)
    return sheet.img


# ------------------------------------------------------------------ mecanismo giratório
def _project(phi):
    """Ponta do braço no ângulo phi (rad), em px relativos ao cubo. Retorna (dx, dy, profundidade)."""
    x = ARM_LEN * math.cos(phi)
    y = ARM_LEN * math.sin(phi) * AXIS
    z = -ARM_LEN * math.sin(phi) * AXIS           # z > 0 = em direção ao jogador
    return x + KX * z, -y + KY * z, z


def _line(x0, y0, x1, y1):
    n = max(abs(x1 - x0), abs(y1 - y0), 1)
    pts = []
    for i in range(n + 1):
        pts.append((int(round(x0 + (x1 - x0) * i / n)), int(round(y0 + (y1 - y0) * i / n))))
    return pts


def _arm(c, dx, dy, back):
    f = 0.78 if back else 1.0
    col = lambda k: shade(P[k], f)
    cx = cy = ARM_CENTER
    tx, ty = cx + int(round(dx)), cy + int(round(dy))
    for (x, y) in _line(cx, cy, tx, ty):
        c.pt(x, y, col("mist")); c.pt(x + 1, y, col("mist"))
        c.pt(x, y + 1, col("silver")); c.pt(x + 1, y + 1, col("silver"))
    c.rect(tx - 1, ty - 1, tx + 1, ty + 1, col("silver"))       # ponteira
    c.pt(tx - 1, ty - 1, col("white")); c.pt(tx + 1, ty + 1, col("gray"))


def _mechanism_layers():
    back = Cv(ARM_CANVAS * ARM_FRAMES, ARM_CANVAS)
    front = Cv(ARM_CANVAS * ARM_FRAMES, ARM_CANVAS)
    for k in range(ARM_FRAMES):
        theta = math.radians(120.0 * k / ARM_FRAMES)
        arms = sorted((_project(theta + i * 2.0 * math.pi / 3.0) for i in range(3)), key=lambda a: a[2])
        fb, ff = Cv(ARM_CANVAS, ARM_CANVAS), Cv(ARM_CANVAS, ARM_CANVAS)
        for (dx, dy, z) in arms:
            is_back = z < -0.5
            _arm(fb if is_back else ff, dx, dy, is_back)
        # cubo do eixo (sempre na frente)
        cx = cy = ARM_CENTER
        ff.rect(cx - 1, cy - 1, cx + 2, cy + 2, P["silver"])
        ff.hline(cx - 1, cx + 1, cy - 1, P["white"]); ff.vline(cx + 2, cy - 1, cy + 2, P["gray"])
        ff.pt(cx, cy, P["slate"])
        back.paste(fb.outline(), k * ARM_CANVAS, 0)
        front.paste(ff.outline(), k * ARM_CANVAS, 0)
    return back.img, front.img


def build_art():
    save(turnstile_sheet(), "assets/onboarding/catraca_estados.png")
    back, front = _mechanism_layers()
    save(back, "assets/onboarding/catraca_braco_tras.png")
    save(front, "assets/onboarding/catraca_braco_frente.png")


# ------------------------------------------------------------------ som: catraca girando
RATE = 22050


def _click(freq, dur, vol):
    n = int(RATE * dur)
    out = []
    for i in range(n):
        t = i / RATE
        env = math.exp(-t * 70.0)
        # clique metálico: seno + um ruído determinístico curto
        noise = math.sin(i * 12.9898) * 43758.5453
        noise = (noise - math.floor(noise)) * 2.0 - 1.0
        out.append((0.7 * math.sin(2 * math.pi * freq * t) + 0.3 * noise) * env * vol)
    return out


def build_audio():
    """Roquete acelera e desacelera (acompanha o easing da animação) e termina com a trava."""
    total = 0.85
    samples = [0.0] * int(RATE * (total + 0.2))
    clicks = 9
    for j in range(clicks):
        u = (j + 0.5) / clicks
        # posição no tempo acompanha o ease-in-out senoidal (mais lento nas pontas)
        t = (math.acos(1.0 - 2.0 * u)) / math.pi * total
        for i, s in enumerate(_click(1500 + 60 * (j % 3), 0.045, 0.30)):
            idx = int(t * RATE) + i
            if idx < len(samples):
                samples[idx] += s
    lock = _click(260, 0.12, 0.55)
    start = int(RATE * total)
    for i, s in enumerate(lock):
        if start + i < len(samples):
            samples[start + i] += s
    path = os.path.join(ROOT, "assets/audio/sfx/catraca_giro.wav")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with wave.open(path, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(RATE)
        w.writeframes(b"".join(struct.pack("<h", int(max(-1, min(1, s)) * 32767)) for s in samples))


if __name__ == "__main__":
    build_art()
    build_audio()
    print("catraca: ok")
