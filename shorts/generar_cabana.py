#!/usr/bin/env python3
"""Anuncio de muestra (NO publicar sin permiso del negocio): Palito descubre La Cabaña Bocatería.

Uso:
    python3 shorts/generar_cabana.py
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
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).parent))
import generar_short as gs  # noqa: E402
from generar_cielo import AMARILLO, BLANCO, BLACK, XBOLD, F, cl, eb, eo, pildora, subtitulo, texto  # noqa: E402
from generar_stickman import (W, H, FPS, SR, SALIDA, SUELO, NEGRO, brillo, camara, grad, pose_andar, sello,  # noqa: E402
                              stick, tpal, vineta)

AZUL_NEON = (60, 170, 255)
MADERA = (120, 75, 45)

ESCENAS = [
    {"tipo": "hambre", "voz": "Palito lleva todo el día sin comer. Su barriga está a cero."},
    {"tipo": "cartel", "voz": "Hasta que ve esto… La Cabaña Bocatería, en el norte de Sevilla."},
    {"tipo": "burger", "voz": "Hamburguesa Chismosa: pollo crujiente, pan brioche y patatas."},
    {"tipo": "bocata", "voz": "Baguette Mantecaito, con lomo al whisky, jamón y patatas. Y la cazuela Cabramelizada, con queso de cabra y cebolla caramelizada."},
    {"tipo": "reparto", "voz": "¿Que no te apetece salir? Te lo llevan a casa: San Jerónimo, Pino Montano, Los Carteros, Macarena y Nuevo Torneo."},
    {"tipo": "final", "voz": "Pídelo ya en La Cabaña. O por Just Eat y Uber Eats."},
]


# ------------------------------------------------------------------ fondos
def calle():
    img = grad((40, 30, 90), (230, 110, 120))
    d = ImageDraw.Draw(img, "RGBA")
    rnd = random.Random(3)
    x = -40
    while x < W:
        w = rnd.randint(180, 280)
        h = rnd.randint(500, 900)
        col = rnd.choice([(200, 160, 130), (180, 140, 120), (215, 185, 150), (170, 130, 110)])
        top = 1400 - h
        d.rectangle([x, top, x + w, 1400], fill=col)
        for wy in range(top + 40, 1360, 90):
            for wx in range(x + 25, x + w - 40, 70):
                lit = rnd.random() < 0.45
                d.rectangle([wx, wy, wx + 40, wy + 55], fill=(255, 220, 120) if lit else (70, 60, 80))
        x += w + rnd.randint(0, 20)
    d.rectangle([0, 1400, W, 1580], fill=(170, 165, 160))
    for xx in range(0, W, 120):
        d.line([(xx, 1400), (xx, 1580)], fill=(150, 145, 140), width=3)
    d.rectangle([0, 1580, W, H], fill=(60, 60, 70))
    for xx in range(0, W, 220):
        d.rectangle([xx, 1740, xx + 120, 1755], fill=(240, 240, 240))
    return img


def neon(d, frame, cx, cy, r, k, t, parpadeo=True):
    on = k
    if parpadeo and k < 1 and math.sin(t * 40) > 0.3:
        on *= 0.3
    if on > 0.05:
        brillo(frame, cx, cy, on, col=AZUL_NEON, r=int(r * 2.2))
    col = tuple(int(c * (0.35 + 0.65 * on)) for c in AZUL_NEON)
    d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=col, width=int(r * 0.08))
    d.ellipse([cx - r * 0.82, cy - r * 0.82, cx + r * 0.82, cy + r * 0.82], outline=col, width=int(r * 0.03))
    blanco = tuple(int(200 + 55 * on) for _ in range(3))
    d.text((cx, cy - r * 0.12), "La Cabaña", font=F(BLACK, int(r * 0.42)), fill=blanco if on > 0.5 else col, anchor="mm",
           stroke_width=int(r * 0.03), stroke_fill=col)
    d.text((cx, cy + r * 0.38), "BOCATERÍA", font=F(XBOLD, int(r * 0.2)), fill=col, anchor="mm")


def local(frame, k, t):
    d = ImageDraw.Draw(frame, "RGBA")
    x0, x1, y0 = 120, 960, 640
    d.rectangle([x0, y0, x1, 1400], fill=MADERA)
    for y in range(y0, 1400, 46):
        d.line([(x0, y), (x1, y)], fill=(95, 58, 35), width=5)
    d.polygon([(x0 - 60, y0), (540, y0 - 220), (x1 + 60, y0)], fill=(90, 50, 30))
    d.rectangle([x0 + 60, 1040, 620, 1330], fill=(255, 200, 110), outline=(70, 40, 25), width=12)
    d.rectangle([700, 1050, 880, 1400], fill=(70, 40, 25))
    d.ellipse([845, 1220, 860, 1235], fill=AMARILLO)
    for tx in (280, 470):
        d.rectangle([tx - 70, 1450, tx + 70, 1465], fill=(240, 240, 240))
        d.line([(tx, 1465), (tx, 1540)], fill=(240, 240, 240), width=8)
    neon(d, frame, 540, 840, 170, k, t)


# ------------------------------------------------------------------ comida
def hamburguesa(d, cx, cy, s, k, t):
    capas = [
        ("pan_b", (225, 160, 80), 40), ("pollo", (220, 150, 50), 60), ("queso", (255, 205, 50), 18),
        ("tomate", (220, 50, 40), 22), ("lechuga", (110, 190, 70), 22), ("pan_t", (230, 165, 80), 110),
    ]
    y = cy
    n = len(capas)
    for i, (nombre, col, h) in enumerate(capas):
        ki = eo(cl(k * n - i))
        if ki <= 0:
            break
        hh = h * s
        yy = y - hh - (1 - ki) * 600
        w = 300 * s
        if nombre == "pan_b":
            d.rounded_rectangle([cx - w, yy, cx + w, yy + hh], 30 * s, fill=col, outline=NEGRO, width=int(6 * s))
        elif nombre == "pan_t":
            d.chord([cx - w - 10 * s, yy, cx + w + 10 * s, yy + hh * 2], 180, 360, fill=col, outline=NEGRO, width=int(6 * s))
            rnd = random.Random(1)
            for _ in range(14):
                sx = cx + rnd.uniform(-w * 0.7, w * 0.7)
                sy = yy + rnd.uniform(hh * 0.25, hh * 0.85)
                d.ellipse([sx - 7 * s, sy - 4 * s, sx + 7 * s, sy + 4 * s], fill=(250, 240, 210))
        elif nombre == "pollo":
            pts = [(cx - w * 1.05 + j * w * 0.15, yy + (0 if j % 2 else 12 * s)) for j in range(15)]
            pts += [(cx + w * 1.05, yy + hh), (cx - w * 1.05, yy + hh)]
            d.polygon(pts, fill=col, outline=NEGRO)
            for j in range(10):
                d.ellipse([cx - w + j * w * 0.2, yy + hh * 0.3, cx - w + j * w * 0.2 + 22 * s, yy + hh * 0.3 + 16 * s], fill=(190, 115, 30))
        elif nombre == "queso":
            d.rectangle([cx - w * 1.02, yy, cx + w * 1.02, yy + hh], fill=col)
            for j in range(5):
                gx = cx - w + j * w * 0.5
                d.polygon([(gx - 30 * s, yy + hh), (gx + 30 * s, yy + hh), (gx, yy + hh + 45 * s)], fill=col)
        elif nombre == "lechuga":
            pts = [(cx - w * 1.1 + j * w * 0.11, yy + (math.sin(j * 1.3) * 10 * s)) for j in range(21)]
            pts += [(cx + w * 1.1, yy + hh), (cx - w * 1.1, yy + hh)]
            d.polygon(pts, fill=col)
        else:
            d.rounded_rectangle([cx - w * 0.95, yy, cx + w * 0.95, yy + hh], 10 * s, fill=col)
        y -= hh
    if k >= 1:
        for i in range(3):
            f = (t * 0.7 + i / 3) % 1
            x = cx - 120 * s + i * 120 * s
            d.arc([x - 20, y - 60 - f * 120, x + 20, y - f * 120], 200, 340, fill=(255, 255, 255, int(200 * (1 - f))), width=6)


def patatas(d, cx, cy, s, n=12, sem=0):
    rnd = random.Random(sem)
    for _ in range(n):
        x = cx + rnd.uniform(-90, 90) * s
        a = rnd.uniform(-0.6, 0.6)
        d.line([(x, cy), (x + math.sin(a) * 90 * s, cy - math.cos(a) * 90 * s)], fill=(245, 200, 70), width=int(18 * s))


def baguette(d, cx, cy, s):
    w = 420 * s
    d.rounded_rectangle([cx - w, cy - 10 * s, cx + w, cy + 70 * s], 45 * s, fill=(215, 150, 70), outline=NEGRO, width=int(6 * s))
    for i in range(9):
        x = cx - w + 40 * s + i * 90 * s
        d.ellipse([x - 35 * s, cy - 40 * s, x + 45 * s, cy + 5 * s], fill=(150, 80, 45))
    for i in range(8):
        x = cx - w + 70 * s + i * 95 * s
        d.chord([x - 50 * s, cy - 75 * s, x + 50 * s, cy - 5 * s], 180, 360, fill=(200, 70, 80))
    for i in range(14):
        x = cx - w + 50 * s + i * 58 * s
        d.line([(x, cy - 20 * s), (x + 30 * s, cy - 95 * s)], fill=(245, 200, 70), width=int(14 * s))
    d.rounded_rectangle([cx - w, cy - 160 * s, cx + w, cy - 70 * s], 45 * s, fill=(225, 160, 80), outline=NEGRO, width=int(6 * s))
    for i in range(6):
        x = cx - w + 80 * s + i * 140 * s
        d.line([(x, cy - 140 * s), (x + 60 * s, cy - 100 * s)], fill=(180, 110, 50), width=int(8 * s))


def cazuela(d, cx, cy, s, t):
    d.ellipse([cx - 260 * s, cy - 80 * s, cx + 260 * s, cy + 80 * s], fill=(150, 90, 50), outline=NEGRO, width=int(6 * s))
    d.chord([cx - 260 * s, cy - 160 * s, cx + 260 * s, cy + 200 * s], 0, 180, fill=(150, 90, 50), outline=NEGRO, width=int(6 * s))
    d.ellipse([cx - 230 * s, cy - 65 * s, cx + 230 * s, cy + 55 * s], fill=(245, 205, 90))
    rnd = random.Random(4)
    for _ in range(18):
        x, y = cx + rnd.uniform(-190, 190) * s, cy + rnd.uniform(-40, 30) * s
        d.line([(x, y), (x + 40 * s, y - 10 * s)], fill=(230, 180, 60), width=int(12 * s))
    for x, y in [(-120, -10), (20, -30), (130, 10), (-30, 25)]:
        d.ellipse([cx + (x - 45) * s, cy + (y - 25) * s, cx + (x + 45) * s, cy + (y + 25) * s], fill=(250, 248, 235), outline=(210, 205, 190))
    for x, y in [(-60, 0), (70, -15), (170, -25), (-170, 15)]:
        d.ellipse([cx + (x - 35) * s, cy + (y - 15) * s, cx + (x + 35) * s, cy + (y + 18) * s], fill=(140, 80, 30))
    for i in range(3):
        f = (t * 0.7 + i / 3) % 1
        x = cx - 120 * s + i * 120 * s
        d.arc([x - 20, cy - 140 * s - f * 140, x + 20, cy - 80 * s - f * 140], 200, 340, fill=(255, 255, 255, int(200 * (1 - f))), width=6)


def barriga_bar(ui, v, t, k=1.0):
    d = ImageDraw.Draw(ui, "RGBA")
    x0 = 60 - (1 - k) * 700
    d.rounded_rectangle([x0, 130, x0 + 600, 200], 35, fill=(10, 10, 20, 210), outline=BLANCO, width=3)
    d.text((x0 + 25, 165), "BARRIGA", font=F(BLACK, 34), fill=BLANCO, anchor="lm")
    bx = x0 + 210
    d.rounded_rectangle([bx, 148, bx + 360, 182], 17, fill=(60, 60, 70))
    col = (110, 210, 80) if v > 0.3 else ((255, 40, 40) if math.sin(t * 14) > 0 else (150, 30, 30))
    if v > 0.02:
        d.rounded_rectangle([bx, 148, bx + 360 * v, 182], 17, fill=col)
    d.text((bx + 180, 165), f"{int(v * 100)}%", font=F(BLACK, 26), fill=BLANCO, anchor="mm")


def nombre_plato(ui, titulo, sub, k, y=430, col=AMARILLO):
    if k <= 0:
        return
    d = ImageDraw.Draw(ui, "RGBA")
    texto(d, (W / 2, y), titulo, int(96 * max(k, .05)), col, stroke=9)
    if sub:
        pildora(d, W / 2, y + 115, sub, int(40 * max(k, .05)), (10, 10, 25), BLANCO)


# ------------------------------------------------------------------ escenas
FONDOS = {}


def esc_hambre(fr, ui, p, e, ctx):
    t = ctx["t"]
    fr.alpha_composite(FONDOS["calle"])
    d = ImageDraw.Draw(fr, "RGBA")
    x = 140 + 300 * cl(p / 0.6)
    stick(d, x, SUELO, 1.0, pose_andar(t * 5, amp=18) if p < 0.6 else dict(lean=14, piernas=[(8, 0), (-8, 0)], brazos=[(40, -40), (30, -50)]),
          cara="frio", t=t, sombrero="pelo")
    du = ImageDraw.Draw(ui, "RGBA")
    if 0.3 < p:
        texto(du, (x + 160 + math.sin(t * 30) * 8, 1050), "GRRRR", 76, AMARILLO, stroke=7)
    barriga_bar(ui, 0.02, t)
    ctx["cam"] = (1 + 0.3 * eo(cl((p - 0.5) / 0.5)), x + 100, 1150)


def esc_cartel(fr, ui, p, e, ctx):
    t = ctx["t"]
    fr.alpha_composite(FONDOS["calle"])
    fr.alpha_composite(Image.new("RGBA", (W, H), (0, 0, 30, 90)))
    pv = tpal(e, "cabana", defecto=0.4)
    k = cl((p - pv + 0.08) / 0.12)
    local(fr, k, t)
    d = ImageDraw.Draw(fr, "RGBA")
    stick(d, 990, SUELO + 20, 0.75, dict(lean=-4, piernas=[(8, 0), (-8, 0)], brazos=[(150, 170), (-18, -18)]),
          cara="susto" if k > 0.5 else "frio", t=t, sombrero="pelo", mira=-1)
    du = ImageDraw.Draw(ui, "RGBA")
    if k > 0.9:
        pildora(du, W / 2, 1640 - 120, "Pino Montano · Sevilla", 46, AZUL_NEON, (5, 10, 30))
    barriga_bar(ui, 0.02, t)
    ctx["cam"] = (1.5 - 0.5 * eo(cl((p - pv) / 0.25)) if p > pv - 0.1 else 1.5, 540, 880)


def esc_burger(fr, ui, p, e, ctx):
    t = ctx["t"]
    fr.alpha_composite(grad((25, 30, 70), (10, 10, 25)))
    brillo(fr, 640, 1150, 0.7, col=(255, 170, 60), r=600)
    d = ImageDraw.Draw(fr, "RGBA")
    hamburguesa(d, 620, 1450, 1.25, cl(p / 0.55), t)
    stick(d, 150, SUELO + 60, 0.75, dict(lean=10, piernas=[(8, 0), (-8, 0)], brazos=[(140, 160), (130, 150)]),
          cara="susto", t=t, sombrero="pelo")
    if p > 0.5:
        f = (t * 1.3) % 1
        d.ellipse([205, 1020 + f * 140, 225, 1050 + f * 140], fill=(150, 210, 255, int(255 * (1 - f))))
    nombre_plato(ui, "HAMBURGUESA", None, eb(cl((p - 0.05) / 0.12)), y=400)
    nombre_plato(ui, "CHISMOSA", "pollo crujiente · pan brioche · patatas", eb(cl((p - 0.12) / 0.12)), y=510)
    barriga_bar(ui, 0.02 + 0.3 * cl(p / 0.9), t)
    ctx["cam"] = (1.0 + 0.15 * math.sin(p * math.pi), 640, 1200)


def esc_bocata(fr, ui, p, e, ctx):
    t = ctx["t"]
    fr.alpha_composite(grad((70, 25, 30), (15, 8, 10)))
    pc = tpal(e, "cazuela", defecto=0.5)
    d = ImageDraw.Draw(fr, "RGBA")
    if p < pc:
        brillo(fr, 540, 1150, 0.7, col=(255, 170, 60), r=600)
        d = ImageDraw.Draw(fr, "RGBA")
        k = eo(cl(p / 0.15))
        baguette(d, W / 2 + (1 - k) * 1300, 1200, 1.0)
        nombre_plato(ui, "BAGUETTE", None, eb(cl((p - 0.03) / 0.1)), y=400)
        nombre_plato(ui, "MANTECAITO", "lomo al whisky · jamón · patatas", eb(cl((p - 0.08) / 0.1)), y=510)
    else:
        brillo(fr, 540, 1200, 0.7, col=(255, 170, 60), r=600)
        d = ImageDraw.Draw(fr, "RGBA")
        k = eb(cl((p - pc) / 0.12))
        cazuela(d, W / 2, 1250 + (1 - k) * 700, 1.25, t)
        nombre_plato(ui, "CAZUELA", None, eb(cl((p - pc) / 0.1)), y=400)
        nombre_plato(ui, "CABRAMELIZADA", "queso de cabra · cebolla caramelizada", eb(cl((p - pc - 0.04) / 0.1)), y=510)
    barriga_bar(ui, 0.32 + 0.4 * cl(p), t)
    ctx["cam"] = (1.05, W / 2, 1150)


def moto(d, x, y, t):
    for wx in (x - 150, x + 150):
        d.ellipse([wx - 60, y - 60, wx + 60, y + 60], fill=NEGRO)
        d.ellipse([wx - 25, y - 25, wx + 25, y + 25], fill=(160, 160, 170))
        a = t * 25
        d.line([(wx + math.cos(a) * 55, y + math.sin(a) * 55), (wx - math.cos(a) * 55, y - math.sin(a) * 55)], fill=(90, 90, 90), width=5)
    d.polygon([(x - 200, y - 40), (x + 60, y - 40), (x + 120, y - 160), (x + 170, y - 160), (x + 200, y - 30), (x + 150, y + 5), (x - 200, y + 5)],
              fill=(230, 40, 50), outline=NEGRO)
    d.rounded_rectangle([x - 230, y - 230, x - 70, y - 60], 16, fill=AZUL_NEON, outline=NEGRO, width=5)
    d.text((x - 150, y - 145), "LA\nCABAÑA", font=F(BLACK, 30), fill=BLANCO, anchor="mm", align="center")
    d.line([(x + 145, y - 160), (x + 120, y - 250), (x + 70, y - 260)], fill=NEGRO, width=12)


def esc_reparto(fr, ui, p, e, ctx):
    t = ctx["t"]
    off = int((t * 900) % W)
    fr.alpha_composite(FONDOS["calle"], (off, 0))
    fr.alpha_composite(FONDOS["calle"], (off - W, 0))
    d = ImageDraw.Draw(fr, "RGBA")
    rnd = random.Random(int(t * 10))
    for _ in range(10):
        y = rnd.uniform(1450, 1700)
        x = rnd.uniform(0, W)
        d.line([(x, y), (x + 200, y)], fill=(255, 255, 255, 110), width=4)
    mx, my = 560, 1640 + math.sin(t * 20) * 4
    moto(d, mx, my, t)
    stick(d, mx - 10, my + 30, 1.0, dict(lean=14, piernas=[(75, 70), (65, 65)], brazos=[(85, 95), (80, 90)]),
          cara="feliz", t=t, sombrero="pelo", bob=False)
    barrios = ["SAN JERÓNIMO", "PINO MONTANO", "LOS CARTEROS", "MACARENA", "NUEVO TORNEO"]
    claves = ["jeronimo", "pino", "carteros", "macarena", "nuevo"]
    tiempos = [tpal(e, c, defecto=0.3 + i * 0.12) for i, c in enumerate(claves)]
    du = ImageDraw.Draw(ui, "RGBA")
    texto(du, (W / 2, 330), "TE LO LLEVAN", 92, BLANCO, stroke=9)
    texto(du, (W / 2, 430), "A CASA", 110, AMARILLO, stroke=10)
    for i, (b, ti) in enumerate(zip(barrios, tiempos)):
        if p > ti:
            k = eb(cl((p - ti) / 0.06))
            x = 290 if i % 2 == 0 else 790
            y = 600 + (i // 2) * 120 if i < 4 else 840
            if i == 4:
                x = W / 2
            pildora(du, x, y, "✓ " + b if False else b, int(46 * max(k, .05)), (110, 210, 80), NEGRO)
    barriga_bar(ui, 0.75, t)
    ctx["cam"] = (1.0, W / 2, H / 2)


def esc_final(fr, ui, p, e, ctx):
    t = ctx["t"]
    fr.alpha_composite(grad((10, 15, 45), (5, 5, 15)))
    d = ImageDraw.Draw(fr, "RGBA")
    neon(d, fr, 540, 620, 240, 1.0, t, parpadeo=False)
    d = ImageDraw.Draw(fr, "RGBA")
    stick(d, 160, SUELO, 0.55, dict(lean=-6, piernas=[(8, 0), (-8, 0)], brazos=[(160, 175), (150, 170)]), cara="feliz", t=t, sombrero="pelo")
    hamburguesa(d, 620, 1560, 0.85, 1, t)
    du = ImageDraw.Draw(ui, "RGBA")
    k = eb(cl(p / 0.15))
    texto(du, (W / 2, 935), "BOCATAS · HAMBURGUESAS · CAZUELAS", int(44 * max(k, .05)), BLANCO, stroke=5)
    k2 = eb(cl((p - 0.25) / 0.12))
    pildora(du, W / 2, 1030, "Reparto propio · Just Eat · Uber Eats", int(42 * max(k2, .05)), AMARILLO, NEGRO)
    k3 = eb(cl((p - 0.4) / 0.12))
    pildora(du, W / 2, 1120, "Norte de Sevilla", int(42 * max(k3, .05)), AZUL_NEON, (5, 10, 30))
    barriga_bar(ui, 1.0, t)
    if p > 0.55:
        sello(ui, "¡PÍDELO YA!", cl((p - 0.55) / 0.1), y=300, col=(230, 30, 50), size=90)


ESC = {"hambre": esc_hambre, "cartel": esc_cartel, "burger": esc_burger, "bocata": esc_bocata,
       "reparto": esc_reparto, "final": esc_final}


def main():
    FONDOS["calle"] = calle()
    segs, pcms, t = [], [], 0.0
    for e in ESCENAS:
        mp3, pal = asyncio.run(gs._tts(e["voz"], "es-ES-AlvaroNeural", "+10%", "+0Hz"))
        pcm = gs.mp3_a_pcm(mp3)
        nz = np.nonzero(np.abs(pcm) > 0.01)[0]
        pcm = pcm[: nz[-1] + int(0.05 * SR)] if len(nz) else pcm
        dur = len(pcm) / SR + 0.3
        segs.append({**e, "ini": t, "fin": t + dur, "pal": [(t + a, t + b, w) for a, b, w in pal]})
        pcms.append(np.concatenate([pcm, np.zeros(int(dur * SR) - len(pcm), np.float32)]))
        t += dur
        print(f"  {e['tipo']}: {dur:.1f}s")
    cola = 1.8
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

    rng = np.random.default_rng(1)
    t2 = np.arange(int(1.0 * SR)) / SR
    tripa = np.sin(2 * np.pi * (70 + 40 * np.sin(2 * np.pi * 9 * t2)) * t2) * np.exp(-t2 * 2) * 0.45
    zumbido = np.sign(np.sin(2 * np.pi * 120 * t2)) * 0.05 * np.exp(-t2 * 1.5)
    tt = np.arange(int(0.3 * SR)) / SR
    boom = np.sin(2 * np.pi * (40 + 60 * np.exp(-tt * 10)) * tt) * np.exp(-tt * 6) * 0.9
    t3 = np.arange(int(2.0 * SR)) / SR
    motor = (np.sign(np.sin(2 * np.pi * (60 + 8 * np.sin(2 * np.pi * 3 * t3)) * t3)) * 0.04 + rng.standard_normal(len(t3)) * 0.02)
    for s in segs[1:]:
        poner(gs.whoosh(), s["ini"] - 0.15, 0.6)
    poner(tripa, at("hambre", frac=0.3), 1.2)
    poner(zumbido, at("cartel", "cabana") - 0.3, 1.0)
    poner(boom, at("cartel", "cabana"), 0.9)
    db = S["burger"]["fin"] - S["burger"]["ini"]
    for i in range(6):
        poner(gs.pop(), S["burger"]["ini"] + (i + 0.6) / 6 * 0.55 * db, 0.9)
    poner(gs.whoosh(), at("bocata", frac=0.0), 1.0)
    poner(boom, at("bocata", "cazuela"), 0.7)
    rp = S["reparto"]
    x = rp["ini"]
    while x < rp["fin"]:
        poner(motor, x, 1.0)
        x += 1.9
    for c in ["jeronimo", "pino", "carteros", "macarena", "nuevo"]:
        poner(gs.pop(), at("reparto", c), 0.7)
    poner(boom, at("final", frac=0.55), 1.0)
    mus = gs.musica(len(voz) / SR + 0.1)[: len(voz)] * 0.9
    mezcla = np.clip(voz + sfx + mus, -1, 1)
    wav = SALIDA / "cabana_anuncio.wav"
    with wave.open(str(wav), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes((mezcla * 32767).astype(np.int16).tobytes())
    mp4 = SALIDA / "cabana_anuncio.mp4"
    ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                           "-r", str(FPS), "-i", "pipe:0", "-i", str(wav), "-c:v", "libx264", "-preset", "medium",
                           "-crf", "19", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-shortest",
                           "-movflags", "+faststart", str(mp4)], stdin=subprocess.PIPE)
    for fi in range(int(total * FPS)):
        tt_ = fi / FPS
        s = next((x for x in segs if x["ini"] <= tt_ < x["fin"]), segs[-1])
        p = min(1.0, (tt_ - s["ini"]) / (s["fin"] - s["ini"]))
        ctx = {"t": tt_, "cam": (1.0, W / 2, H / 2)}
        frame = Image.new("RGBA", (W, H), (0, 0, 0, 255))
        ui = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ESC[s["tipo"]](frame, ui, p, s, ctx)
        frame = camara(frame, *ctx["cam"])
        if tt_ - s["ini"] < 0.12 and s is not segs[0]:
            frame = camara(frame, 1 + 0.08 * (1 - (tt_ - s["ini"]) / 0.12), W / 2, H / 2)
        frame.alpha_composite(ui)
        subtitulo(frame, s["pal"], tt_)
        ff.stdin.write(frame.convert("RGB").tobytes())
    ff.stdin.close()
    ff.wait()
    wav.unlink()
    print("Listo:", mp4)


if __name__ == "__main__":
    os.environ.setdefault("SSL_CERT_FILE", "/root/.ccr/ca-bundle.crt")
    main()
