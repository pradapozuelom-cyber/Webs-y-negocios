#!/usr/bin/env python3
"""Short: ¿Qué pasa si te cae un rayo en el coche? (con Palito).

Uso:
    python3 shorts/generar_rayo.py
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

ESCENAS = [
    {"tipo": "impacto", "lineas": [("N", "A Palito le acaba de caer un rayo en el coche. Trescientos millones de voltios.")]},
    {"tipo": "dentro", "lineas": [("N", "¿Está frito? Pues no. Está perfectamente."),
                                  ("P", "¿Qué ha sido eso?")]},
    {"tipo": "mito", "lineas": [("N", "Y no es gracias a las ruedas. Eso es un mito: un rayo que ha cruzado kilómetros de aire no lo paran dos centímetros de goma.")]},
    {"tipo": "jaula", "lineas": [("N", "La clave es el metal. La electricidad corre por fuera de la carrocería y salta al suelo, sin entrar. Es una jaula de Faraday.")]},
    {"tipo": "cuidado", "lineas": [("N", "Eso sí: no toques nada de metal. Y en un descapotable, olvídate.")]},
    {"tipo": "cierre", "lineas": [("N", "Dato loco: un rayo está a treinta mil grados. Cinco veces más caliente que la superficie del Sol. Esto es lo último… y ya.")]},
]

ROJO = (225, 40, 50)
SUELO_C = 1480
FONDOS = {}


# ------------------------------------------------------------------ fondos
def fondo_tormenta():
    img = st.grad((14, 16, 34), (40, 44, 70))
    d = ImageDraw.Draw(img, "RGBA")
    rnd = random.Random(3)
    for i in range(16):
        x, y, r = rnd.uniform(-100, W + 100), rnd.uniform(200, 800), rnd.uniform(160, 300)
        c = rnd.randint(30, 55)
        d.ellipse([x - r * 1.5, y - r * 0.6, x + r * 1.5, y + r * 0.6], fill=(c, c + 2, c + 14, 230))
    img = img.filter(ImageFilter.GaussianBlur(18))
    d = ImageDraw.Draw(img, "RGBA")
    for i in range(7):
        x = rnd.uniform(0, W)
        h = rnd.uniform(160, 420)
        d.rectangle([x, SUELO_C - h, x + rnd.uniform(90, 170), SUELO_C], fill=(22, 24, 40))
        for _ in range(int(h / 60)):
            wx, wy = x + rnd.uniform(15, 70), SUELO_C - rnd.uniform(30, h - 20)
            if rnd.random() < 0.4:
                d.rectangle([wx, wy, wx + 18, wy + 22], fill=(255, 210, 120, 150))
    d.rectangle([0, SUELO_C, W, H], fill=(30, 30, 38))
    for x in range(0, W, 220):
        d.rectangle([x, SUELO_C + 150, x + 110, SUELO_C + 165], fill=(220, 210, 160))
    return img


def fondo_rx():
    img = st.grad((8, 30, 75), (4, 14, 40))
    d = ImageDraw.Draw(img, "RGBA")
    for x in range(0, W, 60):
        d.line([(x, 0), (x, H)], fill=(60, 140, 255, 40), width=2)
    for y in range(0, H, 60):
        d.line([(0, y), (W, y)], fill=(60, 140, 255, 40), width=2)
    d.line([(0, SUELO_C), (W, SUELO_C)], fill=(120, 200, 255, 200), width=6)
    return img


def lluvia(fr, t, k=1.0, n=110):
    d = ImageDraw.Draw(fr, "RGBA")
    rnd = random.Random(11)
    for i in range(int(n * k)):
        x0 = rnd.uniform(-200, W)
        v = rnd.uniform(1800, 2600)
        y = (rnd.uniform(0, H) + t * v) % (H + 200) - 100
        x = x0 + (y / H) * 160
        d.line([(x, y), (x + 14, y + 70)], fill=(180, 200, 255, 110), width=3)


# ------------------------------------------------------------------ rayo
def camino_rayo(x0, y0, x1, y1, seed, det=6):
    rnd = random.Random(seed)
    pts = [(x0, y0), (x1, y1)]
    desp = abs(y1 - y0) * 0.18
    for _ in range(det):
        nuevo = [pts[0]]
        for a, b in zip(pts, pts[1:]):
            mx, my = (a[0] + b[0]) / 2 + rnd.uniform(-desp, desp), (a[1] + b[1]) / 2 + rnd.uniform(-desp * 0.2, desp * 0.2)
            nuevo += [(mx, my), b]
        pts = nuevo
        desp *= 0.55
    return pts


def dibujar_rayo(fr, x0, y0, x1, y1, seed, k=1.0, ancho=14):
    if k <= 0:
        return
    rnd = random.Random(seed + 100)
    principal = camino_rayo(x0, y0, x1, y1, seed)
    ramas = []
    for i in range(5):
        j = rnd.randint(8, len(principal) - 20)
        a = principal[j]
        ramas.append(camino_rayo(a[0], a[1], a[0] + rnd.uniform(-380, 380), a[1] + rnd.uniform(200, 500), seed + i, 5))
    capa = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(capa, "RGBA")
    a = int(255 * k)
    d.line(principal, fill=(150, 170, 255, a), width=ancho * 4, joint="curve")
    for r in ramas:
        d.line(r, fill=(150, 170, 255, int(a * 0.6)), width=ancho * 2, joint="curve")
    fr.alpha_composite(capa.filter(ImageFilter.GaussianBlur(26)))
    d = ImageDraw.Draw(fr, "RGBA")
    for r in ramas:
        d.line(r, fill=(220, 230, 255, int(a * 0.8)), width=max(2, ancho // 3), joint="curve")
    d.line(principal, fill=(255, 255, 255, a), width=ancho, joint="curve")


def flash(fr, k, col=(235, 240, 255)):
    if k > 0:
        fr.alpha_composite(Image.new("RGBA", (W, H), (*col, int(255 * cl(k)))))


def chispazos(d, x, y, t, n=14, alcance=170, col=(255, 240, 120)):
    rnd = random.Random(int(t * 20))
    for _ in range(n):
        a = rnd.uniform(0, 2 * math.pi)
        r = rnd.uniform(40, alcance)
        pts = [(x, y)]
        for j in range(1, 4):
            pts.append((x + math.cos(a) * r * j / 3 + rnd.uniform(-20, 20), y + math.sin(a) * r * j / 3 + rnd.uniform(-20, 20)))
        d.line(pts, fill=col, width=5)


# ------------------------------------------------------------------ coche
CUERPO = [(-275, -70), (-275, -150), (-235, -185), (-150, -198), (-100, -292), (95, -292), (165, -198), (255, -182),
          (280, -140), (280, -70)]
VENT_DEL = [(12, -276), (86, -276), (140, -204), (12, -204)]
VENT_TRA = [(-88, -276), (-4, -276), (-4, -204), (-138, -204)]
RUEDAS = [(-170, -62), (175, -62)]
RUTAS = [[(0, -292), (95, -292), (165, -198), (255, -182), (280, -140), (280, -70), (230, -70), (190, 0)],
         [(0, -292), (-100, -292), (-150, -198), (-235, -185), (-275, -150), (-275, -70), (-220, -70), (-185, 0)]]


def coche(fr, cx, cy, s, t, cara="feliz", brazos=None, color=ROJO, rx=False, techo=True, pelo=0.0, bote=0.0, palito=True):
    """Coche de perfil mirando a la derecha; (cx, cy) = punto del suelo bajo el centro."""
    cy = cy - bote
    P = lambda x, y: (cx + x * s, cy + y * s)  # noqa: E731
    d = ImageDraw.Draw(fr, "RGBA")
    cuerpo = CUERPO if techo else [(-275, -70), (-275, -150), (-235, -185), (-150, -198), (165, -198), (255, -182), (280, -140), (280, -70)]
    poly = [P(*p) for p in cuerpo]
    if rx:
        d.polygon(poly, fill=(30, 90, 170, 120))
    else:
        for wx, wy in RUEDAS:
            x, y = P(wx, wy)
            d.ellipse([x - 82 * s, y - 82 * s, x + 82 * s, y + 82 * s], fill=(15, 15, 20))
        d.polygon(poly, fill=color)
        d.polygon([P(-275, -110), P(280, -110), P(280, -70), P(-275, -70)], fill=tuple(int(c * 0.7) for c in color))
    # interior y Palito (recortado por las ventanas)
    capa = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    dc = ImageDraw.Draw(capa, "RGBA")
    if not rx and techo:
        for v in (VENT_DEL, VENT_TRA):
            dc.polygon([P(*p) for p in v], fill=(28, 32, 48))
    ss = 0.31 * s
    pose = dict(lean=0, piernas=[(85, 85), (80, 80)], brazos=brazos or [(55, 95), (50, 100)])
    if palito:
        pts = stick(dc, cx + 55 * s, cy - 64 * s, ss / 1.0, pose, cara=cara, t=t, mira=1, bob=False)
    else:
        pts = {"cabeza": (cx + 55 * s, cy - 240 * s), "neck": (cx + 55 * s, cy - 200 * s)}
    hc = pts["cabeza"]
    if pelo > 0:
        rnd = random.Random(int(t * 15))
        for i in range(9):
            a = math.radians(-160 + i * 17.5)
            r0 = 30 * s
            l = (18 + 22 * pelo + rnd.uniform(-5, 5)) * s
            dc.line([(hc[0] + math.cos(a) * r0, hc[1] + math.sin(a) * r0),
                     (hc[0] + math.cos(a) * (r0 + l), hc[1] + math.sin(a) * (r0 + l))], fill=NEGRO, width=max(3, int(6 * s)))
    # volante
    vx, vy = P(120, -175)
    dc.line([(vx - 10 * s, vy - 40 * s), (vx + 8 * s, vy + 10 * s)], fill=(40, 40, 50), width=int(12 * s))
    if rx or not techo:
        fr.alpha_composite(capa)
    else:
        mask = Image.new("L", (W, H), 0)
        dm = ImageDraw.Draw(mask)
        for v in (VENT_DEL, VENT_TRA):
            dm.polygon([P(*p) for p in v], fill=255)
        capa.putalpha(Image.fromarray(np.minimum(np.array(capa.getchannel("A")), np.array(mask))))
        fr.alpha_composite(capa)
    d = ImageDraw.Draw(fr, "RGBA")
    if rx:
        d.line(poly + [poly[0]], fill=(120, 220, 255), width=int(7 * s), joint="curve")
        for v in (VENT_DEL, VENT_TRA):
            d.line([P(*p) for p in v + [v[0]]], fill=(120, 220, 255, 160), width=int(4 * s))
        for wx, wy in RUEDAS:
            x, y = P(wx, wy)
            d.ellipse([x - 62 * s, y - 62 * s, x + 62 * s, y + 62 * s], outline=(120, 220, 255), width=int(6 * s))
        return pts
    if techo:
        vid = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        dv = ImageDraw.Draw(vid, "RGBA")
        for v in (VENT_DEL, VENT_TRA):
            dv.polygon([P(*p) for p in v], fill=(150, 200, 255, 45), outline=NEGRO)
            a, b = P(*v[0]), P(*v[2])
            dv.line([(a[0] + 20 * s, b[1] - 4 * s), (a[0] + 40 * s, a[1] + 4 * s)], fill=(255, 255, 255, 70), width=int(6 * s))
        fr.alpha_composite(vid)
        d.line([P(0, -292), P(0, -90)], fill=tuple(int(c * 0.6) for c in color), width=int(5 * s))
    else:
        d.line([P(-150, -198), P(165, -198)], fill=NEGRO, width=int(6 * s))
    d.line(poly + [poly[0]], fill=NEGRO, width=int(7 * s), joint="curve")
    d.rounded_rectangle([*P(30, -165), *P(70, -153)], 5, fill=(240, 240, 240))
    d.ellipse([*P(255, -165), *P(282, -138)], fill=(255, 240, 150))
    d.rectangle([*P(-280, -165), *P(-266, -135)], fill=(255, 60, 60))
    for i, (wx, wy) in enumerate(RUEDAS):
        x, y = P(wx, wy)
        d.ellipse([x - 62 * s, y - 62 * s, x + 62 * s, y + 62 * s], fill=(25, 25, 30))
        d.ellipse([x - 34 * s, y - 34 * s, x + 34 * s, y + 34 * s], fill=(175, 180, 190))
        for j in range(5):
            a = t * 9 + j * 2 * math.pi / 5
            d.line([(x, y), (x + math.cos(a) * 30 * s, y + math.sin(a) * 30 * s)], fill=(110, 115, 125), width=max(2, int(5 * s)))
    return pts


def faros(fr, cx, cy, s, k=1.0):
    capa = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(capa, "RGBA")
    x, y = cx + 275 * s, cy - 152 * s
    d.polygon([(x, y - 10), (x + 700, y - 140), (x + 700, y + 160), (x, y + 14)], fill=(255, 240, 170, int(70 * k)))
    fr.alpha_composite(capa.filter(ImageFilter.GaussianBlur(20)))


def corriente(fr, cx, cy, s, p, t, k=1.0):
    """Electricidad recorriendo la carrocería hasta el suelo."""
    if k <= 0:
        return
    capa = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(capa, "RGBA")
    for ruta in RUTAS:
        pts = [(cx + x * s, cy + y * s) for x, y in ruta]
        lens = [math.dist(a, b) for a, b in zip(pts, pts[1:])]
        tot = sum(lens)
        hasta = tot * cl(p)
        rec, acum = [pts[0]], 0
        for (a, b), l in zip(zip(pts, pts[1:]), lens):
            if acum + l <= hasta:
                rec.append(b)
            else:
                f = (hasta - acum) / l
                rec.append((a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f))
                break
            acum += l
        if len(rec) > 1:
            d.line(rec, fill=(255, 230, 60, int(255 * k)), width=int(26 * s), joint="curve")
        for i in range(14):
            q = ((t * 1.4 + i / 14) % 1.0) * hasta
            acum = 0
            for (a, b), l in zip(zip(pts, pts[1:]), lens):
                if acum + l >= q:
                    f = (q - acum) / l
                    x, y = a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f
                    d.ellipse([x - 18 * s, y - 18 * s, x + 18 * s, y + 18 * s], fill=(255, 255, 255, int(255 * k)))
                    break
                acum += l
    fr.alpha_composite(capa.filter(ImageFilter.GaussianBlur(10)))
    fr.alpha_composite(capa)
    if p > 0.95:
        d = ImageDraw.Draw(fr, "RGBA")
        for ruta in RUTAS:
            x, y = cx + ruta[-1][0] * s, cy + ruta[-1][1] * s
            for j in range(3):
                r = ((t * 2 + j / 3) % 1) * 260
                d.ellipse([x - r, y - r * 0.25, x + r, y + r * 0.25], outline=(255, 230, 60, int(255 * (1 - r / 260))), width=6)
            chispazos(d, x, y, t, 6, 90)


def escudo(fr, x, y, r, t, k):
    if k <= 0:
        return
    capa = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(capa, "RGBA")
    rr = r * (1 + 0.04 * math.sin(t * 6))
    d.ellipse([x - rr, y - rr, x + rr, y + rr], fill=(60, 230, 120, int(60 * k)), outline=(80, 255, 140, int(230 * k)), width=8)
    fr.alpha_composite(capa)


def tachar(ui, cx, cy, tam, k, col=(235, 30, 40)):
    if k <= 0:
        return
    d = ImageDraw.Draw(ui, "RGBA")
    a = tam * eb(cl(k / 0.6))
    d.line([(cx - a, cy - a), (cx + a, cy + a)], fill=col, width=40)
    if k > 0.3:
        b = tam * eb(cl((k - 0.3) / 0.6))
        d.line([(cx + b, cy - b), (cx - b, cy + b)], fill=col, width=40)


def termometro(ui, x, nombre, valor, k, maxv, col, icono):
    d = ImageDraw.Draw(ui, "RGBA")
    base, top = 1280, 500
    d.rounded_rectangle([x - 70, top - 20, x + 70, base + 20], 70, fill=(255, 255, 255, 40), outline=BLANCO, width=6)
    h = (base - top) * (valor / maxv) * eo(k)
    d.rounded_rectangle([x - 50, base - h, x + 50, base], 50, fill=col)
    d.ellipse([x - 95, base - 40, x + 95, base + 150], fill=col, outline=BLANCO, width=6)
    icono(d, x, base + 55)
    v = int(valor * eo(k))
    if k <= 0:
        texto(d, (x, base + 215), nombre, 64, BLANCO, stroke=7)
        return
    texto(d, (x, max(base - h - 70, 440)), f"{v:,}°".replace(",", "."), 74, BLANCO, stroke=8)
    texto(d, (x, base + 215), nombre, 64, BLANCO, stroke=7)


def icono_sol(d, x, y):
    d.ellipse([x - 45, y - 45, x + 45, y + 45], fill=(255, 230, 80))


def icono_rayo(d, x, y):
    gs.rayo(d, x - 32, y - 55, 110, (255, 255, 255))


# ------------------------------------------------------------------ escenas
CX = W / 2


def esc_impacto(fr, ui, p, e, ctx):
    t = ctx["t"]
    tl = t - e["ini"]
    fr.alpha_composite(FONDOS["tormenta"])
    s = 1.45
    golpe = 0.25
    faros(fr, CX, SUELO_C, s)
    sacudida = max(0, 1 - (tl - golpe) / 0.6) if tl > golpe else 0
    coche(fr, CX, SUELO_C, s, t, cara="susto" if tl > golpe else "feliz", pelo=sacudida, bote=abs(math.sin(t * 40)) * 20 * sacudida)
    if tl > golpe - 0.08:
        parp = 1.0 if (tl - golpe) < 0.5 else max(0, 1 - (tl - golpe - 0.5) / 0.4) * (0.6 + 0.4 * (math.sin(t * 60) > 0))
        dibujar_rayo(fr, CX - 120, 0, CX, SUELO_C - 292 * s, seed=int(tl * 12) % 3 + 1, k=parp, ancho=16)
        corriente(fr, CX, SUELO_C, s, cl((tl - golpe) / 0.25), t, k=parp)
        d = ImageDraw.Draw(fr, "RGBA")
        chispazos(d, CX, SUELO_C - 292 * s, t, 18, 220)
    lluvia(fr, t)
    flash(fr, max(0, 1 - abs(tl - golpe) / 0.12) if tl > golpe - 0.05 else 0)
    flash(fr, 0.5 * max(0, 1 - abs(tl - golpe - 0.35) / 0.06))
    du = ImageDraw.Draw(ui, "RGBA")
    if tl > golpe:
        k = eb(cl((tl - golpe) / 0.15))
        texto(du, (W / 2 + math.sin(t * 50) * 8 * sacudida, 420), "¡RAYO!", int(190 * max(k, .05)), AMARILLO, stroke=14)
    pv = tpal(e, "trescientos", defecto=0.55)
    if p > pv:
        k = eb(cl((p - pv) / 0.08))
        texto(du, (W / 2, 610), "300.000.000", int(120 * max(k, .05)), BLANCO, stroke=11)
        texto(du, (W / 2, 730), "VOLTIOS", int(90 * max(k, .05)), AMARILLO, stroke=9)
    ctx["vig"] = ((40, 60, 200), 0.6)
    ctx["cam"] = (1.0 + 0.12 * eo(p), CX, 1150, math.sin(t * 70) * 22 * sacudida, math.cos(t * 53) * 18 * sacudida)


def esc_dentro(fr, ui, p, e, ctx):
    t = ctx["t"]
    fr.alpha_composite(FONDOS["tormenta"])
    s = 1.45
    pp = tpal(e, "perfectamente", defecto=0.45)
    bien = p > pp
    pts = coche(fr, CX, SUELO_C, s, t, cara="feliz" if bien else "susto", pelo=0 if bien else 0.8,
                brazos=[(150, 170), (-150, -170)] if bien and p < 0.75 else None)
    lluvia(fr, t, 0.7)
    du = ImageDraw.Draw(ui, "RGBA")
    pf = tpal(e, "frito", defecto=0.1)
    if p > pf and not bien:
        texto(du, (W / 2, 450), "¿FRITO?", int(170 * max(eb(cl((p - pf) / 0.08)), .05)), (255, 120, 40), stroke=13)
    if bien:
        sello(ui, "¡INTACTO!", cl((p - pp) / 0.1), y=460, col=(30, 170, 80), size=120)
    burbuja_palito(ui, e, ctx, (W / 2 - 60, 760))
    z = 1.0 + 1.0 * eo(cl(p / 0.25))
    ctx["cam"] = (z, CX + 55 * s, SUELO_C - 240 * s)


def esc_mito(fr, ui, p, e, ctx):
    t = ctx["t"]
    fr.alpha_composite(FONDOS["tormenta"])
    s = 1.45
    coche(fr, CX, SUELO_C, s, t)
    lluvia(fr, t, 0.6)
    pm = tpal(e, "mito", defecto=0.25)
    pk = tpal(e, "kilometros", defecto=0.55)
    pg = tpal(e, "goma", defecto=0.9)
    rx, ry = CX + 175 * s, SUELO_C - 62 * s
    du = ImageDraw.Draw(ui, "RGBA")
    if p < pk:
        z = 1.0 + 1.3 * eo(cl(p / 0.2))
        ctx["cam"] = (z, rx, ry - 60)
        if p > 0.05:
            pildora(du, W / 2, 470, "¿LAS RUEDAS DE GOMA?", int(64 * max(eb(cl((p - 0.05) / 0.08)), .05)), BLANCO, NEGRO)
        if p > pm:
            tachar(ui, W / 2, 1000, 260, cl((p - pm) / 0.15))
            sello(ui, "MITO", cl((p - pm) / 0.1), y=1450, col=(235, 30, 40), size=150)
    else:
        ctx["cam"] = (1.0, W / 2, H / 2)
        k = eo(cl((p - pk) / 0.12))
        d = ImageDraw.Draw(fr, "RGBA")
        d.rectangle([0, 0, W, H], fill=(10, 12, 30, int(200 * k)))
        # barra de kilómetros de aire
        dibujar_rayo(fr, 200, 300, 230, 1250, seed=7, k=k * (0.7 + 0.3 * (math.sin(t * 40) > 0)), ancho=10)
        texto(du, (620, 560), "KILÓMETROS", int(96 * max(k, .05)), AMARILLO, stroke=9)
        texto(du, (620, 670), "de aire", int(70 * max(k, .05)), BLANCO, stroke=7)
        if p > pg - 0.1:
            k2 = eb(cl((p - pg + 0.1) / 0.1))
            du.rounded_rectangle([420, 1000, 820, 1040], 10, fill=(40, 40, 45), outline=BLANCO, width=4)
            texto(du, (620, 1120), "2 cm de goma", int(72 * max(k2, .05)), BLANCO, stroke=7)
            texto(du, (W / 2, 1300), "NO LO PARA", int(110 * max(k2, .05)), (255, 70, 70), stroke=11)


def esc_jaula(fr, ui, p, e, ctx):
    t = ctx["t"]
    fr.alpha_composite(FONDOS["rx"])
    s = 1.45
    pm = tpal(e, "metal", defecto=0.15)
    pc = tpal(e, "corre", defecto=0.3)
    pf = tpal(e, "faraday", defecto=0.85)
    pts = coche(fr, CX, SUELO_C, s, t, rx=True, cara="feliz")
    escudo(fr, pts["cabeza"][0] - 20, SUELO_C - 190 * s, 170 * s * 0.75, t, cl((p - pc - 0.15) / 0.1))
    corriente(fr, CX, SUELO_C, s, cl((p - pc) / 0.35), t, k=1.0 if p > pc else 0)
    if p > pc:
        dibujar_rayo(fr, CX - 60, 0, CX, SUELO_C - 292 * s, seed=4, k=0.8 * (0.6 + 0.4 * (math.sin(t * 45) > 0)), ancho=10)
    du = ImageDraw.Draw(ui, "RGBA")
    texto(du, (W / 2, 400), "MODO RAYOS X", 70, (120, 220, 255), stroke=7)
    if p > pm:
        pildora(du, W / 2, 520, "la clave: el METAL", int(60 * max(eb(cl((p - pm) / 0.08)), .05)), (120, 220, 255), NEGRO)
    if p > pc + 0.2:
        k = eb(cl((p - pc - 0.2) / 0.08))
        pildora(du, W / 2, 760, "DENTRO: ZONA SEGURA", int(56 * max(k, .05)), (40, 200, 100), BLANCO)
    if p > pf - 0.05:
        k = eb(cl((p - pf + 0.05) / 0.08))
        pildora(du, W / 2, 640, "JAULA DE FARADAY", int(78 * max(k, .05)), AMARILLO, NEGRO)
    ctx["cam"] = (1.0, W / 2, H / 2)


def esc_cuidado(fr, ui, p, e, ctx):
    t = ctx["t"]
    pd = tpal(e, "descapotable", defecto=0.6)
    du = ImageDraw.Draw(ui, "RGBA")
    s = 1.45
    if p < pd - 0.06:
        fr.alpha_composite(FONDOS["tormenta"])
        toca = p > 0.35
        pts = coche(fr, CX, SUELO_C, s, t, cara="susto" if toca else "listo",
                    brazos=[(55, 95), (100, 120 if not toca else 170)], pelo=0.7 if toca else 0)
        lluvia(fr, t, 0.6)
        if toca:
            d = ImageDraw.Draw(fr, "RGBA")
            chispazos(d, pts["mano1"][0], pts["mano1"][1], t, 8, 80)
            texto(du, (W / 2, 1000), "¡ZAS!", 130, AMARILLO, stroke=11)
        pildora(du, W / 2, 470, "NO TOQUES EL METAL", 64, (235, 30, 40), BLANCO)
        ctx["cam"] = (1.8, CX + 55 * s, SUELO_C - 220 * s, math.sin(t * 60) * 8 if toca else 0, 0)
    else:
        fr.alpha_composite(FONDOS["tormenta"])
        k = cl((p - pd + 0.06) / 0.15)
        coche(fr, CX, SUELO_C, s, t, cara="susto", techo=False, color=(40, 120, 220), pelo=0.6)
        lluvia(fr, t)
        pildora(du, W / 2, 470, "¿DESCAPOTABLE?", int(70 * max(eb(k), .05)), BLANCO, NEGRO)
        if p > pd + 0.15:
            tachar(ui, W / 2, 1100, 330, cl((p - pd - 0.15) / 0.2))
            sello(ui, "OLVÍDATE", cl((p - pd - 0.15) / 0.1), y=640, col=(235, 30, 40), size=110)
        ctx["vig"] = ((200, 0, 20), 0.6)
        ctx["cam"] = (1.0, W / 2, H / 2)


def esc_cierre(fr, ui, p, e, ctx):
    t = ctx["t"]
    fr.alpha_composite(st.grad((25, 10, 40), (80, 20, 30)))
    pt = tpal(e, "treinta", defecto=0.15)
    ps = tpal(e, "sol", defecto=0.55)
    pf = tpal(e, "esto", defecto=0.8)
    du = ImageDraw.Draw(ui, "RGBA")
    texto(du, (W / 2, 330), "DATO LOCO", 100, AMARILLO, stroke=10)
    termometro(ui, 300, "SOL", 5500, cl((p - ps + 0.12) / 0.15), 30000, (255, 170, 40), icono_sol)
    termometro(ui, 780, "RAYO", 30000, cl((p - pt) / 0.18), 30000, (120, 150, 255), icono_rayo)
    if p > ps:
        k = eb(cl((p - ps) / 0.1))
        texto(du, (W / 2, 1590), "×5 MÁS CALIENTE", int(84 * max(k, .05)), (255, 80, 60), stroke=9)
    if p > pf:
        k = cl((p - pf) / 0.12)
        fr.alpha_composite(Image.new("RGBA", (W, H), (10, 14, 40, int(230 * k))))
        ui.alpha_composite(Image.new("RGBA", (W, H), (10, 14, 40, int(230 * k))))
        d = ImageDraw.Draw(ui, "RGBA")
        gs.rayo(d, W / 2 - 90, 620, 260, AMARILLO)
        texto(d, (W / 2, 1060), "LO ÚLTIMO", int(120 * max(eb(k), .05)), BLANCO, stroke=10)
        texto(d, (W / 2, 1200), "Y YA", int(150 * max(eb(cl((p - pf - 0.06) / 0.1)), .05)), AMARILLO, stroke=12)
    ctx["cam"] = (1.0, W / 2, H / 2, math.sin(t * 40) * 5 if pt < p < pt + 0.1 else 0, 0)


ESC = {"impacto": esc_impacto, "dentro": esc_dentro, "mito": esc_mito, "jaula": esc_jaula,
       "cuidado": esc_cuidado, "cierre": esc_cierre}
st.INTENSIDAD.update({"impacto": 1.0, "dentro": 0.5, "mito": 0.6, "jaula": 0.75, "cuidado": 0.8, "cierre": 0.5})


def main(solo_frames=None):
    gc.ETIQUETA[0], gc.ETIQUETA[1] = "CIENCIA", (0, 200, 170)
    FONDOS["tormenta"] = fondo_tormenta()
    FONDOS["rx"] = fondo_rx()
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
    # el narrador empieza tras el impacto del rayo
    retardo = 0.0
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

    rng = np.random.default_rng(5)
    # trueno: chasquido + retumbar grave
    t4 = np.arange(int(3.0 * SR)) / SR
    ruido = rng.standard_normal(len(t4))
    grave = np.convolve(ruido, np.ones(300) / 300, mode="same") * 8
    trueno = (ruido * np.exp(-t4 * 25) * 0.9 + grave * np.exp(-t4 * 1.1) * (1 + 0.5 * np.sin(2 * np.pi * 3 * t4))) * 0.8
    tt = np.arange(int(0.3 * SR)) / SR
    boom = np.sin(2 * np.pi * (40 + 60 * np.exp(-tt * 10)) * tt) * np.exp(-tt * 6)
    zap = np.sign(np.sin(2 * np.pi * 120 * np.arange(int(0.25 * SR)) / SR)) * rng.standard_normal(int(0.25 * SR)) * 0.3 * np.exp(-np.arange(int(0.25 * SR)) / SR * 10)
    zumbido = np.sign(np.sin(2 * np.pi * 100 * t4)) * 0.05 * (0.6 + 0.4 * rng.standard_normal(len(t4)) ** 2)
    ding = np.sin(2 * np.pi * 1320 * tt) * np.exp(-tt * 6) * 0.3 + np.sin(2 * np.pi * 1980 * tt) * np.exp(-tt * 8) * 0.15
    lluvia_snd = np.convolve(rng.standard_normal(len(voz)), np.ones(4) / 4, mode="same") * 0.035
    fin_lluvia = int(S["cierre"]["ini"] * SR)
    lluvia_snd[fin_lluvia:] *= np.exp(-np.arange(len(lluvia_snd) - fin_lluvia) / SR * 3)
    sfx += lluvia_snd
    poner(trueno, 0.22, 1.3)
    poner(boom, 0.25, 1.2)
    poner(zap, 0.27, 1.0)
    for s in segs[1:]:
        poner(gs.whoosh(), s["ini"] - 0.15, 0.6)
    poner(ding, at("dentro", "perfectamente"), 1.0)
    poner(boom, at("mito", "mito"), 0.9)
    poner(trueno[: int(1.5 * SR)], at("mito", "kilometros"), 0.6)
    poner(zumbido[: int(2.5 * SR)], at("jaula", "corre"), 1.0)
    poner(trueno[: int(1.2 * SR)], at("jaula", "corre"), 0.5)
    poner(ding, at("jaula", "faraday"), 1.0)
    poner(zap, at("cuidado", frac=0.36), 1.2)
    poner(boom, at("cuidado", "olvidate"), 1.0)
    poner(boom, at("cierre", "treinta"), 0.8)
    poner(ding, at("cierre", "esto"), 1.2)
    mus = st.musica_tension(segs, len(voz))
    mezcla = np.clip(voz + sfx * 0.9 + mus, -1, 1)
    wav = SALIDA / "rayo_coche.wav"
    with wave.open(str(wav), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes((mezcla * 32767).astype(np.int16).tobytes())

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
        if s["tipo"] != "cierre" or p < tpal(s, "esto", defecto=0.8):
            subtitulo(frame, s["pal_n"], tt_)
        return frame.convert("RGB")

    if solo_frames:
        for seg_t in solo_frames:
            render(int(seg_t * FPS)).save(SALIDA / f"rayo_test_{seg_t:05.1f}.png")
        wav.unlink()
        print("segmentos:", [(s["tipo"], round(s["ini"], 1)) for s in segs])
        return
    mp4 = SALIDA / "rayo_coche.mp4"
    ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                           "-r", str(FPS), "-i", "pipe:0", "-i", str(wav), "-c:v", "libx264", "-preset", "medium",
                           "-crf", "19", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-shortest",
                           "-movflags", "+faststart", str(mp4)], stdin=subprocess.PIPE)
    for fi in range(int(total * FPS)):
        ff.stdin.write(render(fi).tobytes())
    ff.stdin.close()
    ff.wait()
    wav.unlink()
    # portada
    render(int(0.45 * FPS)).save(SALIDA / "rayo_coche_portada.jpg", quality=92)
    print("Listo:", mp4)


if __name__ == "__main__":
    os.environ.setdefault("SSL_CERT_FILE", "/root/.ccr/ca-bundle.crt")
    if len(sys.argv) > 1:
        main([float(x) for x in sys.argv[1:]])
    else:
        main()
