#!/usr/bin/env python3
"""Short: ¿Qué pasa si te encuentras un tiburón? (con Palito)."""
import math
import random

from PIL import ImageDraw

import episodio as ep
from episodio import W, H, AMARILLO, BLANCO, cl, eb, eo, pildora, texto, stick, tpal, aparece, burbujas
import generar_stickman as st
from generar_stickman import NEGRO, sello
from generar_palito2 import burbuja_palito
from generar_ballena import fondo_mar, fondo_superficie, palito_nada

ESCENAS = [
    {"tipo": "gancho", "peligro": 9, "lineas": [("N", "Palito está nadando en el mar… y una aleta viene directa hacia él.")]},
    {"tipo": "huir", "peligro": 9, "lineas": [("P", "¡Nado a la orilla a toda prisa!"),
                                              ("N", "Mala idea: chapotear así parece un pez herido, y le llama todavía más la atención. Muévete despacio y no le pierdas de vista.")]},
    {"tipo": "punto", "peligro": 6, "lineas": [("N", "¿Darle un puñetazo en la nariz? Puede servir, pero es mejor ir a los ojos y a las agallas: son su punto débil.")]},
    {"tipo": "dato", "peligro": 2, "lineas": [("N", "Y tranquilo: en todo el mundo, los tiburones matan a unas diez personas al año. Nosotros matamos a unos cien millones de tiburones.")]},
    {"tipo": "cierre", "peligro": 0, "lineas": [("N", "¿Y tú, volverías a meterte en el agua? Te leo en comentarios. Esto es lo último… y ya.")]},
]

FONDOS = {}
GRIS = (110, 125, 145)
GRIS_OSC = (80, 92, 110)
VIENTRE = (235, 238, 242)


def tiburon(d, x, y, s, t, mira=-1, boca=0.0, cola=True):
    """Tiburón de perfil; (x, y) = centro; mira=-1 hacia la izquierda."""
    m = mira
    P = lambda px, py: (x + px * s * m, y + py * s)  # noqa: E731
    sw = math.sin(t * 6) * 40
    if cola:
        d.polygon([P(-380, 0), P(-560, -170 + sw * 0.5), P(-500, 0), P(-560, 150 + sw * 0.5)], fill=GRIS_OSC)
    d.polygon([P(-80, -95), P(40, -260), P(110, -90)], fill=GRIS_OSC)
    cuerpo = [P(420, 10), P(330, -70), P(150, -110), P(-120, -100), P(-400, -20), P(-400, 20), P(-120, 90), P(150, 105), P(330, 70)]
    d.polygon(cuerpo, fill=GRIS)
    d.polygon([P(400, 25), P(330, 70), P(150, 105), P(-120, 90), P(-400, 20), P(-120, 40), P(150, 50)], fill=VIENTRE)
    d.polygon([P(80, 70), P(-60, 220), P(10, 210), P(160, 90)], fill=GRIS_OSC)
    for i in range(5):
        gx = 150 - i * 22
        d.arc([*P(gx - 12, -40), *P(gx + 12, 40)] if m > 0 else [*P(gx + 12, -40), *P(gx - 12, 40)], 270 if m > 0 else 90, 90 if m > 0 else 270, fill=GRIS_OSC, width=int(6 * s))
    ex, ey = P(300, -30)
    d.ellipse([ex - 14 * s, ey - 14 * s, ex + 14 * s, ey + 14 * s], fill=NEGRO)
    if boca > 0:
        a, b = P(350, 40), P(250, 50)
        c = P(300, 40 + 80 * boca)
        d.polygon([P(380, 30), b, c], fill=(120, 20, 30))
        for k in range(5):
            f = k / 5
            px = 380 + (250 - 380) * f
            d.polygon([P(px - 8, 32), P(px + 8, 32), P(px, 52)], fill=BLANCO)
    else:
        d.line([P(360, 40), P(250, 50)], fill=GRIS_OSC, width=int(6 * s))
    return P


def preparar():
    FONDOS["mar"] = fondo_mar()
    FONDOS["sup"] = fondo_superficie()


def esc_gancho(fr, ui, p, e, ctx):
    t = ctx["t"]
    fr.alpha_composite(FONDOS["sup"])
    d = ImageDraw.Draw(fr, "RGBA")
    pa = tpal(e, "aleta", defecto=0.55)
    fx = W + 200 - (W - 80) * eo(cl((p - 0.1) / 0.9))
    fy = 1240
    d.polygon([(fx - 90, fy), (fx + 10, fy - 230), (fx + 120, fy)], fill=GRIS_OSC)
    for k in range(3):
        d.arc([fx + 60 + k * 70, fy - 20, fx + 160 + k * 70, fy + 20], 200, 340, fill=BLANCO, width=6)
    v = math.sin(t * 6)
    px, py = 300, 1280
    stick(d, px, py + 260, 0.62, dict(lean=0, piernas=[(10, 0), (-10, 0)], brazos=[(120 + 30 * v, 150), (-120 + 30 * v, -150)]),
          cara="susto" if p > pa else "feliz", t=t, mira=1, bob=False)
    d.rectangle([0, 1250, W, H], fill=(25, 110, 180, 230))
    for x in range(-40, W, 140):
        d.arc([x + (t * 60) % 140, 1240, x + 100 + (t * 60) % 140, 1270], 200, 340, fill=(140, 200, 240), width=5)
    du = ImageDraw.Draw(ui, "RGBA")
    if p > pa:
        texto(du, (W / 2, 440), "¡ALETA!", int(160 * aparece(p, pa)), (255, 70, 50), stroke=13)
    ctx["cam"] = (1.0 + 0.1 * p, W / 2, 1250, math.sin(t * 30) * 4 * (p > pa), 0)
    ctx["vig"] = ((120, 0, 0), 0.4 * (p > pa))


def esc_huir(fr, ui, p, e, ctx):
    t = ctx["t"]
    lins = e["lin"]
    p2 = (lins[1]["ini"] - e["ini"]) / (e["fin"] - e["ini"])
    ph = tpal(e, "herido", defecto=0.45)
    pd = tpal(e, "despacio", defecto=0.8)
    pv = tpal(e, "vista", defecto=0.95)
    fr.alpha_composite(FONDOS["mar"])
    d = ImageDraw.Draw(fr, "RGBA")
    burbujas(d, t, 14, 4)
    calma = p > pd
    px, py = 380, 900
    if calma:
        pts = stick(d, px, py + 300, 0.62, dict(lean=0, piernas=[(15, 5), (-15, 5)], brazos=[(80, 70), (-80, -70)]), cara="listo", t=t, mira=1, bob=False)
    else:
        v = math.sin(t * 30)
        pts = stick(d, px, py + 300, 0.62, dict(lean=10, piernas=[(40 * v, 30), (-40 * v, 30)], brazos=[(150 + 40 * v, 170), (-150 + 40 * v, -170)]), cara="susto", t=t, mira=1, bob=False)
        rnd = random.Random(int(t * 20))
        for _ in range(10):
            a = rnd.uniform(0, 2 * math.pi)
            r = rnd.uniform(140, 220)
            d.line([(px + math.cos(a) * r, py + 100 + math.sin(a) * r), (px + math.cos(a) * (r + 40), py + 100 + math.sin(a) * (r + 40))], fill=(255, 255, 255, 200), width=6)
    ang = t * 1.2
    sx = 540 + math.cos(ang) * 260 if not calma else 820
    sy = 1350 + math.sin(ang) * 60
    tiburon(d, sx, sy, 0.75, t, mira=-1 if math.sin(ang) > 0 or calma else 1)
    du = ImageDraw.Draw(ui, "RGBA")
    burbuja_palito(ui, e, ctx, (pts["cabeza"][0] + 60, pts["cabeza"][1] - 60))
    if p > p2:
        sello(ui, "MALA IDEA", cl((p - p2) / 0.08), y=420, col=(220, 30, 40), size=110)
    if p > ph and not calma:
        pildora(du, W / 2, 600, "= pez herido", int(62 * aparece(p, ph)), AMARILLO, NEGRO)
    if calma:
        pildora(du, W / 2, 600, "despacio", int(70 * aparece(p, pd)), (40, 160, 80), BLANCO)
    if p > pv:
        pildora(du, W / 2, 1520, "no le pierdas de vista", int(56 * aparece(p, pv)), BLANCO, NEGRO)
    ctx["vig"] = ((0, 0, 40), 0.5)
    ctx["cam"] = (1.0, W / 2, H / 2)


def esc_punto(fr, ui, p, e, ctx):
    t = ctx["t"]
    pn = tpal(e, "nariz", defecto=0.25)
    po = tpal(e, "ojos", defecto=0.6)
    pa = tpal(e, "agallas", defecto=0.75)
    pd = tpal(e, "débil", defecto=0.92)
    fr.alpha_composite(FONDOS["mar"])
    d = ImageDraw.Draw(fr, "RGBA")
    P = tiburon(d, 230, 1050, 1.3, t, mira=1, boca=0.3 + 0.2 * math.sin(t * 3), cola=False)
    du = ImageDraw.Draw(ui, "RGBA")

    def diana(pt, col, k, txt, dy):
        r = 70 * max(eb(cl(k / 0.1)), .05)
        du.ellipse([pt[0] - r, pt[1] - r, pt[0] + r, pt[1] + r], outline=col, width=10)
        du.ellipse([pt[0] - r * 0.4, pt[1] - r * 0.4, pt[0] + r * 0.4, pt[1] + r * 0.4], outline=col, width=8)
        texto(du, (pt[0], pt[1] + dy), txt, int(50 * max(eb(cl(k / 0.1)), .05)), col, stroke=6)

    if p > pn:
        diana(P(410, 0), (255, 200, 40), p - pn, "nariz: a veces", 130)
    if p > po:
        diana(P(300, -30), (60, 220, 110), p - po, "OJOS", -120)
    if p > pa:
        diana(P(130, 0), (60, 220, 110), p - pa, "AGALLAS", 140)
    if p > pd:
        sello(ui, "PUNTO DÉBIL", cl((p - pd) / 0.08), y=420, col=(40, 160, 80), size=100)
    ctx["cam"] = (1.0 + 0.05 * p, W / 2, H / 2)


def mini_tiburon(d, x, y, s):
    d.polygon([(x - 30 * s, y), (x + 30 * s, y - 10 * s), (x + 40 * s, y), (x + 30 * s, y + 10 * s)], fill=GRIS)
    d.polygon([(x - 30 * s, y), (x - 45 * s, y - 14 * s), (x - 45 * s, y + 14 * s)], fill=GRIS)
    d.polygon([(x, y - 6 * s), (x + 8 * s, y - 22 * s), (x + 14 * s, y - 6 * s)], fill=GRIS)


def esc_dato(fr, ui, p, e, ctx):
    t = ctx["t"]
    pp = tpal(e, "personas", defecto=0.35)
    pm = tpal(e, "millones", defecto=0.8)
    fr.alpha_composite(st.grad((14, 30, 70), (6, 10, 28)))
    d = ImageDraw.Draw(fr, "RGBA")
    du = ImageDraw.Draw(ui, "RGBA")
    pildora(du, W / 2, 420, "CADA AÑO", int(60 * aparece(p, 0)), AMARILLO, NEGRO)
    if p > pp:
        k = aparece(p, pp)
        texto(du, (W / 2, 560), "~10 personas", int(80 * k), BLANCO, stroke=8)
        for i in range(10):
            stick(d, 150 + i * 87, 820, 0.18, dict(lean=0, piernas=[(10, 0), (-10, 0)], brazos=[(20, 20), (-20, -20)]), cara="feliz", t=t, bob=False)
    if p > pm:
        k = cl((p - pm) / 0.15)
        texto(du, (W / 2, 950), "~100 MILLONES", int(100 * aparece(p, pm)), (255, 90, 90), stroke=10)
        texto(du, (W / 2, 1050), "de tiburones", int(60 * aparece(p, pm)), BLANCO, stroke=7)
        n = int(220 * k)
        for i in range(n):
            mini_tiburon(d, 70 + (i % 14) * 68, 1160 + (i // 14) * 30, 0.7)
    ctx["cam"] = (1.0, W / 2, H / 2)


ESC = {"gancho": esc_gancho, "huir": esc_huir, "punto": esc_punto, "dato": esc_dato,
       "cierre": ep.cierre_pregunta("¿VOLVERÍAS", "AL AGUA?")}
INTENSIDAD = {"gancho": 1.0, "huir": 1.0, "punto": 0.7, "dato": 0.4, "cierre": 0.4}
EFECTOS = [
    ("gancho", "aleta", 0, "boom", 1.2), ("gancho", None, 0.1, "splash", 0.6),
    ("huir", None, 0.05, "splash", 0.9), ("huir", "Mala", 0, "boom", 1.0), ("huir", "despacio", 0, "ding", 0.8),
    ("punto", "nariz", 0, "pop", 0.9), ("punto", "ojos", 0, "ding", 0.9), ("punto", "agallas", 0, "ding", 0.9), ("punto", "débil", 0, "boom", 0.9),
    ("dato", "personas", 0, "ding", 0.8), ("dato", "millones", 0, "boom", 1.0),
    ("cierre", "comentarios", 0, "ding", 1.0),
]


def ambiente(n, S):
    import numpy as np
    rng = np.random.default_rng(3)
    a = np.convolve(rng.standard_normal(n), np.ones(200) / 200, mode="same") * 0.7
    a[int(S["dato"]["ini"] * ep.SR):] *= 0.1
    return a


if __name__ == "__main__":
    ep.run("tiburon", ESCENAS, ESC, INTENSIDAD, EFECTOS, preparar=preparar, portada=2.6, ambiente=ambiente)
