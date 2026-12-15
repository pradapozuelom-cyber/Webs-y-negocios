#!/usr/bin/env python3
"""Short: ¿Qué pasa si saltas a un agujero que atraviesa la Tierra? (con Palito)."""
import math

from PIL import Image, ImageDraw

import episodio as ep
from episodio import W, H, AMARILLO, BLANCO, BLACK, F, cl, eb, eo, pildora, texto, stick, tpal, aparece, cronometro
import generar_stickman as st
from generar_stickman import NEGRO, sello
from generar_palito2 import burbuja_palito

ESCENAS = [
    {"tipo": "gancho", "peligro": 8, "lineas": [("N", "Palito acaba de saltar a un agujero que atraviesa la Tierra de lado a lado.")]},
    {"tipo": "cae", "peligro": 9, "lineas": [("P", "¡Aaaaaah!"),
                                             ("N", "Sin aire que lo frene, al llegar al centro iría a más de veinticinco mil kilómetros por hora.")]},
    {"tipo": "calor", "peligro": 10, "lineas": [("N", "Pero ahí abajo hay unos cinco mil grados: casi como en la superficie del Sol.")]},
    {"tipo": "otro", "peligro": 4, "lineas": [("N", "Si sobreviviera, saldría por el otro lado en unos cuarenta minutos… y justo al asomarse, volvería a caer."),
                                              ("P", "¿Otra vez?")]},
    {"tipo": "dato", "peligro": 2, "lineas": [("N", "Y si saltas desde España, saldrías en mitad del océano, cerca de Nueva Zelanda.")]},
    {"tipo": "cierre", "peligro": 0, "lineas": [("N", "¿Y tú, saltarías? Te leo en comentarios. Esto es lo último… y ya.")]},
]

FONDOS = {}
CX, CY, R = W / 2, 1060, 470
CAPAS = [(1.0, (70, 140, 80)), (0.97, (200, 90, 50)), (0.55, (240, 150, 40)), (0.2, (255, 230, 120))]


def fondo_espacio():
    img = st.grad((6, 8, 30), (14, 10, 50))
    d = ImageDraw.Draw(img, "RGBA")
    import random
    rnd = random.Random(9)
    for _ in range(140):
        x, y = rnd.randint(0, W), rnd.randint(0, H)
        r = rnd.choice([1, 2, 2, 3])
        d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 255, 240, rnd.randint(120, 255)))
    return img


def tierra(d, t, brillo=0.0):
    for f, col in CAPAS:
        r = R * f
        d.ellipse([CX - r, CY - r, CX + r, CY + r], fill=col)
    if brillo > 0:
        r = R * 0.3 * (1 + 0.1 * math.sin(t * 8))
        d.ellipse([CX - r, CY - r, CX + r, CY + r], fill=(255, 255, 220, int(160 * brillo)))
    d.rectangle([CX - 30, CY - R - 10, CX + 30, CY + R + 10], fill=(20, 16, 24))
    d.line([(CX - 30, CY - R), (CX - 30, CY + R)], fill=(90, 70, 60), width=4)
    d.line([(CX + 30, CY - R), (CX + 30, CY + R)], fill=(90, 70, 60), width=4)


def etiquetas(du, k):
    s = max(k, .05)
    for x, y, txt in [(CX - 330, CY - 300, "corteza"), (CX - 260, CY - 60, "manto"), (CX - 140, CY + 140, "núcleo")]:
        du.text((x, y), txt, font=F(BLACK, int(34 * s)), fill=BLANCO, anchor="mm", stroke_width=4, stroke_fill=NEGRO)


def palito_cae(fr, x, y, t, ang, s=0.42, cara="susto"):
    st.stick_rotado(fr, x, y, ang, s=s, pose=dict(lean=0, piernas=[(25, 15), (-25, 15)], brazos=[(150 + 15 * math.sin(t * 20), 170), (-150, -170)]), cara=cara, t=t)


def preparar():
    FONDOS["esp"] = fondo_espacio()


def esc_gancho(fr, ui, p, e, ctx):
    t = ctx["t"]
    fr.alpha_composite(FONDOS["esp"])
    d = ImageDraw.Draw(fr, "RGBA")
    pa = 0.0
    tierra(d, t)
    du = ImageDraw.Draw(ui, "RGBA")
    if p < pa:
        stick(d, CX - 90, CY - R + 10, 0.45, dict(lean=-20, piernas=[(30, 40), (-10, 10)], brazos=[(150, 160), (130, 150)]), cara="feliz", t=t, mira=1, bob=False)
        ctx["cam"] = (1.6, CX, CY - R)
    else:
        q = cl((p - pa) / 0.7)
        palito_cae(fr, CX, CY - R - 40 + 260 * q * q, t, 180 * q)
        ctx["cam"] = (1.6 - 0.6 * eo(q), CX, CY - R + R * eo(q))
        texto(du, (W / 2, 440), "¡AL AGUJERO!", int(120 * aparece(p, -0.08)), AMARILLO, stroke=12)
        pildora(du, W / 2, 1620 - 60, "12.742 km de lado a lado", int(52 * aparece(p, 0.45)), BLANCO, NEGRO)


def esc_cae(fr, ui, p, e, ctx):
    t = ctx["t"]
    lins = e["lin"]
    p2 = (lins[1]["ini"] - e["ini"]) / (e["fin"] - e["ini"])
    pv = tpal(e, "veinticinco", defecto=0.7)
    fr.alpha_composite(FONDOS["esp"])
    d = ImageDraw.Draw(fr, "RGBA")
    tierra(d, t)
    du = ImageDraw.Draw(ui, "RGBA")
    etiquetas(d, aparece(p, p2))
    q = cl(p / 0.95)
    y = CY - R + R * (1 - math.cos(q * math.pi / 2))
    palito_cae(fr, CX, y, t, 180 + 6 * math.sin(t * 5))
    for i in range(6):
        yy = y - 60 - i * 50
        d.line([(CX - 20 + i * 8, yy), (CX - 20 + i * 8, yy - 40 * q)], fill=(255, 255, 255, 140), width=3)
    burbuja_palito(ui, e, ctx, (CX + 140, y - 120))
    vel = int(25000 * (math.sin(q * math.pi / 2))) if p > p2 else 0
    if p > p2:
        k = aparece(p, p2)
        du.rounded_rectangle([W / 2 - 300 * k, 360, W / 2 + 300 * k, 520], 40, fill=(10, 12, 28, 230))
        texto(du, (W / 2, 440), f"{vel:,} km/h".replace(",", "."), int(96 * k), AMARILLO if p < pv else (255, 90, 90), stroke=8)
    if p > pv:
        sello(ui, "+25.000 km/h", cl((p - pv) / 0.08), y=1580, col=(220, 30, 40), size=84)
    ctx["cam"] = (1.0 + 0.4 * eo(q), CX, y + 60, math.sin(t * 40) * 3 * q, 0)


def esc_calor(fr, ui, p, e, ctx):
    t = ctx["t"]
    pc = tpal(e, "cinco", defecto=0.35)
    ps = tpal(e, "Sol", defecto=0.85)
    fr.alpha_composite(FONDOS["esp"])
    d = ImageDraw.Draw(fr, "RGBA")
    tierra(d, t, brillo=cl(p / 0.3))
    palito_cae(fr, CX, CY + 20 * math.sin(t * 3), t, 180, cara="frio" if p < pc else "susto")
    du = ImageDraw.Draw(ui, "RGBA")
    if p > pc:
        texto(du, (W / 2, 440), "≈ 5.000 °C", int(140 * aparece(p, pc)), (255, 90, 60), stroke=12)
        # termómetro
        k = eo(cl((p - pc) / 0.3))
        x0 = 120
        du.rounded_rectangle([x0 - 30, 700, x0 + 30, 1300], 30, fill=(240, 240, 250), outline=NEGRO, width=5)
        du.ellipse([x0 - 55, 1270, x0 + 55, 1380], fill=(230, 40, 40), outline=NEGRO, width=5)
        du.rounded_rectangle([x0 - 16, 1300 - 580 * k, x0 + 16, 1300], 16, fill=(230, 40, 40))
    if p > ps:
        k = aparece(p, ps)
        du.ellipse([W - 260 * k - 60, 1400 - 100 * k, W - 60, 1400 + 100 * k], fill=(255, 210, 60))
        pildora(du, W / 2 - 40, 1580, "casi como el Sol", int(60 * k), (255, 200, 40), NEGRO)
    ctx["cam"] = (1.0 + 0.5 * eo(cl(p / 0.3)), CX, CY, math.sin(t * 30) * 4, 0)
    ctx["vig"] = ((220, 60, 0), 0.5 + 0.2 * math.sin(t * 6))


def esc_otro(fr, ui, p, e, ctx):
    t = ctx["t"]
    lins = e["lin"]
    p2 = (lins[1]["ini"] - e["ini"]) / (e["fin"] - e["ini"])
    pm = tpal(e, "cuarenta", defecto=0.35)
    pa = tpal(e, "asomarse", defecto=0.7)
    fr.alpha_composite(FONDOS["esp"])
    d = ImageDraw.Draw(fr, "RGBA")
    tierra(d, t)
    # oscila: centro -> abajo -> vuelve
    if p < pa:
        q = cl(p / pa)
        y = CY + R * math.sin(q * math.pi / 2) + 40 * q
        ang = 180 - 180 * q
    else:
        q = cl((p - pa) / (1 - pa))
        y = CY + R + 40 - (R + 40) * (1 - math.cos(q * math.pi / 2))
        ang = 0
    palito_cae(fr, CX, y, t, ang, cara="confuso" if p > pa else "susto")
    du = ImageDraw.Draw(ui, "RGBA")
    if p > pm:
        cronometro(ui, 200, 560, 110, 40 * 60 * cl((p - pm) / 0.3), cl((p - pm) / 0.1), total=40 * 60)
        texto(du, (200, 720), "~40 min", int(56 * aparece(p, pm)), BLANCO, stroke=6)
    if p > pa:
        for k in range(3):
            yy = 600 + k * 60 + (t * 120) % 60
            du.polygon([(860, yy), (940, yy), (900, yy - 50)], fill=AMARILLO)
            du.polygon([(860, yy + 400), (940, yy + 400), (900, yy + 450)], fill=AMARILLO)
        texto(du, (900, 820), "ida y vuelta", 40, AMARILLO, stroke=5)
    burbuja_palito(ui, e, ctx, (CX + 150, 1500))
    ctx["cam"] = (1.0, W / 2, H / 2)


def esc_dato(fr, ui, p, e, ctx):
    t = ctx["t"]
    pe = tpal(e, "España", defecto=0.3)
    pn = tpal(e, "Zelanda", defecto=0.85)
    fr.alpha_composite(FONDOS["esp"])
    d = ImageDraw.Draw(fr, "RGBA")
    r = 420
    d.ellipse([CX - r, CY - r, CX + r, CY + r], fill=(40, 110, 200))
    for (cx, cy, rx, ry, a) in [(-80, -300, 160, 90, 0), (60, -120, 130, 200, 0), (-220, 40, 120, 160, 0), (230, 120, 90, 60, 0)]:
        d.ellipse([CX + cx - rx, CY + cy - ry, CX + cx + rx, CY + cy + ry], fill=(90, 170, 90))
    es = (CX - 40, CY - 330)
    nz = (CX + 40, CY + 330)
    du = ImageDraw.Draw(ui, "RGBA")
    if p > pe:
        k = aparece(p, pe)
        du.ellipse([es[0] - 22 * k, es[1] - 22 * k, es[0] + 22 * k, es[1] + 22 * k], fill=(230, 40, 40), outline=BLANCO, width=5)
        pildora(du, es[0], es[1] - 90, "ESPAÑA", int(56 * k), (230, 40, 40), BLANCO)
        q = cl((p - pe) / (pn - pe))
        du.line([es, (es[0] + (nz[0] - es[0]) * q, es[1] + (nz[1] - es[1]) * q)], fill=AMARILLO, width=8)
    if p > pn:
        k = aparece(p, pn)
        du.ellipse([nz[0] - 22 * k, nz[1] - 22 * k, nz[0] + 22 * k, nz[1] + 22 * k], fill=(40, 160, 80), outline=BLANCO, width=5)
        pildora(du, nz[0], nz[1] + 100, "NUEVA ZELANDA", int(56 * k), (40, 160, 80), BLANCO)
    texto(du, (W / 2, 440), "¿DÓNDE SALES?", int(110 * aparece(p, 0.02)), AMARILLO, stroke=11)
    ctx["cam"] = (1.0, W / 2, H / 2)


ESC = {"gancho": esc_gancho, "cae": esc_cae, "calor": esc_calor, "otro": esc_otro, "dato": esc_dato,
       "cierre": ep.cierre_pregunta("¿Y TÚ,", "SALTARÍAS?")}
INTENSIDAD = {"gancho": 0.8, "cae": 1.0, "calor": 0.95, "otro": 0.5, "dato": 0.4, "cierre": 0.4}
EFECTOS = [
    ("gancho", None, 0.0, "boom", 1.2),
    ("gancho", "agujero", 0, "viento", 1.0), ("cae", None, 0.0, "viento", 1.2), ("cae", None, 0.4, "viento", 1.2),
    ("cae", "veinticinco", 0, "boom", 1.2), ("calor", "cinco", 0, "boom", 1.2), ("calor", "Sol", 0, "ding", 0.8),
    ("otro", "cuarenta", 0, "ding", 0.8), ("otro", "caer", 0, "viento", 0.9),
    ("dato", "España", 0, "pop", 1.0), ("dato", "Zelanda", 0, "ding", 1.0),
    ("cierre", "comentarios", 0, "ding", 1.0),
]

if __name__ == "__main__":
    ep.run("agujero", ESCENAS, ESC, INTENSIDAD, EFECTOS, preparar=preparar, portada=3.4)
