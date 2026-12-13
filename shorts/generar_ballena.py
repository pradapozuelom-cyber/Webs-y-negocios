#!/usr/bin/env python3
"""Short: ¿Qué pasa si te traga una ballena? (con Palito).

Uso:
    python3 shorts/generar_ballena.py            # vídeo completo
    python3 shorts/generar_ballena.py 1.0 5.5    # fotogramas de prueba
"""
import asyncio
import math
import os
import random
import subprocess
import sys
import wave
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(Path(__file__).parent))
import generar_short as gs  # noqa: E402
import generar_cielo as gc  # noqa: E402
from generar_cielo import AMARILLO, BLANCO, BLACK, XBOLD, F, cabecera, cl, eb, eo, pildora, subtitulo, texto  # noqa: E402
import generar_stickman as st  # noqa: E402
from generar_stickman import W, H, FPS, SR, SALIDA, NEGRO, camara, sello, stick, tpal, vineta  # noqa: E402
from generar_palito2 import VOZ_N, VOZ_P, burbuja_palito  # noqa: E402
from generar_rayo import tachar  # noqa: E402

ESCENAS = [
    {"tipo": "gancho", "peligro": 9, "lineas": [("N", "Palito está buceando… y una ballena de treinta toneladas se lo acaba de meter en la boca.")]},
    {"tipo": "dentro", "peligro": 7, "lineas": [("P", "¿Hola? ¿Hay alguien?"),
                                                ("N", "Oscuridad total. Pero esta es una ballena jorobada, y tiene un problema: su garganta es demasiado estrecha. Solo traga peces pequeños. A Palito, no puede.")]},
    {"tipo": "escupe", "peligro": 4, "lineas": [("N", "Así que hace lo único que puede hacer: escupirlo."),
                                                ("P", "¡Aaaaah!")]},
    {"tipo": "real", "peligro": 3, "lineas": [("N", "Y no es inventado: en dos mil veintiuno le pasó a un buzo en Estados Unidos. Estuvo unos treinta segundos dentro… y salió solo con moratones.")]},
    {"tipo": "cachalote", "peligro": 10, "lineas": [("N", "La que sí podría tragarte entero es el cachalote. Y ahí dentro no hay aire. Mejor, de lejos.")]},
    {"tipo": "cierre", "peligro": 0, "lineas": [("N", "¿Y tú, qué harías dentro de la ballena? Te leo en comentarios. Esto es lo último… y ya.")]},
]

FONDOS = {}
PIEL = (62, 78, 106)
PIEL_OSC = (44, 56, 80)
VIENTRE = (214, 220, 230)


# ------------------------------------------------------------------ fondos
def fondo_mar():
    img = st.grad((40, 150, 210), (8, 40, 90))
    capa = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(capa, "RGBA")
    for i in range(6):
        x = 80 + i * 190
        d.polygon([(x, 0), (x + 90, 0), (x + 260, H), (x + 120, H)], fill=(255, 255, 255, 22))
    img.alpha_composite(capa.filter(ImageFilter.GaussianBlur(20)))
    d = ImageDraw.Draw(img, "RGBA")
    rnd = random.Random(7)
    for _ in range(8):
        x = rnd.uniform(0, W)
        d.polygon([(x - 120, H), (x - 40, 1600), (x + 30, 1660), (x + 140, H)], fill=(20, 60, 80))
    for x in range(0, W, 70):
        h = rnd.uniform(60, 220)
        d.line([(x, H), (x + 20 * math.sin(x), H - h)], fill=(40, 120, 70), width=14)
    return img


def fondo_superficie():
    img = st.grad((120, 200, 255), (210, 240, 255))
    d = ImageDraw.Draw(img, "RGBA")
    d.ellipse([760, 180, 940, 360], fill=(255, 240, 160))
    d.rectangle([0, 1150, W, H], fill=(25, 110, 180))
    for y in range(1170, H, 60):
        for x in range(-40, W, 140):
            d.arc([x + (y % 120), y, x + 100 + (y % 120), y + 30], 200, 340, fill=(140, 200, 240), width=5)
    return img


def burbujas(d, t, n=26, seed=1, x0=0, x1=W):
    rnd = random.Random(seed)
    for i in range(n):
        x = rnd.uniform(x0, x1) + math.sin(t * 2 + i) * 12
        y = (rnd.uniform(0, H) - t * rnd.uniform(120, 260)) % H
        r = rnd.uniform(5, 16)
        d.ellipse([x - r, y - r, x + r, y + r], outline=(220, 240, 255, 170), width=3)


# ------------------------------------------------------------------ ballena jorobada (mira a la izquierda)
def jorobada_atras(d, hx, hy, s, abre):
    """Cuerpo e interior de la boca. Dibujar a Palito después y luego jorobada_delante."""
    a = math.radians(3 + 24 * abre)
    L = 560 * s
    U = (hx - L * math.cos(a), hy - L * math.sin(a))
    Lw = (hx - L * math.cos(a), hy + L * math.sin(a))
    d.ellipse([hx - 60 * s, hy - 300 * s, hx + 1500 * s, hy + 300 * s], fill=PIEL)
    d.polygon([(hx + 900 * s, hy + 100 * s), (hx + 1100 * s, hy + 600 * s), (hx + 1250 * s, hy + 560 * s), (hx + 1050 * s, hy + 60 * s)], fill=VIENTRE)
    d.polygon([(hx + 10 * s, hy), U, Lw], fill=(60, 14, 30))
    d.polygon([(hx, hy + 6 * s), (Lw[0] + 30 * s, Lw[1] - 10 * s), (Lw[0] + 120 * s, Lw[1] - 60 * s * abre - 8 * s)], fill=(190, 70, 90))
    return U, Lw


def jorobada_delante(d, hx, hy, s, abre, U, Lw, t):
    # mandíbula superior con barbas
    d.polygon([U, (hx + 30 * s, hy - 8 * s), (hx + 420 * s, hy - 120 * s), (hx + 360 * s, hy - 300 * s), (U[0] + 160 * s, U[1] - 170 * s), (U[0] - 10 * s, U[1] - 40 * s)], fill=PIEL_OSC)
    for i in range(14):
        f = 0.12 + i * 0.06
        x = U[0] + (hx - U[0]) * f
        y = U[1] + (hy - U[1]) * f
        d.line([(x, y), (x + 6 * s, y + 46 * s * abre + 6 * s)], fill=(30, 30, 30), width=max(2, int(6 * s)))
    for i in range(6):
        x = U[0] + 60 * s + i * 70 * s
        y = U[1] - 80 * s + i * 8 * s
        d.ellipse([x - 12 * s, y - 12 * s, x + 12 * s, y + 12 * s], fill=(80, 96, 128))
    # mandíbula inferior con pliegues blancos
    d.polygon([Lw, (hx + 30 * s, hy + 8 * s), (hx + 500 * s, hy + 150 * s), (hx + 380 * s, hy + 300 * s), (Lw[0] + 120 * s, Lw[1] + 120 * s)], fill=VIENTRE)
    for i in range(5):
        k = 0.2 + i * 0.15
        d.line([(Lw[0] + 60 * s + 400 * s * k, Lw[1] + 30 * s + 60 * s * k), (hx + 450 * s, hy + 150 * s + 20 * i * s)], fill=(160, 170, 185), width=max(2, int(5 * s)))
    # ojo
    ex, ey = hx + 120 * s, hy - 40 * s
    d.ellipse([ex - 18 * s, ey - 18 * s, ex + 18 * s, ey + 18 * s], fill=(20, 20, 30))
    d.ellipse([ex - 6 * s, ey - 12 * s, ex + 4 * s, ey - 2 * s], fill=BLANCO)
    # aleta pectoral
    fa = math.sin(t * 2) * 10
    d.polygon([(hx + 400 * s, hy + 180 * s), (hx + 180 * s, hy + 560 * s + fa), (hx + 260 * s, hy + 600 * s + fa), (hx + 520 * s, hy + 230 * s)], fill=VIENTRE)


def cachalote(d, x, y, s, abre, t):
    """Cachalote mirando a la izquierda: cabeza cuadrada, mandíbula fina con dientes."""
    d.rounded_rectangle([x, y - 260 * s, x + 900 * s, y + 160 * s], 150 * s, fill=(70, 66, 72))
    d.ellipse([x + 500 * s, y - 240 * s, x + 1700 * s, y + 220 * s], fill=(70, 66, 72))
    a = math.radians(4 + 30 * abre)
    hx, hy = x + 520 * s, y + 150 * s
    tip = (hx - 520 * s * math.cos(a), hy + 520 * s * math.sin(a))
    d.polygon([(hx, hy), (x + 40 * s, y + 140 * s), tip], fill=(30, 10, 20))
    d.line([(hx, hy), tip], fill=(210, 205, 210), width=int(34 * s))
    for i in range(9):
        f = 0.1 + i * 0.1
        px, py = hx + (tip[0] - hx) * f, hy + (tip[1] - hy) * f
        d.polygon([(px - 10 * s, py - 12 * s), (px + 10 * s, py - 12 * s), (px, py - 44 * s)], fill=BLANCO)
    d.ellipse([x + 640 * s, y + 30 * s, x + 670 * s, y + 60 * s], fill=(10, 10, 14))
    for i in range(10):
        d.line([(x + 120 * s + i * 70 * s, y - 230 * s), (x + 150 * s + i * 70 * s, y - 150 * s)], fill=(90, 86, 92), width=int(5 * s))


# ------------------------------------------------------------------ HUD de peligro (marca de la serie)
def medidor(ui, nivel, t):
    if nivel <= 0.05:
        return
    d = ImageDraw.Draw(ui, "RGBA")
    x0, y0, w = W - 380, 220, 320
    d.rounded_rectangle([x0 - 16, y0 - 14, x0 + w + 16, y0 + 92], 24, fill=(10, 12, 28, 210))
    d.text((x0, y0 + 2), "PELIGRO", font=F(BLACK, 30), fill=BLANCO)
    d.text((x0 + w, y0 + 2), f"{int(round(nivel))}/10", font=F(BLACK, 30), fill=AMARILLO, anchor="ra")
    for i in range(10):
        bx = x0 + i * (w / 10)
        on = i < nivel
        col = (60, 200, 100) if i < 4 else (255, 200, 40) if i < 7 else (240, 50, 50)
        if on and nivel >= 9 and math.sin(t * 14) > 0:
            col = (255, 120, 120)
        d.rounded_rectangle([bx + 3, y0 + 48, bx + w / 10 - 3, y0 + 76], 6, fill=col if on else (60, 64, 84))


# ------------------------------------------------------------------ escenas
def palito_nada(d, x, y, t, s=0.62, cara="feliz"):
    v = math.sin(t * 6)
    return stick(d, x, y, s, dict(lean=20, piernas=[(30 + 20 * v, 10), (10 - 20 * v, 10)], brazos=[(100 + 30 * v, 120), (80 - 30 * v, 100)]),
                 cara=cara, t=t, mira=1, bob=False)


def esc_gancho(fr, ui, p, e, ctx):
    t = ctx["t"]
    fr.alpha_composite(FONDOS["mar"])
    d = ImageDraw.Draw(fr, "RGBA")
    pb = tpal(e, "boca", defecto=0.85)
    k = eo(cl(p / max(pb - 0.05, 0.2)))
    hx = 1500 - 880 * k
    hy = 1050
    abre = 1.0 if p < pb else max(0.0, 1 - (p - pb) / 0.08)
    U, Lw = jorobada_atras(d, hx, hy, 1.0, abre)
    pts = palito_nada(d, 380, 1180 + math.sin(t * 3) * 20, t, cara="feliz" if p < 0.45 else "susto")
    jorobada_delante(d, hx, hy, 1.0, abre, U, Lw, t)
    burbujas(d, t)
    du = ImageDraw.Draw(ui, "RGBA")
    if p > 0.3 and p < pb:
        texto(du, (W / 2, 440), "¡DETRÁS!", int(150 * max(eb(cl((p - 0.3) / 0.08)), .05)), (255, 70, 50), stroke=13)
    if p >= pb:
        sello(ui, "¡TRAGADO!", cl((p - pb) / 0.08), y=440, col=(220, 30, 40), size=140)
        ctx["cam"] = (1.0, W / 2, H / 2, math.sin(t * 60) * 16, math.cos(t * 47) * 12)
    else:
        ctx["cam"] = (1.0 + 0.1 * k, W / 2, 1100)
    pt = tpal(e, "treinta", defecto=0.5)
    if pt < p < pb:
        pildora(du, W / 2, 600, "30 TONELADAS", int(60 * max(eb(cl((p - pt) / 0.08)), .05)), BLANCO, NEGRO)
    ctx["vig"] = ((0, 0, 30), 0.6)


def esc_dentro(fr, ui, p, e, ctx):
    t = ctx["t"]
    lins = e["lin"]
    p2 = (lins[1]["ini"] - e["ini"]) / (e["fin"] - e["ini"])
    pg = tpal(e, "garganta", defecto=0.5)
    pp = tpal(e, "peces", defecto=0.75)
    pn = tpal(e, "puede", defecto=0.92)
    fr.alpha_composite(st.grad((40, 8, 18), (90, 20, 40)))
    d = ImageDraw.Draw(fr, "RGBA")
    for i in range(22):
        x = -20 + i * 52
        d.rectangle([x, 0, x + 34, 340 + 40 * math.sin(i * 1.7)], fill=(30, 26, 26))
    d.ellipse([-300, 1300, W + 300, 2300], fill=(200, 80, 100))
    d.ellipse([-200, 1340, W + 200, 2100], fill=(215, 95, 115))
    gx, gy = 840, 1180
    luz = 0.4 + 0.6 * cl(p / 0.15)
    d.ellipse([gx - 60, gy - 40, gx + 60, gy + 40], fill=(20, 4, 10))
    pts = stick(d, 380, 1460, 0.85, dict(lean=0, piernas=[(10, 0), (-10, 0)], brazos=[(90, 100), (40, 60)] if p < p2 else [(60, 90), (-60, -90)]),
                cara="susto" if p < pg else "confuso", t=t, mira=1)
    oscuro = Image.new("RGBA", (W, H), (0, 0, 0, int(200 * (1 - luz))))
    fr.alpha_composite(oscuro)
    du = ImageDraw.Draw(ui, "RGBA")
    if p > p2:
        pildora(du, W / 2, 420, "BALLENA JOROBADA", int(60 * max(eb(cl((p - p2) / 0.08)), .05)), BLANCO, NEGRO)
    if p > pg:
        k = eb(cl((p - pg) / 0.1))
        du.ellipse([gx - 80, gy - 60, gx + 80, gy + 60], outline=AMARILLO, width=8)
        du.line([(gx - 70, gy - 90), (gx + 70, gy - 90)], fill=AMARILLO, width=6)
        texto(du, (gx, gy - 150), "GARGANTA", int(50 * max(k, .05)), AMARILLO, stroke=6)
        sh = pts["neck"]
        du.line([(sh[0] - 110, sh[1] + 10), (sh[0] + 110, sh[1] + 10)], fill=(120, 220, 255), width=6)
        texto(du, (sh[0], sh[1] - 60 + 200), "tus hombros", 44, (120, 220, 255), stroke=5)
        texto(du, (W / 2, 560), "DEMASIADO ESTRECHA", int(80 * max(k, .05)), (255, 90, 90), stroke=9)
    if p > pp:
        k = eb(cl((p - pp) / 0.08))
        rnd = random.Random(3)
        for i in range(5):
            fx, fy = gx - 260 + i * 40 + math.sin(t * 6 + i) * 10, gy + 80 + rnd.uniform(-30, 30) - (t * 140 % 120)
            du.ellipse([fx - 22 * k, fy - 10 * k, fx + 22 * k, fy + 10 * k], fill=(255, 190, 60))
    if p > pn:
        sello(ui, "NO PUEDE TRAGARLO", cl((p - pn) / 0.06), y=700, col=(40, 160, 80), size=66)
    burbuja_palito(ui, e, ctx, (pts["cabeza"][0] + 40, pts["cabeza"][1] - 20))
    ctx["cam"] = (1.0 + 0.12 * p, 600, 1250, math.sin(t * 1.3) * 6, math.cos(t * 1.1) * 6)


def esc_escupe(fr, ui, p, e, ctx):
    t = ctx["t"]
    fr.alpha_composite(FONDOS["sup"])
    d = ImageDraw.Draw(fr, "RGBA")
    k = eo(cl(p / 0.3))
    hx, hy = 430, 1500 - 380 * k
    abre = cl((p - 0.25) / 0.1)
    U, Lw = jorobada_atras(d, hx, hy, 0.95, abre)
    jorobada_delante(d, hx, hy, 0.95, abre, U, Lw, t)
    d.rectangle([0, 1250, W, H], fill=(25, 110, 180, 200))
    rnd = random.Random(int(t * 10))
    for _ in range(int(30 * k)):
        x = hx + rnd.uniform(-300, 500)
        y = 1250 - rnd.uniform(0, 400) * k
        d.ellipse([x - 14, y - 14, x + 14, y + 14], fill=(200, 235, 255))
    du = ImageDraw.Draw(ui, "RGBA")
    if p > 0.3:
        q = cl((p - 0.3) / 0.5)
        x = 200 + 640 * q
        y = 1000 - 760 * q + 900 * q * q
        st.stick_rotado(fr, x, y, q * 900, pose=dict(lean=0, piernas=[(30, 20), (-30, 20)], brazos=[(150, 170), (-150, -170)]), cara="susto", t=t, s=0.6)
        texto(du, (W / 2, 420), "¡PFFFFT!", int(160 * max(eb(cl((p - 0.3) / 0.08)), .05)), BLANCO, stroke=14)
    ctx["cam"] = (1.0, W / 2, H / 2, math.sin(t * 50) * 8 * cl((p - 0.25) / 0.05) * (1 - cl((p - 0.5) / 0.1)), 0)


def esc_real(fr, ui, p, e, ctx):
    t = ctx["t"]
    fr.alpha_composite(st.grad((30, 34, 60), (12, 14, 30)))
    pa = tpal(e, "treinta", defecto=0.55)
    pm = tpal(e, "moratones", defecto=0.9)
    k = eb(cl(p / 0.12))
    img = Image.new("RGBA", (900, 1060), (0, 0, 0, 0))
    d = ImageDraw.Draw(img, "RGBA")
    d.rectangle([0, 0, 900, 1060], fill=(244, 238, 222))
    d.text((450, 70), "EL DIARIO DEL MAR", font=F(BLACK, 62), fill=(30, 30, 30), anchor="mm")
    d.line([(40, 120), (860, 120)], fill=(30, 30, 30), width=5)
    d.text((450, 200), "UN BUZO, ESCUPIDO", font=F(BLACK, 70), fill=(30, 30, 30), anchor="mm")
    d.text((450, 280), "POR UNA BALLENA", font=F(BLACK, 70), fill=(30, 30, 30), anchor="mm")
    d.text((450, 350), "Cabo Cod (EE. UU.) · junio de 2021", font=F(XBOLD, 36), fill=(90, 80, 70), anchor="mm")
    d.rectangle([60, 400, 840, 860], fill=(60, 130, 190))
    U, Lw = jorobada_atras(d, 380, 700, 0.5, 0.8)
    stick(d, 260, 760, 0.3, dict(lean=20, piernas=[(30, 10), (10, 10)], brazos=[(100, 120), (80, 100)]), cara="susto", t=t, mira=1, bob=False)
    jorobada_delante(d, 380, 700, 0.5, 0.8, U, Lw, t)
    for i in range(4):
        d.line([(60, 900 + i * 40), (840 - (i == 3) * 300, 900 + i * 40)], fill=(150, 140, 125), width=10)
    s = max(k, 0.05) * 0.95
    img = img.resize((int(900 * s), int(1060 * s))).rotate(-3, resample=3, expand=True)
    fr.alpha_composite(img, (int(W / 2 - img.width / 2), int(1090 - img.height / 2)))
    sello(ui, "CASO REAL", cl((p - 0.15) / 0.08), y=420, col=(220, 30, 40), size=96)
    du = ImageDraw.Draw(ui, "RGBA")
    if p > pa:
        pildora(du, W / 2, 1600 - 40, "~30 segundos dentro", int(56 * max(eb(cl((p - pa) / 0.08)), .05)), AMARILLO, NEGRO)
    if p > pm:
        pildora(du, W / 2, 1480, "salió solo con moratones", int(50 * max(eb(cl((p - pm) / 0.08)), .05)), (40, 160, 80), BLANCO)
    ctx["cam"] = (1.0 + 0.06 * p, W / 2, 1000)


def esc_cachalote(fr, ui, p, e, ctx):
    t = ctx["t"]
    fr.alpha_composite(st.grad((6, 26, 60), (2, 6, 18)))
    d = ImageDraw.Draw(fr, "RGBA")
    burbujas(d, t, 14, 5)
    k = eo(cl(p / 0.35))
    pa = tpal(e, "aire", defecto=0.7)
    cachalote(d, 1200 - 1000 * k, 1100, 0.9, 0.5 + 0.5 * math.sin(t * 2) ** 2, t)
    palito_nada(d, 220 + math.sin(t * 8) * 30, 1250, t, s=0.5, cara="susto")
    du = ImageDraw.Draw(ui, "RGBA")
    texto(du, (W / 2, 400), "CACHALOTE", int(130 * max(eb(cl(p / 0.1)), .05)), (255, 90, 90), stroke=12)
    pildora(du, W / 2, 540, "este SÍ podría tragarte", int(56 * max(eb(cl((p - 0.12) / 0.08)), .05)), BLANCO, NEGRO)
    if p > pa:
        sello(ui, "DENTRO: SIN AIRE", cl((p - pa) / 0.08), y=1560, col=(220, 30, 40), size=84)
    ctx["vig"] = ((200, 0, 20), 0.5 + 0.3 * (math.sin(t * 8) > 0))
    ctx["cam"] = (1.0, W / 2, H / 2, math.sin(t * 30) * 4, 0)


def esc_cierre(fr, ui, p, e, ctx):
    t = ctx["t"]
    pc = tpal(e, "comentarios", defecto=0.5)
    pf = tpal(e, "esto", defecto=0.7)
    fr.alpha_composite(st.grad((10, 14, 40), (30, 20, 70)))
    d = ImageDraw.Draw(fr, "RGBA")
    du = ImageDraw.Draw(ui, "RGBA")
    if p < pf:
        k = eb(cl(p / 0.1))
        stick(d, W / 2, 1400, 0.75, dict(lean=0, piernas=[(10, 0), (-10, 0)], brazos=[(150, 120), (-30, -60)]), cara="confuso", t=t)
        texto(du, (W / 2, 420), "¿Y TÚ, QUÉ", int(130 * max(k, .05)), AMARILLO, stroke=12)
        texto(du, (W / 2, 560), "HARÍAS?", int(130 * max(k, .05)), AMARILLO, stroke=12)
        if p > pc:
            k2 = eb(cl((p - pc) / 0.1))
            du.rounded_rectangle([W / 2 - 300, 680, W / 2 + 300, 790], 55, fill=(255, 255, 255, int(240 * k2)))
            du.polygon([(W / 2 - 200, 785), (W / 2 - 240, 840), (W / 2 - 150, 785)], fill=(255, 255, 255, int(240 * k2)))
            du.text((W / 2, 735), "Te leo en comentarios 💬".replace("💬", ""), font=F(BLACK, 46), fill=(20, 24, 40), anchor="mm")
    else:
        k = eb(cl((p - pf) / 0.1))
        stick(d, W / 2, 1560, 0.6, dict(lean=0, piernas=[(12, 0), (-12, 0)], brazos=[(160, 175), (160, 175)]), cara="feliz", t=t)
        texto(du, (W / 2, 420), "SÍGUEME", int(150 * max(k, .05)), AMARILLO, stroke=13)
        texto(du, (W / 2, 560), "más aventuras de Palito", int(60 * max(k, .05)), BLANCO, stroke=7)
        gs.rayo(du, W / 2 - 60, 650, 170, AMARILLO)
        texto(du, (W / 2, 900), "LO ÚLTIMO Y YA", int(90 * max(k, .05)), BLANCO, stroke=9)
    ctx["cam"] = (1.0, W / 2, H / 2)


ESC = {"gancho": esc_gancho, "dentro": esc_dentro, "escupe": esc_escupe, "real": esc_real, "cachalote": esc_cachalote, "cierre": esc_cierre}
st.INTENSIDAD.update({"gancho": 1.0, "dentro": 0.5, "escupe": 0.9, "real": 0.4, "cachalote": 0.85, "cierre": 0.4})


def main(solo_frames=None):
    gc.ETIQUETA[0], gc.ETIQUETA[1] = "CIENCIA", (0, 200, 170)
    FONDOS["mar"] = fondo_mar()
    FONDOS["sup"] = fondo_superficie()
    segs, pcms, t = [], [], 0.0
    for e in ESCENAS:
        ini = t
        lin, pal_all, pal_n, trozos = [], [], [], []
        for quien, txt in e["lineas"]:
            voz = VOZ_N if quien == "N" else VOZ_P
            mp3, pal = asyncio.run(gs._tts(txt, *voz))
            pcm = gs.mp3_a_pcm(mp3)
            nz = np.nonzero(np.abs(pcm) > 0.01)[0]
            pcm = pcm[: nz[-1] + int(0.05 * SR)] if len(nz) else pcm
            dur = len(pcm) / SR + 0.15
            words = [(t + a, t + b, w) for a, b, w in pal]
            lin.append({"quien": quien, "texto": txt, "ini": t, "fin": t + dur - 0.15})
            pal_all += words
            if quien == "N":
                pal_n += words
            trozos.append(np.concatenate([pcm, np.zeros(int(dur * SR) - len(pcm), np.float32)]))
            t += dur
        segs.append({**e, "ini": ini, "fin": t, "pal": pal_all, "pal_n": pal_n, "lin": lin})
        pcms.append(np.concatenate(trozos))
        print(f"  {e['tipo']}: {t - ini:.1f}s")
    cola = 1.0
    total = t + cola
    voz = np.concatenate(pcms + [np.zeros(int(cola * SR), np.float32)])
    voz = voz / (np.abs(voz).max() + 1e-6) * 0.95
    sfx = np.zeros_like(voz)

    def poner(snd, seg_, gain=1.0):
        i0 = max(0, int(seg_ * SR))
        x = snd[: max(0, len(sfx) - i0)]
        sfx[i0:i0 + len(x)] += x * gain

    S = {s["tipo"]: s for s in segs}

    def at(tipo, palabra=None, frac=0.0):
        s = S[tipo]
        f = tpal(s, palabra, 0, frac) if palabra else frac
        return s["ini"] + f * (s["fin"] - s["ini"])

    rng = np.random.default_rng(8)
    n = len(voz)
    tt = np.arange(int(0.3 * SR)) / SR
    boom = np.sin(2 * np.pi * (40 + 60 * np.exp(-tt * 10)) * tt) * np.exp(-tt * 6)
    ding = np.sin(2 * np.pi * 1320 * tt) * np.exp(-tt * 6) * 0.3 + np.sin(2 * np.pi * 1980 * tt) * np.exp(-tt * 8) * 0.15
    tc = np.arange(int(1.6 * SR)) / SR
    canto = (np.sin(2 * np.pi * (180 + 120 * np.sin(2 * np.pi * 0.7 * tc)) * tc) * 0.35 * np.sin(np.pi * tc / tc[-1]))
    tb = np.arange(int(0.12 * SR)) / SR
    blup = np.sin(2 * np.pi * (300 + 900 * tb) * tb) * np.exp(-tb * 25) * 0.3
    ts = np.arange(int(1.2 * SR)) / SR
    splash = np.convolve(rng.standard_normal(len(ts)), np.ones(6) / 6, mode="same") * 1.4 * np.exp(-ts * 3)
    agua = np.convolve(rng.standard_normal(n), np.ones(200) / 200, mode="same") * 0.8
    agua[int(S["real"]["ini"] * SR):int(S["cachalote"]["ini"] * SR)] *= 0.2
    agua[int(S["cierre"]["ini"] * SR):] *= 0.1
    sfx += agua
    x = 0.2
    while x < S["dentro"]["ini"]:
        poner(blup, x + rng.uniform(0, 0.2), 0.8)
        x += 0.4
    poner(canto, at("gancho", frac=0.25), 1.0)
    poner(boom * 1.4, at("gancho", "boca"), 1.3)
    for s in segs[1:]:
        poner(gs.whoosh(), s["ini"] - 0.15, 0.6)
    poner(ding, at("dentro", "estrecha"), 0.8)
    poner(ding, at("dentro", "puede"), 1.0)
    poner(splash, at("escupe", frac=0.2), 1.2)
    poner(splash, at("escupe", frac=0.35), 1.0)
    poner(boom, at("real", frac=0.1), 1.0)
    poner(canto[::-1], at("cachalote", frac=0.05), 1.0)
    poner(boom, at("cachalote", "aire"), 1.0)
    poner(ding, at("cierre", "comentarios"), 1.0)
    poner(ding, at("cierre", "esto"), 1.0)
    mus = st.musica_tension(segs, n)
    env = np.convolve(np.abs(voz), np.ones(int(0.05 * SR)) / int(0.05 * SR), mode="same")
    env = np.convolve(np.clip(env / 0.05, 0, 1), np.ones(int(0.25 * SR)) / int(0.25 * SR), mode="same")
    duck = 1 - 0.7 * env
    mezcla = np.clip(voz * 1.1 + (sfx * 0.9 + mus) * duck, -1, 1)
    wav = SALIDA / "ballena.wav"
    with wave.open(str(wav), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes((mezcla * 32767).astype(np.int16).tobytes())

    niveles = [(s["ini"], s["fin"], s["peligro"]) for s in segs]

    def nivel_en(tt_):
        actual = next((n_ for a, b, n_ in niveles if a <= tt_ < b), 0)
        previo = next((niveles[i - 1][2] for i, (a, b, _) in enumerate(niveles) if a <= tt_ < b and i > 0), actual)
        ini = next((a for a, b, _ in niveles if a <= tt_ < b), 0)
        return previo + (actual - previo) * eo(cl((tt_ - ini) / 0.6))

    def render(fi):
        tt_ = fi / FPS
        s = next((x for x in segs if x["ini"] <= tt_ < x["fin"]), segs[-1])
        p = min(1.0, (tt_ - s["ini"]) / (s["fin"] - s["ini"]))
        ctx = {"t": tt_, "cam": (1.0, W / 2, H / 2), "vig": None}
        frame = Image.new("RGBA", (W, H), (0, 0, 0, 255))
        ui = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ESC[s["tipo"]](frame, ui, p, s, ctx)
        frame = camara(frame, *ctx["cam"])
        if tt_ - s["ini"] < 0.12 and s is not segs[0]:
            frame = camara(frame, 1 + 0.08 * (1 - (tt_ - s["ini"]) / 0.12), W / 2, H / 2)
        if ctx["vig"]:
            v = vineta(ctx["vig"][0], ctx["vig"][1])
            if v is not None:
                frame.alpha_composite(v)
        frame.alpha_composite(ui)
        cabecera(frame, tt_ / total)
        medidor(frame, nivel_en(tt_) if s["tipo"] != "cierre" else 0, tt_)
        subtitulo(frame, s["pal_n"], tt_)
        return frame.convert("RGB")

    if solo_frames:
        for seg_t in solo_frames:
            render(int(seg_t * FPS)).save(SALIDA / f"ball_test_{seg_t:05.1f}.png")
        wav.unlink()
        print("segmentos:", [(s["tipo"], round(s["ini"], 1), round(s["fin"], 1)) for s in segs])
        return
    mp4 = SALIDA / "ballena.mp4"
    ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                           "-r", str(FPS), "-i", "pipe:0", "-i", str(wav), "-c:v", "libx264", "-preset", "medium",
                           "-crf", "19", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-shortest",
                           "-movflags", "+faststart", str(mp4)], stdin=subprocess.PIPE)
    for fi in range(int(total * FPS)):
        ff.stdin.write(render(fi).tobytes())
    ff.stdin.close()
    ff.wait()
    wav.unlink()
    render(int(4.2 * FPS)).save(SALIDA / "ballena_portada.jpg", quality=92)
    print("Listo:", mp4)


if __name__ == "__main__":
    os.environ.setdefault("SSL_CERT_FILE", "/root/.ccr/ca-bundle.crt")
    if len(sys.argv) > 1:
        main([float(x) for x in sys.argv[1:]])
    else:
        main()
