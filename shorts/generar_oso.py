#!/usr/bin/env python3
"""Short: ¿Qué pasa si te persigue un oso? (con Palito)."""
import math
import random

from PIL import Image, ImageDraw

import episodio as ep
from episodio import W, H, AMARILLO, BLANCO, cl, eb, eo, pildora, texto, stick, tpal, aparece
import generar_stickman as st
from generar_stickman import NEGRO, sello
from generar_palito2 import burbuja_palito
from generar_rayo import tachar
from generar_arena import checklist

ESCENAS = [
    {"tipo": "gancho", "peligro": 9, "lineas": [("N", "Palito está de excursión… y un oso de trescientos kilos viene corriendo hacia él.")]},
    {"tipo": "corre", "peligro": 9, "lineas": [("P", "¡Pues corro!"),
                                               ("N", "Error: un oso corre a más de cincuenta kilómetros por hora. Usain Bolt, a cuarenta y cuatro. No tienes nada que hacer.")]},
    {"tipo": "arbol", "peligro": 8, "lineas": [("P", "¡Pues al árbol!"),
                                               ("N", "Tampoco: muchos osos trepan mejor que tú.")]},
    {"tipo": "muerto", "peligro": 5, "lineas": [("N", "¿Hacerse el muerto? Con el oso pardo, sí: boca abajo, manos en la nuca y quieto. Casi siempre solo quiere asustarte.")]},
    {"tipo": "negro", "peligro": 10, "lineas": [("N", "Pero con el oso negro, al revés: si te ataca, pelea con todo. Ese sí te ve como comida.")]},
    {"tipo": "cierre", "peligro": 0, "lineas": [("N", "¿Y tú, correrías o te harías el muerto? Te leo en comentarios. Esto es lo último… y ya.")]},
]

FONDOS = {}
PARDO = ((120, 76, 42), (92, 56, 30))
NEGRO_OSO = ((40, 36, 40), (24, 22, 26))


def oso(d, x, y, s, t, mira=-1, ph=0.0, col=PARDO, boca=0.0):
    """Oso a cuatro patas; (x, y) = suelo bajo el centro; mira=-1 a la izquierda."""
    piel, osc = col
    cy = y - 190 * s
    for i, dx in enumerate([-120, -60, 80, 140]):
        sw = math.sin(ph + i * math.pi / 2) * 30 * s
        lx = x + dx * s * mira + sw
        d.rounded_rectangle([lx - 34 * s, cy, lx + 34 * s, y], 24 * s, fill=osc if i % 2 else piel)
        d.ellipse([lx - 38 * s, y - 26 * s, lx + 38 * s, y + 6 * s], fill=osc)
    d.ellipse([x - 210 * s, cy - 120 * s, x + 210 * s, cy + 90 * s], fill=piel)
    d.ellipse([x + 40 * s * mira - 110 * s, cy - 160 * s, x + 40 * s * mira + 110 * s, cy - 20 * s], fill=piel)
    hx, hy = x + 220 * s * mira, cy - 80 * s
    for ex in (-50, 40):
        d.ellipse([hx + ex * s - 26 * s, hy - 100 * s, hx + ex * s + 26 * s, hy - 50 * s], fill=osc)
    d.ellipse([hx - 90 * s, hy - 85 * s, hx + 90 * s, hy + 80 * s], fill=piel)
    mx = hx + 70 * s * mira
    d.ellipse([mx - 55 * s, hy - 10 * s, mx + 55 * s, hy + 55 * s], fill=(200, 160, 120) if col is PARDO else (150, 120, 100))
    d.ellipse([mx + 25 * s * mira - 18 * s, hy - 4 * s, mx + 25 * s * mira + 18 * s, hy + 22 * s], fill=NEGRO)
    if boca > 0:
        d.chord([mx - 40 * s, hy + 20 * s, mx + 40 * s, hy + (40 + 50 * boca) * s], 0, 180, fill=(150, 20, 30))
        for k in (-20, 0, 20):
            d.polygon([(mx + k * s - 6 * s, hy + 34 * s), (mx + k * s + 6 * s, hy + 34 * s), (mx + k * s, hy + 50 * s)], fill=BLANCO)
    ex = hx + 10 * s * mira
    d.ellipse([ex - 12 * s, hy - 40 * s, ex + 12 * s, hy - 16 * s], fill=NEGRO)


def fondo_bosque():
    img = st.grad((140, 200, 240), (220, 240, 230))
    d = ImageDraw.Draw(img, "RGBA")
    rnd = random.Random(3)
    pts = [(0, 1100)] + [(x, 820 + rnd.randint(-80, 60)) for x in range(0, W + 120, 120)] + [(W, 1100)]
    d.polygon(pts, fill=(120, 150, 170))
    for x in range(-40, W + 60, 70):
        st.pino(d, x, 1150 + rnd.randint(-20, 20), rnd.uniform(0.8, 1.2), (50, 110, 70))
    d.rectangle([0, 1150, W, H], fill=(140, 170, 90))
    d.rectangle([0, 1420, W, H], fill=(120, 150, 75))
    for _ in range(50):
        x, y = rnd.randint(0, W), rnd.randint(1180, 1650)
        for k in (-1, 0, 1):
            d.line([(x, y), (x + k * 12, y - 24)], fill=(90, 130, 60), width=4)
    return img


def preparar():
    FONDOS["bosque"] = fondo_bosque()
    n = FONDOS["bosque"].copy()
    n.alpha_composite(Image.new("RGBA", (W, H), (10, 20, 70, 170)))
    d = ImageDraw.Draw(n, "RGBA")
    rnd = random.Random(5)
    for _ in range(80):
        x, y = rnd.randint(0, W), rnd.randint(200, 800)
        r = rnd.choice([2, 2, 3, 4])
        d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 255, 230, 220))
    d.ellipse([780, 300, 900, 420], fill=(250, 250, 220))
    FONDOS["noche"] = n


def esc_gancho(fr, ui, p, e, ctx):
    t = ctx["t"]
    fr.alpha_composite(FONDOS["bosque"])
    d = ImageDraw.Draw(fr, "RGBA")
    po = tpal(e, "oso", defecto=0.4)
    pk = tpal(e, "kilos", defecto=0.6)
    pc = tpal(e, "corriendo", defecto=0.75)
    k = cl((p - po + 0.05) / 0.5)
    bx = W + 300 - 620 * eo(k)
    oso(d, bx, 1520, 0.95, t, mira=-1, ph=t * 12, boca=0.6 if p > pc else 0.0)
    susto = p > po
    pose = st.pose_andar(t * 7) if not susto else dict(lean=-10, piernas=[(14, 0), (-14, 0)], brazos=[(140, 160), (-140, -160)])
    stick(d, 280, 1560, 0.7, pose, cara="susto" if susto else "feliz", t=t, sombrero="explorador")
    du = ImageDraw.Draw(ui, "RGBA")
    if p > po:
        texto(du, (W / 2, 440), "¡UN OSO!", int(150 * aparece(p, po)), (255, 70, 50), stroke=13)
    if p > pk:
        pildora(du, W / 2, 600, "300 KILOS", int(70 * aparece(p, pk)), AMARILLO, NEGRO)
    ctx["cam"] = (1.0 + 0.08 * p, W / 2, 1300, math.sin(t * 50) * 6 * (p > pc), 0)
    ctx["vig"] = ((120, 0, 0), 0.35 * (p > po))


def barra(ui, y, nombre, kmh, k, col):
    if k <= 0:
        return
    d = ImageDraw.Draw(ui, "RGBA")
    kk = eb(cl(k / 0.15))
    largo = 700 * kmh / 56 * kk
    d.rounded_rectangle([80, y, 80 + max(largo, 60), y + 80], 40, fill=col)
    d.text((110, y + 40), nombre, font=ep.F(ep.BLACK, 40), fill=BLANCO, anchor="lm")
    d.text((80 + max(largo, 60) + 20, y + 40), f"{kmh} km/h", font=ep.F(ep.BLACK, 44), fill=BLANCO, anchor="lm",
           stroke_width=5, stroke_fill=NEGRO)


def esc_corre(fr, ui, p, e, ctx):
    t = ctx["t"]
    lins = e["lin"]
    p2 = (lins[1]["ini"] - e["ini"]) / (e["fin"] - e["ini"])
    pc = tpal(e, "cincuenta", defecto=0.4)
    pb = tpal(e, "Bolt", defecto=0.6)
    pn = tpal(e, "nada", defecto=0.9)
    fr.alpha_composite(FONDOS["bosque"])
    d = ImageDraw.Draw(fr, "RGBA")
    for i in range(8):
        x = (i * 180 - t * 900) % (W + 200) - 100
        d.line([(x, 1600), (x + 90, 1600)], fill=(240, 240, 220, 160), width=8)
    st.lineas_vel(d, t, 1.0, dirx=-1)
    gap = 520 - 340 * cl((p - p2) / (1 - p2))
    px = 760
    stick(d, px, 1560, 0.68, st.pose_andar(t * 16, correr=True), cara="susto", t=t, mira=1, sombrero="explorador")
    oso(d, px - gap, 1540, 0.85, t, mira=1, ph=t * 16, boca=0.7)
    du = ImageDraw.Draw(ui, "RGBA")
    burbuja_palito(ui, e, ctx, (px + 40, 1000))
    barra(ui, 520, "OSO", 56, p - pc, (150, 90, 50))
    barra(ui, 630, "BOLT", 44, p - pb, (60, 120, 220))
    barra(ui, 740, "PALITO", 25, p - pb - 0.06, (90, 90, 100))
    if p > pn:
        sello(ui, "NO CORRAS", cl((p - pn) / 0.08), y=420, col=(220, 30, 40), size=100)
    ctx["cam"] = (1.0, W / 2, H / 2, math.sin(t * 40) * 3, 0)


def arbol(d, x, t):
    d.rectangle([x - 70, 300, x + 70, 1580], fill=(110, 75, 45))
    for i in range(12):
        y = 360 + i * 100
        d.arc([x - 60, y, x + 60, y + 40], 200, 340, fill=(80, 52, 30), width=6)
    for cx, cy, r in [(x - 200, 380, 170), (x + 180, 340, 180), (x, 240, 200)]:
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(50, 120, 70))


def esc_arbol(fr, ui, p, e, ctx):
    t = ctx["t"]
    lins = e["lin"]
    p2 = (lins[1]["ini"] - e["ini"]) / (e["fin"] - e["ini"])
    pt = tpal(e, "trepan", defecto=0.7)
    fr.alpha_composite(FONDOS["bosque"])
    d = ImageDraw.Draw(fr, "RGBA")
    ax = W / 2
    arbol(d, ax, t)
    py = 1500 - 520 * eo(cl(p / 0.4))
    v = math.sin(t * 14)
    stick(d, ax + 40, py, 0.6, dict(lean=0, piernas=[(40 + 30 * v, 60), (-30 - 30 * v, -40)], brazos=[(150 + 20 * v, 170), (-150 + 20 * v, -170)]),
          cara="susto", t=t, mira=-1, bob=False, sombrero="explorador")
    oy = 1560 - 600 * eo(cl((p - pt) / 0.3))
    # oso trepando, de espaldas: cuerpo vertical
    piel, osc = PARDO
    d.ellipse([ax - 150, oy - 360, ax + 150, oy], fill=piel)
    d.ellipse([ax - 110, oy - 470, ax + 110, oy - 270], fill=piel)
    for ex in (-80, 80):
        d.ellipse([ax + ex - 30, oy - 480, ax + ex + 30, oy - 420], fill=osc)
    for sx in (-1, 1):
        d.rounded_rectangle([ax + sx * 140 - 30, oy - 360 + 40 * v * sx, ax + sx * 140 + 30, oy - 200 + 40 * v * sx], 25, fill=osc)
    du = ImageDraw.Draw(ui, "RGBA")
    burbuja_palito(ui, e, ctx, (ax + 160, py - 330))
    if p > p2:
        sello(ui, "TAMPOCO", cl((p - p2) / 0.08), y=420, col=(220, 30, 40), size=110)
    if p > pt:
        pildora(du, W / 2, 1460, "trepan mejor que tú", int(60 * aparece(p, pt)), AMARILLO, NEGRO)
    ctx["cam"] = (1.0, W / 2, H / 2)


def esc_muerto(fr, ui, p, e, ctx):
    t = ctx["t"]
    pp = tpal(e, "pardo", defecto=0.25)
    pb = tpal(e, "boca", defecto=0.4)
    pn = tpal(e, "nuca", defecto=0.55)
    pq = tpal(e, "quieto", defecto=0.65)
    pa = tpal(e, "asustarte", defecto=0.9)
    fr.alpha_composite(FONDOS["bosque"])
    d = ImageDraw.Draw(fr, "RGBA")
    if p < pb:
        stick(d, 360, 1560, 0.7, dict(lean=0, piernas=[(10, 0), (-10, 0)], brazos=[(30, 20), (-30, -20)]), cara="confuso", t=t, sombrero="explorador")
    else:
        st.stick_rotado(fr, 520, 1560, 90, s=0.65, pose=dict(lean=0, piernas=[(8, 0), (-8, 0)], brazos=[(160, -60), (160, -60)]), cara="listo", t=t)
    se_va = eo(cl((p - pa) / 0.12))
    bx = 860 + 500 * se_va
    oso(d, bx, 1560, 0.75, t, mira=1 if se_va > 0 else -1, ph=t * 6 * (se_va > 0) + math.sin(t * 3))
    du = ImageDraw.Draw(ui, "RGBA")
    if p > pp:
        pildora(du, W / 2, 940, "OSO PARDO", int(62 * aparece(p, pp)), PARDO[0], BLANCO)
    checklist(ui, ["Boca abajo", "Manos en la nuca", "Quieto"], [p - pb, p - pn, p - pq])
    if p > pa:
        texto(du, (W / 2, 1100), "solo quiere asustarte", int(54 * aparece(p, pa)), BLANCO, stroke=7)
    ctx["cam"] = (1.0, W / 2, H / 2)


def esc_negro(fr, ui, p, e, ctx):
    t = ctx["t"]
    pn = tpal(e, "negro", defecto=0.2)
    pp = tpal(e, "pelea", defecto=0.5)
    pc = tpal(e, "comida", defecto=0.9)
    fr.alpha_composite(FONDOS["noche"])
    d = ImageDraw.Draw(fr, "RGBA")
    v = math.sin(t * 16)
    oso(d, 720, 1560, 0.95, t, mira=-1, ph=math.sin(t * 4), col=NEGRO_OSO, boca=0.5 + 0.5 * abs(v))
    lucha = p > pp
    pose = dict(lean=-15, piernas=[(25, 10), (-20, 5)], brazos=[(120 + 40 * v, 140 + 40 * v), (90, 110)]) if lucha else dict(lean=0, piernas=[(10, 0), (-10, 0)], brazos=[(30, 20), (-30, -20)])
    pts = stick(d, 280, 1560, 0.7, pose, cara="listo" if lucha else "susto", t=t, mira=1, sombrero="explorador")
    if lucha:
        h = pts["mano0"]
        a = math.radians(-60 + 50 * v)
        d.line([h, (h[0] + math.cos(a) * 200, h[1] + math.sin(a) * 200)], fill=(110, 70, 40), width=18)
    du = ImageDraw.Draw(ui, "RGBA")
    if p > pn:
        pildora(du, W / 2, 600, "OSO NEGRO", int(66 * aparece(p, pn)), (30, 30, 34), BLANCO)
    if p > pp:
        sello(ui, "¡PELEA!", cl((p - pp) / 0.08), y=420, col=(220, 30, 40), size=130)
    if p > pc:
        pildora(du, W / 2, 1450, "te ve como comida", int(58 * aparece(p, pc)), (220, 30, 40), BLANCO)
    ctx["vig"] = ((200, 0, 20), 0.4 + 0.3 * (math.sin(t * 8) > 0) * lucha)
    ctx["cam"] = (1.0, W / 2, H / 2, math.sin(t * 40) * 6 * lucha, 0)


ESC = {"gancho": esc_gancho, "corre": esc_corre, "arbol": esc_arbol, "muerto": esc_muerto, "negro": esc_negro,
       "cierre": ep.cierre_pregunta("¿Y TÚ, QUÉ", "HARÍAS?")}
INTENSIDAD = {"gancho": 1.0, "corre": 1.0, "arbol": 0.8, "muerto": 0.4, "negro": 0.95, "cierre": 0.4}
EFECTOS = [
    ("gancho", "oso", 0, "boom", 1.0), ("gancho", "corriendo", 0, "rugido", 1.0),
    ("corre", "cincuenta", 0, "ding", 0.8), ("corre", "Bolt", 0, "ding", 0.8), ("corre", "nada", 0, "boom", 1.0),
    ("arbol", "Tampoco", 0, "boom", 1.0), ("arbol", "trepan", 0, "rugido", 0.8),
    ("muerto", "boca", 0, "ding", 0.8), ("muerto", "nuca", 0, "ding", 0.8), ("muerto", "quieto", 0, "ding", 0.8),
    ("negro", "negro", 0, "rugido", 1.0), ("negro", "pelea", 0, "boom", 1.2),
    ("cierre", "comentarios", 0, "ding", 1.0),
]

if __name__ == "__main__":
    ep.run("oso", ESCENAS, ESC, INTENSIDAD, EFECTOS, preparar=preparar, portada=2.2)
