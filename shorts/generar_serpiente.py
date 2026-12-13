#!/usr/bin/env python3
"""Short: ¿Qué pasa si te muerde una víbora? (con Palito)."""
import math
import random

from PIL import ImageDraw

import episodio as ep
from episodio import W, H, AMARILLO, BLANCO, cl, eb, eo, pildora, texto, stick, tpal, aparece
import generar_stickman as st
from generar_stickman import NEGRO, sello
from generar_palito2 import burbuja_palito
from generar_rayo import tachar
from generar_arena import checklist

ESCENAS = [
    {"tipo": "gancho", "peligro": 9, "lineas": [("N", "A Palito le acaba de morder una víbora… y su amigo quiere chuparle el veneno.")]},
    {"tipo": "chupar", "peligro": 8, "lineas": [("N", "Error de película: casi no sacas veneno, y encima le metes en la herida las bacterias de tu boca.")]},
    {"tipo": "cuerda", "peligro": 7, "lineas": [("P", "¿Y si me aprieto la pierna con una cuerda?"),
                                                ("N", "Tampoco: cortar la sangre puede dañar la pierna sin remedio. Ni cortes, ni hielo.")]},
    {"tipo": "correcto", "peligro": 4, "lineas": [("N", "Lo correcto: calma, quítate anillos y pulseras, no muevas la zona y al hospital. Allí tienen el antídoto.")]},
    {"tipo": "dato", "peligro": 10, "lineas": [("N", "Y no es broma: según la Organización Mundial de la Salud, las serpientes matan a más de ochenta mil personas al año.")]},
    {"tipo": "cierre", "peligro": 0, "lineas": [("N", "Mándaselo a alguien que salga al campo: puede salvarle la vida. Esto es lo último… y ya.")]},
]

FONDOS = {}
PIEL = (150, 120, 80)
OSC = (70, 50, 35)


def fondo_campo():
    img = st.grad((150, 200, 240), (250, 225, 180))
    d = ImageDraw.Draw(img, "RGBA")
    d.ellipse([780, 250, 930, 400], fill=(255, 235, 150))
    rnd = random.Random(6)
    pts = [(0, 1150)] + [(x, 950 + rnd.randint(-60, 40)) for x in range(0, W + 120, 120)] + [(W, 1150)]
    d.polygon(pts, fill=(170, 160, 120))
    d.rectangle([0, 1150, W, H], fill=(200, 175, 120))
    for _ in range(25):
        x, y = rnd.randint(0, W), rnd.randint(1180, 1700)
        r = rnd.randint(14, 40)
        d.ellipse([x - r, y - r * 0.6, x + r, y + r * 0.6], fill=(160, 150, 140))
    for _ in range(60):
        x, y = rnd.randint(0, W), rnd.randint(1160, 1700)
        for k in (-1, 0, 1):
            d.line([(x, y), (x + k * 12, y - 26)], fill=(150, 150, 70), width=4)
    return img


def vibora(d, x, y, s, t, mira=-1, ataque=0.0):
    pts = []
    for i in range(26):
        f = i / 25
        px = x - mira * f * 520 * s
        py = y + math.sin(f * 9 + t * 3) * 40 * s * (0.4 + f)
        pts.append((px, py))
    hx, hy = pts[0]
    hx += mira * 80 * s * ataque
    hy -= 60 * s * ataque
    pts[0] = (hx, hy)
    d.line(pts, fill=PIEL, width=int(48 * s), joint="curve")
    for i in range(1, 25, 2):
        a, b = pts[i], pts[i + 1]
        d.line([(a[0], a[1] - 12 * s), (b[0], b[1] + 12 * s)], fill=OSC, width=int(14 * s))
    d.polygon([(hx - mira * 30 * s, hy - 34 * s), (hx + mira * 60 * s, hy - 10 * s), (hx + mira * 60 * s, hy + 14 * s), (hx - mira * 30 * s, hy + 34 * s)], fill=PIEL, outline=OSC)
    d.ellipse([hx + mira * 20 * s - 8 * s, hy - 18 * s, hx + mira * 20 * s + 8 * s, hy - 4 * s], fill=(240, 200, 40))
    d.line([(hx + mira * 18 * s, hy - 16 * s), (hx + mira * 22 * s, hy - 6 * s)], fill=NEGRO, width=int(4 * s))
    if math.sin(t * 9) > 0.3:
        tx = hx + mira * 60 * s
        d.line([(tx, hy + 2 * s), (tx + mira * 40 * s, hy + 2 * s)], fill=(220, 40, 60), width=int(5 * s))
        d.line([(tx + mira * 40 * s, hy + 2 * s), (tx + mira * 52 * s, hy - 8 * s)], fill=(220, 40, 60), width=int(4 * s))
        d.line([(tx + mira * 40 * s, hy + 2 * s), (tx + mira * 52 * s, hy + 12 * s)], fill=(220, 40, 60), width=int(4 * s))


def preparar():
    FONDOS["campo"] = fondo_campo()


def palito_sentado(d, x, y, t, cara="susto", brazos=None):
    return stick(d, x, y, 0.65, dict(lean=-5, piernas=[(80, 85), (85, 95)], brazos=brazos or [(140, 160), (-30, -20)]), cara=cara, t=t, mira=1, bob=False)


def esc_gancho(fr, ui, p, e, ctx):
    t = ctx["t"]
    fr.alpha_composite(FONDOS["campo"])
    d = ImageDraw.Draw(fr, "RGBA")
    pv = tpal(e, "víbora", defecto=0.3)
    pa = tpal(e, "amigo", defecto=0.6)
    pc = tpal(e, "chuparle", defecto=0.8)
    mordido = p > pv
    if not mordido:
        pts = stick(d, 330, 1560, 0.7, st.pose_andar(t * 7), cara="feliz", t=t)
    else:
        pts = palito_sentado(d, 280, 1560, t)
        pie = (pts["pie0"][0] - 40, pts["pie0"][1] - 20)
        for k in (-14, 14):
            d.ellipse([pie[0] + k - 7, pie[1] - 7, pie[0] + k + 7, pie[1] + 7], fill=(220, 30, 40))
    vibora(d, 640 - 120 * eo(cl(p / max(pv, 0.1))), 1540, 0.9, t, mira=-1, ataque=1.0 if pv - 0.05 < p < pv + 0.1 else 0.0)
    if p > pa:
        k = eo(cl((p - pa) / 0.15))
        stick(d, W + 150 - 330 * k, 1600, 0.7, dict(lean=-25 if p > pc else 0, piernas=[(10, 0), (-10, 0)], brazos=[(60, 90), (40, 80)]),
              cara="listo", t=t, mira=-1, sombrero="pelo")
    du = ImageDraw.Draw(ui, "RGBA")
    if mordido:
        texto(du, (W / 2, 440), "¡ÑAC!", int(170 * aparece(p, pv)), (255, 70, 50), stroke=14)
        pildora(du, W / 2, 610, "VÍBORA", int(64 * aparece(p, pv + 0.05)), PIEL, BLANCO)
    ctx["cam"] = (1.0 + 0.06 * p, W / 2, 1300, math.sin(t * 50) * 8 * (pv < p < pv + 0.1), 0)
    ctx["vig"] = ((120, 0, 0), 0.4 * mordido)


def esc_chupar(fr, ui, p, e, ctx):
    t = ctx["t"]
    pe = tpal(e, "película", defecto=0.1)
    pv = tpal(e, "veneno", defecto=0.35)
    pb = tpal(e, "bacterias", defecto=0.8)
    fr.alpha_composite(FONDOS["campo"])
    d = ImageDraw.Draw(fr, "RGBA")
    pts = palito_sentado(d, 300, 1560, t, cara="confuso")
    v = math.sin(t * 10) * 5
    stick(d, 720, 1600, 0.7, dict(lean=-35 + v, piernas=[(60, 90), (30, 70)], brazos=[(60, 80), (50, 70)]), cara="listo", t=t, mira=-1, sombrero="pelo")
    du = ImageDraw.Draw(ui, "RGBA")
    sello(ui, "ERROR DE PELÍCULA", cl((p - pe) / 0.08), y=420, col=(220, 30, 40), size=74)
    if p > pv:
        pildora(du, W / 2, 600, "casi no sacas veneno", int(58 * aparece(p, pv)), AMARILLO, NEGRO)
    if p > pb:
        rnd = random.Random(2)
        k = cl((p - pb) / 0.15)
        for i in range(int(24 * k)):
            x = 520 + rnd.uniform(-160, 160) + math.sin(t * 4 + i) * 10
            y = 1250 + rnd.uniform(-140, 140)
            du.ellipse([x - 14, y - 9, x + 14, y + 9], fill=(90, 200, 90), outline=(30, 110, 40), width=3)
        texto(du, (W / 2, 1450), "+ bacterias", int(64 * aparece(p, pb)), (90, 220, 100), stroke=7)
    ctx["cam"] = (1.0 + 0.08 * p, 500, 1300)


def icono(du, x, y, cual, k):
    s = max(eb(cl(k / 0.1)), .05)
    du.rounded_rectangle([x - 120 * s, y - 120 * s, x + 120 * s, y + 120 * s], 30, fill=(255, 255, 255, 235))
    if cual == "cuerda":
        for i in range(5):
            du.arc([x - 70 * s, y - 70 * s + i * 22 * s, x + 70 * s, y - 30 * s + i * 22 * s], 0, 360, fill=(180, 130, 70), width=int(10 * s))
    elif cual == "cuchillo":
        du.polygon([(x - 80 * s, y + 20 * s), (x + 70 * s, y - 60 * s), (x + 40 * s, y + 20 * s)], fill=(190, 195, 205), outline=NEGRO)
        du.rounded_rectangle([x - 110 * s, y + 10 * s, x - 40 * s, y + 50 * s], 10, fill=(90, 60, 40))
    else:
        for dx, dy in ((-40, -30), (30, -20), (-5, 35)):
            du.rounded_rectangle([x + dx * s - 35 * s, y + dy * s - 35 * s, x + dx * s + 35 * s, y + dy * s + 35 * s], 10, fill=(190, 230, 255), outline=(120, 170, 220), width=4)
    texto(du, (x, y + 160 * s), {"cuerda": "cuerda", "cuchillo": "cortes", "hielo": "hielo"}[cual], int(46 * s), BLANCO, stroke=6)


def esc_cuerda(fr, ui, p, e, ctx):
    t = ctx["t"]
    lins = e["lin"]
    p2 = (lins[1]["ini"] - e["ini"]) / (e["fin"] - e["ini"])
    pd = tpal(e, "dañar", defecto=0.55)
    pc = tpal(e, "cortes", defecto=0.8)
    ph = tpal(e, "hielo", defecto=0.92)
    fr.alpha_composite(FONDOS["campo"])
    d = ImageDraw.Draw(fr, "RGBA")
    pts = palito_sentado(d, 400, 1560, t, cara="confuso", brazos=[(70, 90), (60, 80)])
    du = ImageDraw.Draw(ui, "RGBA")
    burbuja_palito(ui, e, ctx, (pts["cabeza"][0] + 40, pts["cabeza"][1] - 40))
    if p > p2:
        icono(du, 220, 800, "cuerda", p - p2)
        tachar(ui, 220, 800, 110, cl((p - p2 - 0.05) / 0.1))
    if p > pc:
        icono(du, 540, 800, "cuchillo", p - pc)
        tachar(ui, 540, 800, 110, cl((p - pc - 0.03) / 0.1))
    if p > ph:
        icono(du, 860, 800, "hielo", p - ph)
        tachar(ui, 860, 800, 110, cl((p - ph - 0.02) / 0.06))
    if p > p2:
        sello(ui, "TAMPOCO", cl((p - p2) / 0.08), y=420, col=(220, 30, 40), size=110)
    if p > pd and p < pc:
        pildora(du, W / 2, 1060, "puede dañar la pierna", int(56 * aparece(p, pd)), AMARILLO, NEGRO)
    ctx["cam"] = (1.0, W / 2, H / 2)


def esc_correcto(fr, ui, p, e, ctx):
    t = ctx["t"]
    pc = tpal(e, "calma", defecto=0.15)
    pa = tpal(e, "anillos", defecto=0.3)
    pm = tpal(e, "muevas", defecto=0.5)
    ph = tpal(e, "hospital", defecto=0.65)
    pn = tpal(e, "antídoto", defecto=0.9)
    fr.alpha_composite(FONDOS["campo"])
    d = ImageDraw.Draw(fr, "RGBA")
    palito_sentado(d, 300, 1560, t, cara="listo", brazos=[(40, 30), (-40, -30)])
    if p > ph:
        k = eo(cl((p - ph) / 0.2))
        x = W + 300 - 450 * k
        d.rounded_rectangle([x - 220, 1250, x + 220, 1520], 30, fill=BLANCO, outline=NEGRO, width=6)
        d.rectangle([x - 220, 1380, x + 220, 1420], fill=(220, 40, 40))
        d.rectangle([x + 20, 1180, x + 80, 1250], fill=(40, 120, 255) if math.sin(t * 16) > 0 else (220, 40, 40))
        d.line([(x - 25, 1320), (x + 25, 1320)], fill=(220, 40, 40), width=16)
        d.line([(x, 1295), (x, 1345)], fill=(220, 40, 40), width=16)
        for wx in (x - 130, x + 130):
            d.ellipse([wx - 50, 1470, wx + 50, 1570], fill=NEGRO)
    checklist(ui, ["Calma", "Fuera anillos y pulseras", "No muevas la zona", "Al hospital"], [p - pc, p - pa, p - pm, p - ph])
    du = ImageDraw.Draw(ui, "RGBA")
    if p > pn:
        pildora(du, W / 2, 1000, "allí tienen el antídoto", int(56 * aparece(p, pn)), (40, 160, 80), BLANCO)
    ctx["cam"] = (1.0, W / 2, H / 2)


def esc_dato(fr, ui, p, e, ctx):
    t = ctx["t"]
    po = tpal(e, "Organización", defecto=0.25)
    pm = tpal(e, "ochenta", defecto=0.65)
    fr.alpha_composite(st.grad((40, 14, 30), (12, 4, 12)))
    d = ImageDraw.Draw(fr, "RGBA")
    vibora(d, 820, 1450, 1.2, t, mira=-1)
    du = ImageDraw.Draw(ui, "RGBA")
    if p > po:
        pildora(du, W / 2, 440, "Organización Mundial de la Salud", int(48 * aparece(p, po)), BLANCO, NEGRO)
    if p > pm:
        k = aparece(p, pm)
        n = int(80000 * eo(cl((p - pm) / 0.2)))
        texto(du, (W / 2, 760), f"+{n:,}".replace(",", "."), int(170 * k), (255, 80, 80), stroke=14)
        texto(du, (W / 2, 900), "muertes al año", int(70 * k), BLANCO, stroke=8)
    ctx["vig"] = ((200, 0, 20), 0.35 + 0.3 * (p > pm) * (math.sin(t * 8) > 0))


ESC = {"gancho": esc_gancho, "chupar": esc_chupar, "cuerda": esc_cuerda, "correcto": esc_correcto, "dato": esc_dato,
       "cierre": ep.cierre_comparte("MÁNDASELO", "a alguien que salga al campo", "puede salvarle la vida", "vida")}
INTENSIDAD = {"gancho": 1.0, "chupar": 0.7, "cuerda": 0.7, "correcto": 0.5, "dato": 0.9, "cierre": 0.4}
EFECTOS = [
    ("gancho", None, 0.02, "siseo", 1.0), ("gancho", "víbora", 0, "boom", 1.2),
    ("chupar", "película", 0, "boom", 0.9), ("chupar", "bacterias", 0, "pop", 1.0),
    ("cuerda", "Tampoco", 0, "boom", 1.0), ("cuerda", "cortes", 0, "crack", 0.8), ("cuerda", "hielo", 0, "crack", 0.8),
    ("correcto", "calma", 0, "ding", 0.8), ("correcto", "anillos", 0, "ding", 0.8), ("correcto", "muevas", 0, "ding", 0.8), ("correcto", "hospital", 0, "ding", 0.8),
    ("dato", None, 0.05, "siseo", 0.8), ("dato", "ochenta", 0, "boom", 1.2),
]

if __name__ == "__main__":
    ep.run("serpiente", ESCENAS, ESC, INTENSIDAD, EFECTOS, preparar=preparar, portada=2.0)
