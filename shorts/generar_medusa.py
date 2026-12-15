#!/usr/bin/env python3
"""Short: ¿Qué pasa si te pica una medusa? (con Palito)."""
import math
import random

from PIL import Image, ImageDraw

import episodio as ep
from episodio import W, H, AMARILLO, BLANCO, cl, eb, eo, pildora, texto, stick, tpal, aparece, burbujas
import generar_stickman as st
from generar_stickman import NEGRO, sello
from generar_palito2 import burbuja_palito
from generar_rayo import tachar
from generar_arena import checklist

ESCENAS = [
    {"tipo": "gancho", "peligro": 8, "lineas": [("N", "A Palito le acaba de picar una medusa… y su amigo ya se está bajando el bañador.")]},
    {"tipo": "mito", "peligro": 8, "lineas": [("P", "¡Venga, hazme pis encima!"),
                                              ("N", "Ni se te ocurra: el pis puede hacer que los restos de la medusa suelten todavía más veneno.")]},
    {"tipo": "correcto", "peligro": 4, "lineas": [("N", "Agua del grifo, tampoco: también lo empeora. Lo correcto: lavar con agua del mar, sin frotar, quitar los restos con pinzas y poner frío. Pero nunca hielo directo.")]},
    {"tipo": "avispa", "peligro": 10, "lineas": [("N", "Y si vas a Australia, cuidado con la avispa de mar: su veneno puede matar a una persona en pocos minutos.")]},
    {"tipo": "cierre", "peligro": 0, "lineas": [("N", "¿Y a ti, te ha picado alguna vez una medusa? Te leo en comentarios. Esto es lo último… y ya.")]},
]

FONDOS = {}
MAR_Y = 1250


def fondo_playa():
    img = st.grad((110, 190, 245), (200, 235, 255))
    d = ImageDraw.Draw(img, "RGBA")
    d.ellipse([780, 260, 940, 420], fill=(255, 235, 150))
    d.rectangle([0, 900, W, MAR_Y], fill=(40, 150, 200))
    for y in range(920, MAR_Y, 50):
        for x in range(-40, W, 150):
            d.arc([x + (y % 100), y, x + 100 + (y % 100), y + 24], 200, 340, fill=(150, 215, 245), width=4)
    d.polygon([(0, MAR_Y), (W, MAR_Y - 40), (W, H), (0, H)], fill=(240, 215, 160))
    rnd = random.Random(2)
    for _ in range(120):
        x, y = rnd.randint(0, W), rnd.randint(MAR_Y, H)
        d.ellipse([x - 3, y - 3, x + 3, y + 3], fill=(215, 185, 130))
    # sombrilla
    d.line([(900, 1700), (860, 1300)], fill=(240, 240, 240), width=12)
    d.chord([700, 1200, 1020, 1400], 180, 360, fill=(230, 60, 60))
    for i in range(4):
        d.chord([700 + i * 80, 1240, 780 + i * 80, 1340], 180, 360, fill=(250, 250, 250) if i % 2 else (230, 60, 60))
    return img


def medusa(fr, x, y, s, t, col=(240, 140, 200), alpha=170, largo=1.0):
    capa = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(capa, "RGBA")
    pul = 1 + 0.06 * math.sin(t * 4)
    for i in range(7):
        x0 = x - 70 * s + i * 23 * s
        pts = [(x0 + math.sin(t * 3 + i + k * 0.5) * 16 * s, y + k * 26 * s * largo) for k in range(12)]
        d.line(pts, fill=(*col, 200), width=max(3, int(6 * s)), joint="curve")
    d.chord([x - 110 * s * pul, y - 120 * s, x + 110 * s * pul, y + 40 * s], 180, 360, fill=(*col, alpha))
    d.ellipse([x - 25 * s, y - 75 * s, x + 25 * s, y - 45 * s], fill=(255, 235, 250, 230))
    fr.alpha_composite(capa)


def preparar():
    FONDOS["playa"] = fondo_playa()


def esc_gancho(fr, ui, p, e, ctx):
    t = ctx["t"]
    fr.alpha_composite(FONDOS["playa"])
    d = ImageDraw.Draw(fr, "RGBA")
    pm = tpal(e, "medusa", defecto=0.35)
    pa = tpal(e, "amigo", defecto=0.6)
    pb = tpal(e, "bañador", defecto=0.85)
    picado = True
    pts = stick(d, 380, 1520, 0.7, dict(lean=-10, piernas=[(10, 0), (-50, 60)], brazos=[(140, 160), (-140, -160)]) if picado else st.POSES["pie"],
                cara="susto" if picado else "feliz", t=t)
    medusa(fr, 480, 1120, 0.8, t)
    if picado:
        pie = pts["pie1"]
        for k in range(4):
            d.line([(pie[0] - 70 + k * 18, pie[1] - 120), (pie[0] - 50 + k * 18, pie[1] - 40)], fill=(240, 50, 60), width=7)
    if p > pa:
        k = eo(cl((p - pa) / 0.2))
        stick(d, W + 150 - 400 * k, 1600, 0.7, dict(lean=0, piernas=[(10, 0), (-10, 0)], brazos=[(30, 10), (-30, -10)] if p < pb else [(20, -40), (-20, 40)]),
              cara="listo", t=t, mira=-1, sombrero="pelo")
    du = ImageDraw.Draw(ui, "RGBA")
    if picado:
        texto(du, (W / 2, 440), "¡ZAS!", int(170 * aparece(p, -0.08)), (255, 70, 50), stroke=14)
    if p > pb:
        pildora(du, W / 2, 620, "¿QUÉ HACES?", int(70 * aparece(p, pb)), AMARILLO, NEGRO)
    ctx["cam"] = (1.0 + 0.06 * p, W / 2, 1300, math.sin(t * 50) * 8 * (p < 0.12), 0)
    ctx["vig"] = ((120, 0, 0), 0.35 * picado)


def esc_mito(fr, ui, p, e, ctx):
    t = ctx["t"]
    lins = e["lin"]
    p2 = (lins[1]["ini"] - e["ini"]) / (e["fin"] - e["ini"])
    pv = tpal(e, "veneno", defecto=0.85)
    fr.alpha_composite(st.grad((60, 20, 40), (20, 6, 20)))
    d = ImageDraw.Draw(fr, "RGBA")
    # lupa sobre la piel
    cx, cy, r = W / 2, 1050, 380
    d.ellipse([cx - r - 30, cy - r - 30, cx + r + 30, cy + r + 30], fill=(60, 60, 70))
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(245, 200, 180))
    d.line([(cx + r * 0.7, cy + r * 0.7), (cx + r * 1.1, cy + r * 1.1)], fill=(60, 60, 70), width=60)
    rnd = random.Random(4)
    dispara = cl((p - p2 - 0.1) / 0.4)
    for i in range(26):
        a = rnd.uniform(0, 2 * math.pi)
        rr = rnd.uniform(0, r - 50)
        x, y = cx + math.cos(a) * rr, cy + math.sin(a) * rr
        d.ellipse([x - 16, y - 22, x + 16, y + 22], fill=(200, 120, 190), outline=(120, 60, 110), width=4)
        if dispara > rnd.uniform(0, 1):
            l = 60 + 30 * math.sin(t * 20 + i)
            ang = rnd.uniform(0, 2 * math.pi)
            d.line([(x, y), (x + math.cos(ang) * l, y + math.sin(ang) * l)], fill=(160, 40, 140), width=5)
            d.ellipse([x - 26, y - 26, x + 26, y + 26], outline=(255, 80, 120, 160), width=4)
    if p > p2:
        for i in range(8):
            gy = (cy - r - 200) + ((t * 700 + i * 90) % 500)
            d.ellipse([cx - 200 + i * 55 - 10, gy - 14, cx - 200 + i * 55 + 10, gy + 14], fill=(250, 220, 60, 200))
    du = ImageDraw.Draw(ui, "RGBA")
    texto(du, (cx, cy - r - 60), "restos de medusa", int(50 * aparece(p, 0)), BLANCO, stroke=6)
    burbuja_palito(ui, e, ctx, (W / 2 - 80, 700))
    if p > p2:
        sello(ui, "NI SE TE OCURRA", cl((p - p2) / 0.08), y=420, col=(220, 30, 40), size=80)
    if p > pv:
        pildora(du, W / 2, 1530, "pis = MÁS veneno", int(66 * aparece(p, pv)), (220, 30, 40), BLANCO)
    ctx["cam"] = (1.0, W / 2, H / 2)


def grifo(d, x, y, s):
    d.rounded_rectangle([x - 120 * s, y - 40 * s, x + 60 * s, y + 20 * s], 20 * s, fill=(190, 195, 205))
    d.rounded_rectangle([x + 20 * s, y, x + 70 * s, y + 90 * s], 10 * s, fill=(190, 195, 205))
    d.rectangle([x - 50 * s, y - 90 * s, x - 20 * s, y - 40 * s], fill=(160, 165, 175))
    d.ellipse([x - 90 * s, y - 110 * s, x + 20 * s, y - 80 * s], fill=(160, 165, 175))
    for k in range(4):
        d.ellipse([x + 35 * s, y + (110 + k * 40) * s, x + 55 * s, y + (130 + k * 40) * s], fill=(120, 190, 255))


def esc_correcto(fr, ui, p, e, ctx):
    t = ctx["t"]
    pg = tpal(e, "grifo", defecto=0.08)
    pt = tpal(e, "tampoco", defecto=0.15)
    pm = tpal(e, "mar", defecto=0.4)
    pf = tpal(e, "frotar", defecto=0.5)
    pp = tpal(e, "pinzas", defecto=0.62)
    pr = tpal(e, "frío", defecto=0.72)
    ph = tpal(e, "hielo", defecto=0.9)
    fr.alpha_composite(FONDOS["playa"])
    d = ImageDraw.Draw(fr, "RGBA")
    du = ImageDraw.Draw(ui, "RGBA")
    if p < pm:
        grifo(du, W / 2, 800, 2.0 * aparece(p, pg))
        if p > pt:
            tachar(ui, W / 2, 820, 180, cl((p - pt) / 0.1))
    else:
        checklist(ui, ["Agua del mar", "Sin frotar", "Quitar restos con pinzas", "Frío (nunca hielo directo)"],
                  [p - pm, p - pf, p - pp, p - pr])
    stick(d, 330, 1560, 0.6, dict(lean=-5, piernas=[(80, 80), (60, 70)], brazos=[(40, 30), (-40, -30)]), cara="confuso", t=t, mira=1)
    v = math.sin(t * 3)
    pts = stick(d, 660, 1600, 0.65, dict(lean=-20, piernas=[(10, 0), (-10, 0)], brazos=[(120, 120 + 20 * v), (100, 110)]), cara="feliz", t=t, mira=-1, sombrero="pelo")
    if p > pm:
        h = pts["mano0"]
        d.polygon([(h[0] - 70, h[1] - 50), (h[0] + 30, h[1] - 50), (h[0] + 15, h[1] + 50), (h[0] - 55, h[1] + 50)], fill=(80, 150, 220))
        if pm < p < pf + 0.05:
            for k in range(8):
                gy = h[1] + 50 + ((t * 600 + k * 40) % 200)
                d.ellipse([h[0] - 110 - k * 6, gy - 8, h[0] - 94 - k * 6, gy + 8], fill=(120, 200, 255))
    if p > ph:
        pildora(du, W / 2, 1460, "el hielo quema la piel", int(54 * aparece(p, ph)), BLANCO, NEGRO)
    ctx["cam"] = (1.0, W / 2, H / 2)


def esc_avispa(fr, ui, p, e, ctx):
    t = ctx["t"]
    pa = tpal(e, "avispa", defecto=0.35)
    pm = tpal(e, "matar", defecto=0.7)
    pmin = tpal(e, "minutos", defecto=0.9)
    fr.alpha_composite(st.grad((10, 40, 80), (2, 8, 24)))
    d = ImageDraw.Draw(fr, "RGBA")
    burbujas(d, t, 16, 6)
    k = eo(cl(p / 0.4))
    # cubo translúcido (cubomedusa) con tentáculos largos
    x, y = W / 2, 1500 - 520 * k
    capa = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    dc = ImageDraw.Draw(capa, "RGBA")
    for i in range(4):
        for j in range(5):
            x0 = x - 150 + i * 100 + j * 8
            pts = [(x0 + math.sin(t * 2 + i + j + q * 0.3) * 20, y + 60 + q * 50) for q in range(16)]
            dc.line(pts, fill=(170, 230, 255, 150), width=4, joint="curve")
    dc.rounded_rectangle([x - 170, y - 230, x + 170, y + 70], 60, fill=(170, 230, 255, 110), outline=(200, 245, 255, 200), width=5)
    fr.alpha_composite(capa)
    du = ImageDraw.Draw(ui, "RGBA")
    pildora(du, W / 2, 440, "AUSTRALIA", int(60 * aparece(p, 0.05)), AMARILLO, NEGRO)
    if p > pa:
        texto(du, (W / 2, 580), "AVISPA DE MAR", int(110 * aparece(p, pa)), (255, 90, 90), stroke=11)
    if p > pm:
        sello(ui, "PUEDE MATAR", cl((p - pm) / 0.08), y=1460, col=(220, 30, 40), size=100)
    if p > pmin:
        pildora(du, W / 2, 1590, "en pocos minutos", int(56 * aparece(p, pmin)), BLANCO, NEGRO)
    ctx["vig"] = ((200, 0, 20), 0.35 + 0.3 * (math.sin(t * 8) > 0) * (p > pm))


ESC = {"gancho": esc_gancho, "mito": esc_mito, "correcto": esc_correcto, "avispa": esc_avispa,
       "cierre": ep.cierre_pregunta("¿TE HA PICADO", "UNA MEDUSA?")}
INTENSIDAD = {"gancho": 0.9, "mito": 0.8, "correcto": 0.5, "avispa": 0.95, "cierre": 0.4}
EFECTOS = [
    ("gancho", None, 0.0, "boom", 1.2),
    ("gancho", "medusa", 0, "boom", 1.2), ("gancho", "bañador", 0, "pop", 1.0),
    ("mito", "Ni", 0, "boom", 1.0), ("mito", "veneno", 0, "crack", 0.8),
    ("correcto", "tampoco", 0, "boom", 0.8),
    ("correcto", "mar", 0, "ding", 0.8), ("correcto", "frotar", 0, "ding", 0.8), ("correcto", "pinzas", 0, "ding", 0.8), ("correcto", "frío", 0, "ding", 0.8),
    ("avispa", "avispa", 0, "boom", 1.0), ("avispa", "matar", 0, "boom", 1.2),
    ("cierre", "comentarios", 0, "ding", 1.0),
]

if __name__ == "__main__":
    ep.run("medusa", ESCENAS, ESC, INTENSIDAD, EFECTOS, preparar=preparar, portada=2.4)
