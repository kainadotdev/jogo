"""Área de cadastro (introdução): catraca com estados, balcão da portaria, terminal de cadastro,
sinalização, batentes, tapetes e porta de vidro; mais efeitos sonoros procedurais (WAV)."""
import math
import os
import struct
import wave
from common import Cv, P, hx, shade, mix, speckle, save, outline, ROOT, INK


def wrap(c, w=None, shadow=True):
    c.outline()
    if not shadow:
        return c.img
    out = Cv(c.w, c.h)
    w = w or int(c.w * 0.85); x0 = (c.w - w) // 2
    out.ell(x0, c.h - 4, x0 + w, c.h - 1, (0, 0, 0, 50))
    out.paste(c, 0, 0)
    return out.img


def turnstile_sheet():
    """Corpo da catraca (4 frames 32x40: espera | negado A | negado B | liberado). O mecanismo giratório
    (3 braços em um eixo, 24 frames = 120 graus) e o som estão em turnstile.py."""
    import turnstile
    return turnstile.turnstile_sheet()


def balcao_portaria():
    c = Cv(120, 46)
    c.rect(4, 22, 115, 42, P["wood2"])           # frente
    c.rect(6, 26, 113, 40, shade(P["wood2"], 1.12))
    for x in (30, 60, 90):
        c.vline(x, 26, 40, P["wood3"])
    c.rect(0, 14, 119, 24, P["wood"]); c.hline(0, 119, 14, shade(P["wood"], 1.3)); c.hline(0, 119, 24, P["wood2"])  # tampo
    c.rect(2, 18, 117, 21, shade(P["wood"], 1.12))
    c.rect(38, 28, 82, 38, P["g1"]); c.frame(38, 28, 82, 38, P["g0"]); c.hline(39, 81, 29, P["g3"])
    c.text(46, 31, "PORTARIA", P["white"])
    c.rect(88, 4, 104, 15, P["slate"]); c.rect(90, 6, 102, 13, hx("#8ad0ff")); c.hline(90, 102, 6, hx("#c8e8ff")); c.rect(94, 15, 99, 17, P["gray"])
    c.rect(10, 12, 24, 16, P["white"]); c.hline(11, 22, 14, P["silver"]); c.rect(14, 10, 28, 14, P["mist"])
    c.ell(54, 9, 62, 15, P["yellow"]); c.rect(57, 7, 59, 9, P["orange"])
    c.rect(108, 9, 114, 15, P["blue2"]); c.rect(109, 7, 113, 9, P["slate"])
    return wrap(c, 112)


def computador_cadastro():
    c = Cv(52, 44)
    c.rect(2, 24, 49, 32, P["wood"]); c.hline(2, 49, 24, shade(P["wood"], 1.3)); c.hline(2, 49, 32, P["wood2"])
    c.rect(4, 33, 47, 41, P["wood2"]); c.vline(25, 33, 41, P["wood3"])
    c.rect(14, 5, 38, 21, P["slate"]); c.rect(16, 7, 36, 19, hx("#0f3a22")); c.frame(16, 7, 36, 19, P["ink"])
    for y in (9, 12, 15):
        c.hline(18, 30 - (y % 3) * 2, y, hx("#5ef08a"))
    c.rect(32, 8, 34, 10, hx("#9bf0b8")); c.rect(24, 21, 28, 24, P["gray"])
    c.rect(12, 26, 40, 29, P["mist"]); c.hline(14, 38, 27, P["silver"])   # teclado
    c.rect(43, 26, 46, 29, P["white"])                                     # mouse/papel
    return wrap(c, 46)


def placa(text, w):
    c = Cv(w, 22)
    c.rect(2, 0, 3, 5, P["slate"]); c.rect(w - 4, 0, w - 3, 5, P["slate"])
    c.rect(0, 5, w - 1, 20, P["g1"]); c.frame(0, 5, w - 1, 20, P["g0"]); c.frame(2, 7, w - 3, 18, P["g3"])
    tw = 4 * len(text) - 1
    c.text((w - tw) // 2, 10, text, P["white"])
    return wrap(c, shadow=False)


def batente():
    c = Cv(16, 34)
    c.rect(3, 4, 12, 31, P["mist"]); c.vline(3, 4, 31, P["white"]); c.vline(12, 4, 31, P["silver"])
    c.rect(1, 1, 14, 5, P["walk2"]); c.hline(1, 14, 1, P["white"]); c.rect(1, 29, 14, 32, P["silver"])
    return wrap(c, 14)


def porta_entrada():
    c = Cv(72, 52)
    c.rect(0, 0, 71, 51, P["slate"]); c.rect(2, 2, 69, 49, P["gray"])
    for x0 in (4, 37):
        c.rect(x0, 6, x0 + 30, 49, hx("#7fb6d9")); c.rect(x0, 6, x0 + 30, 16, hx("#a8d4ee"))
        c.frame(x0, 6, x0 + 30, 49, P["silver"]); c.vline(x0 + 15, 6, 49, P["slate"])
        c.line(x0 + 4, 40, x0 + 14, 18, hx("#d0ecfa")); c.line(x0 + 18, 44, x0 + 26, 26, hx("#d0ecfa"))
        c.rect(x0 + (12 if x0 == 4 else 17), 26, x0 + (13 if x0 == 4 else 18), 32, P["silver"])
    c.rect(2, 2, 69, 5, P["navy"]); c.rect(30, 0, 41, 2, P["g3"])
    return wrap(c, 66)


def tapete(color):
    c = Cv(72, 32)
    base_ = {"azul": hx("#2f5fb0"), "verde": hx("#2f8a4a")}[color]
    c.rect(0, 0, 71, 31, shade(base_, 0.7)); c.rect(2, 2, 69, 29, base_)
    c.frame(4, 4, 67, 27, mix(base_, P["white"], 0.45))
    for x in range(8, 64, 8):
        c.pt(x, 15, mix(base_, P["white"], 0.45)); c.pt(x + 1, 16, mix(base_, P["white"], 0.45))
    speckle(c, (2, 2, 69, 29), [shade(base_, 1.15), shade(base_, 0.85)], 0.1, 4)
    return c.img


def tapete_porta():
    c = Cv(40, 52)
    c.rect(0, 0, 39, 51, hx("#8a3a2f")); c.rect(2, 2, 37, 49, P["terra"]); c.frame(4, 4, 35, 47, hx("#e6a48c"))
    for y in range(8, 46, 6):
        c.hline(8, 31, y, hx("#c4553f"))
    speckle(c, (2, 2, 37, 49), [shade(P["terra"], 1.12), shade(P["terra"], 0.88)], 0.1, 6)
    return c.img


def build_props():
    out = {"balcao_portaria": balcao_portaria(), "computador_cadastro": computador_cadastro(),
           "placa_cadastro": placa("CADASTRO", 44), "placa_catracas": placa("CATRACAS", 44),
           "porta_entrada": porta_entrada(), "tapete_azul": tapete("azul"),
           "tapete_verde": tapete("verde"), "tapete_porta": tapete_porta()}
    for n, im in out.items():
        save(im, f"assets/onboarding/{n}.png")
    import turnstile
    turnstile.build_art()                      # catraca_estados + catraca_braco_tras + catraca_braco_frente
    out["catraca_estados"] = turnstile.turnstile_sheet()
    return out


# ---------------------------------------------------------------- efeitos sonoros (WAV 22,05 kHz, mono)
RATE = 22050


def tone(freq, dur, vol=0.35, shape="sine", fade=0.01):
    n = int(RATE * dur)
    out = []
    for i in range(n):
        t = i / RATE
        ph = (t * freq) % 1.0
        s = math.sin(2 * math.pi * freq * t) if shape == "sine" else (1.0 if ph < 0.5 else -1.0)
        env = min(1.0, i / (RATE * fade), (n - i) / (RATE * fade))
        out.append(s * vol * env)
    return out


def silence(dur):
    return [0.0] * int(RATE * dur)


def write(name, samples):
    path = os.path.join(ROOT, f"assets/audio/sfx/{name}.wav")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with wave.open(path, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(RATE)
        w.writeframes(b"".join(struct.pack("<h", int(max(-1, min(1, s)) * 32767)) for s in samples))


def build_audio():
    write("acesso_negado", tone(150, 0.14, 0.4, "square") + silence(0.05) + tone(110, 0.22, 0.4, "square"))
    write("acesso_liberado", tone(660, 0.1, 0.35) + tone(880, 0.1, 0.35) + tone(1320, 0.22, 0.3))
    write("alerta", tone(1000, 0.05, 0.3, "square") + silence(0.03) + tone(1400, 0.09, 0.3, "square"))
    write("cadastro_ok", tone(523, 0.1, 0.3) + tone(659, 0.1, 0.3) + tone(784, 0.1, 0.3) + tone(1047, 0.3, 0.3))
    write("clique", tone(900, 0.03, 0.25, "square"))
    import turnstile
    turnstile.build_audio()                    # catraca_giro.wav


def build_all():
    pr = build_props()
    build_audio()
    return pr
