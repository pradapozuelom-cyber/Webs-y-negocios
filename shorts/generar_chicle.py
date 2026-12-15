#!/usr/bin/env python3
"""Short: ¿Qué pasa si te tragas un chicle? (con Palito)."""
import math

from PIL import ImageDraw

import episodio as ep
from episodio import W, H, AMARILLO, BLANCO, BLACK, F, cl, eb, eo, pildora, texto, stick, tpal, aparece
import generar_stickman as st
from generar_stickman import NEGRO, sello
from generar_palito2 import burbuja_palito
from generar_rayo import tachar

ESCENAS = [
    {"tipo": "gancho", "peligro": 6, "lineas": [("N", "Palito se acaba de tragar el chicle… y dicen que se le va a quedar siete años en la tripa.")]},
    {"tipo": "viaje", "peligro": 4, "lineas": [("P", "¿¡Siete años!?"),
                                               ("N", "Mentira. Es verdad que tu cuerpo no puede digerirlo. Pero tampoco se queda pegado: sigue el camino como todo lo demás.")]},
    {"tipo": "sale", "peligro": 1, "lineas": [("N", "En dos o tres días… sale por donde ya te imaginas."), ("P", "¡Puaj!")]},
    {"tipo": "real", "peligro": 9, "lineas": [("N", "Eso sí: en mil novecientos noventa y ocho, unos médicos de Estados Unidos contaron casos de niños que se tragaban chicles todos los días… y se les formó una bola que les tapó la tripa.")]},
    {"tipo": "cierre", "peligro": 0, "lineas": [("N", "¿Tú también te creías lo de los siete años? Te leo en comentarios. Esto es lo último… y ya.")]},
]

ROSA = (255, 120, 180)
CAMINO = [(540, 560), (540, 700), (540, 850), (600, 900), (680, 960), (640, 1040), (520, 1050), (420, 1100), (420, 1160),
          (650, 1170), (660, 1230), (420, 1240), (420, 1300), (650, 1310), (650, 1380), (540, 1420), (540, 1500)]


def punto_camino(f):
    f = cl(f)
    lens = [math.dist(CAMINO[i], CAMINO[i + 1]) for i in range(len(CAMINO) - 1)]
    obj = f * sum(lens)
    for i, l in enumerate(lens):
        if obj <= l:
            a, b = CAMINO[i], CAMINO[i + 1]
            q = obj / l if l else 0
            return (a[0] + (b[0] - a[0]) * q, a[1] + (b[1] - a[1]) * q)
        obj -= l
    return CAMINO[-1]


def cuerpo_rx(d, tapon=0.0):
    d.ellipse([390, 330, 690, 630], outline=(140, 220, 255), width=8)
    d.rounded_rectangle([300, 680, 780, 1520], 200, outline=(140, 220, 255), width=8)
    d.line([(540, 630), (540, 680)], fill=(140, 220, 255), width=8)
    d.line(CAMINO[:3], fill=(255, 170, 150, 200), width=34, joint="curve")
    d.ellipse([520, 850, 720, 1060], fill=(255, 150, 140, 160), outline=(255, 190, 170), width=5)
    d.line(CAMINO[6:], fill=(255, 170, 150, 200), width=40, joint="curve")
    d.text((760, 950), "estómago", font=F(BLACK, 34), fill=(200, 230, 255), anchor="lm")
    d.text((760, 1260), "intestino", font=F(BLACK, 34), fill=(200, 230, 255), anchor="lm")


def bola(d, x, y, r):
    d.ellipse([x - r, y - r, x + r, y + r], fill=ROSA, outline=(200, 60, 120), width=5)
    d.ellipse([x - r * 0.5, y - r * 0.6, x - r * 0.1, y - r * 0.2], fill=(255, 200, 225))


def esc_gancho(fr, ui, p, e, ctx):
    t = ctx["t"]
    pt = 0.0
    ps = tpal(e, "siete", defecto=0.65)
    fr.alpha_composite(st.grad((255, 200, 120), (250, 150, 110)))
    d = ImageDraw.Draw(fr, "RGBA")
    pts = stick(d, W / 2, 1560, 0.9, dict(lean=0, piernas=[(10, 0), (-10, 0)], brazos=[(30, 20), (-30, -20)] if p < ps else [(150, 170), (-150, -170)]),
                cara="feliz" if p < pt else "susto", t=t)
    hc = pts["cabeza"]
    if p < pt:
        r = 40 + 80 * cl(p / pt)
        bola(d, hc[0] + 110, hc[1] + 30, r)
    elif p < pt + 0.12:
        y = hc[1] + 60 + 300 * cl((p - pt) / 0.12)
        bola(d, hc[0], y, 22)
        texto(ImageDraw.Draw(ui, "RGBA"), (hc[0] + 200, hc[1]), "¡GLUP!", 80, BLANCO, stroke=8)
    du = ImageDraw.Draw(ui, "RGBA")
    if p < ps:
        texto(du, (W / 2, 440), "¡SE LO TRAGÓ!", int(120 * aparece(p, -0.08)), (255, 70, 50), stroke=12)
    if p > ps:
        k = aparece(p, ps)
        du.rounded_rectangle([W / 2 - 270 * k, 380, W / 2 + 270 * k, 700], 30, fill=BLANCO, outline=NEGRO, width=8)
        du.rectangle([W / 2 - 270 * k, 380, W / 2 + 270 * k, 470], fill=(220, 40, 50))
        texto(du, (W / 2, 425), "CALENDARIO", int(44 * k), BLANCO)
        texto(du, (W / 2, 590), "7 AÑOS", int(110 * k), NEGRO)
    ctx["cam"] = (1.0 + 0.1 * p, W / 2, 900, math.sin(t * 50) * 8 * (p < 0.12), 0)


def esc_viaje(fr, ui, p, e, ctx):
    t = ctx["t"]
    lins = e["lin"]
    p2 = (lins[1]["ini"] - e["ini"]) / (e["fin"] - e["ini"])
    pd = tpal(e, "digerirlo", defecto=0.45)
    pc = tpal(e, "camino", defecto=0.8)
    fr.alpha_composite(st.grad((10, 30, 70), (4, 10, 30)))
    d = ImageDraw.Draw(fr, "RGBA")
    cuerpo_rx(d)
    f = 0.25 * eo(cl((p - p2) / 0.3)) + 0.7 * cl((p - pc) / (1 - pc))
    x, y = punto_camino(f)
    bola(d, x, y, 34)
    du = ImageDraw.Draw(ui, "RGBA")
    burbuja_palito(ui, e, ctx, (330, 360))
    if p > p2:
        sello(ui, "MENTIRA", cl((p - p2) / 0.08), y=1430, col=(220, 30, 40), size=100)
    if p > pd:
        pildora(du, W / 2, 1600 - 40, "no se digiere… pero avanza", int(54 * aparece(p, pd)), AMARILLO, NEGRO)
    ctx["cam"] = (1.0, W / 2, H / 2)


def vater(d, x, y, s):
    d.rounded_rectangle([x - 60 * s, y - 330 * s, x + 120 * s, y - 180 * s], 20 * s, fill=(245, 245, 250), outline=NEGRO, width=int(6 * s))
    d.ellipse([x - 170 * s, y - 200 * s, x + 130 * s, y - 120 * s], fill=(245, 245, 250), outline=NEGRO, width=int(6 * s))
    d.polygon([(x - 120 * s, y - 160 * s), (x + 90 * s, y - 160 * s), (x + 50 * s, y), (x - 80 * s, y)], fill=(245, 245, 250), outline=NEGRO)
    d.ellipse([x - 130 * s, y - 190 * s, x + 90 * s, y - 135 * s], fill=(150, 200, 240))


def esc_sale(fr, ui, p, e, ctx):
    t = ctx["t"]
    lins = e["lin"]
    p2 = (lins[1]["ini"] - e["ini"]) / (e["fin"] - e["ini"])
    pi = tpal(e, "imaginas", defecto=0.6)
    fr.alpha_composite(st.grad((200, 230, 250), (150, 200, 235)))
    d = ImageDraw.Draw(fr, "RGBA")
    du = ImageDraw.Draw(ui, "RGBA")
    dias = 1 + int(2.99 * cl(p / max(pi, 0.1)))
    du.rounded_rectangle([W / 2 - 170, 380, W / 2 + 170, 660], 30, fill=BLANCO, outline=NEGRO, width=8)
    du.rectangle([W / 2 - 170, 380, W / 2 + 170, 460], fill=(40, 160, 80))
    texto(du, (W / 2, 420), "DÍA", 44, BLANCO)
    texto(du, (W / 2, 565), str(dias), 140, NEGRO)
    vater(d, 700, 1560, 1.6)
    if p > pi:
        q = cl((p - pi) / 0.15)
        bola(d, 650, 1250 + 50 * math.sin(t * 6), 30)
        texto(du, (650, 1100), "¡ADIÓS!", int(80 * aparece(p, pi)), (40, 160, 80), stroke=8)
    stick(d, 260, 1560, 0.6, dict(lean=0, piernas=[(10, 0), (-10, 0)], brazos=[(60, 120), (-30, -20)]), cara="feliz" if p < p2 else "susto", t=t, mira=1)
    burbuja_palito(ui, e, ctx, (300, 900))
    ctx["cam"] = (1.0, W / 2, H / 2)


def esc_real(fr, ui, p, e, ctx):
    t = ctx["t"]
    pn = tpal(e, "niños", defecto=0.4)
    pd = tpal(e, "días", defecto=0.6)
    pb = tpal(e, "bola", defecto=0.8)
    pt = tpal(e, "tapó", defecto=0.92)
    fr.alpha_composite(st.grad((40, 14, 30), (12, 4, 12)))
    d = ImageDraw.Draw(fr, "RGBA")
    du = ImageDraw.Draw(ui, "RGBA")
    sello(ui, "CASO REAL", cl((p - 0.05) / 0.08), y=420, col=(220, 30, 40), size=100)
    pildora(du, W / 2, 570, "Médicos de EE. UU. · 1998", int(54 * aparece(p, 0.12)), BLANCO, NEGRO)
    # intestino ampliado
    y0 = 1050
    d.rounded_rectangle([60, y0 - 140, W - 60, y0 + 140], 140, fill=(230, 140, 130), outline=(170, 80, 80), width=8)
    d.rounded_rectangle([100, y0 - 90, W - 100, y0 + 90], 90, fill=(255, 190, 170))
    n = int(12 * cl((p - pd) / 0.2)) if p > pd else 0
    if p > pn and p < pb:
        texto(du, (W / 2, 750), "chicle tragado TODOS los días", int(46 * aparece(p, pn)), AMARILLO, stroke=6)
    for i in range(n):
        bola(d, 160 + i * 40 + 20 * math.sin(t * 2 + i), y0 + 20 * math.sin(i), 26)
    if p > pb:
        r = 40 + 50 * eo(cl((p - pb) / 0.1))
        bola(d, W / 2 + 120, y0, r)
        texto(du, (W / 2, 750), "se forma una bola", int(56 * aparece(p, pb)), AMARILLO, stroke=6)
    if p > pt:
        sello(ui, "¡TAPÓN!", cl((p - pt) / 0.08), y=1420, col=(220, 30, 40), size=110)
    ctx["vig"] = ((200, 0, 20), 0.35 + 0.3 * (p > pt) * (math.sin(t * 8) > 0))


ESC = {"gancho": esc_gancho, "viaje": esc_viaje, "sale": esc_sale, "real": esc_real,
       "cierre": ep.cierre_pregunta("¿TÚ TAMBIÉN", "TE LO CREÍAS?")}
INTENSIDAD = {"gancho": 0.7, "viaje": 0.5, "sale": 0.4, "real": 0.9, "cierre": 0.4}
EFECTOS = [
    ("gancho", None, 0.0, "boom", 1.2),
    ("gancho", "tragar", 0, "blup", 2.0), ("gancho", "siete", 0, "boom", 1.0),
    ("viaje", "Mentira", 0, "boom", 1.1), ("viaje", "camino", 0, "blup", 1.5),
    ("sale", None, 0.05, "tic", 1.0), ("sale", None, 0.2, "tic", 1.0), ("sale", None, 0.35, "tic", 1.0),
    ("sale", "imaginas", 0, "splash", 0.8),
    ("real", None, 0.06, "boom", 1.0), ("real", "bola", 0, "pop", 1.0), ("real", "tapó", 0, "boom", 1.2),
    ("cierre", "comentarios", 0, "ding", 1.0),
]

if __name__ == "__main__":
    ep.run("chicle", ESCENAS, ESC, INTENSIDAD, EFECTOS, portada=4.0)
