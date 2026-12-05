#!/usr/bin/env python3
"""Serie stickman propia del canal: "Palito".
Episodio 1: Palito despierta hace 50.000 años (cómo sobrevivían los humanos prehistóricos).

Uso:
    python3 shorts/generar_stickman.py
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

W, H, FPS, SR = 1080, 1920, 30, gs.SR
SALIDA = Path(__file__).parent / "salida"
SUELO = 1560
K = 1.5
KM = 1.3
NEGRO = (15, 15, 20)
OCRE = (175, 70, 35)

ESCENAS = [
    {"tipo": "despertar", "voz": "Este es Palito. Una mañana se despierta, mira el móvil… y pone: sin cobertura. Año: cincuenta mil antes de Cristo."},
    {"tipo": "dinos", "voz": "Y no, aquí no hay dinosaurios: se extinguieron sesenta y seis millones de años antes. Lo que sí hay… son mamuts."},
    {"tipo": "fuego", "voz": "Llega la noche, y hace un frío que pela. ¿Cómo hacían fuego sin mechero? Golpeando una piedra, la pirita, contra otra, el sílex. Saltan chispas sobre hierba seca… y fuego."},
    {"tipo": "caza", "voz": "Para comer, cazar un mamut tú solo era un suicidio. Por eso cazaban en grupo, con lanzas, y lo aprovechaban todo: carne, piel y huesos."},
    {"tipo": "cueva", "voz": "Por las noches se refugiaban en cuevas, y pintaban animales en las paredes. Algunas de esas pinturas tienen más de cuarenta mil años, y varias están en España."},
    {"tipo": "final", "voz": "Así que Palito también dejó su dibujo. Cincuenta mil años después, unos arqueólogos lo encontraron… y siguen sin entenderlo. ¿Quieres la parte dos? Comenta parte dos, y sígueme."},
]


# ------------------------------------------------------------------ fondos (precalculados)
def grad(top, bot):
    a = np.linspace(0, 1, H)[:, None]
    col = (np.array(top)[None, :] * (1 - a) + np.array(bot)[None, :] * a).astype(np.uint8)
    return Image.fromarray(np.repeat(col[:, None, :], W, axis=1), "RGB").convert("RGBA")


def pino(d, x, y, s, col):
    d.rectangle([x - 8 * s, y - 40 * s, x + 8 * s, y], fill=(80, 50, 35))
    for i in range(3):
        w = (70 - i * 16) * s
        yb = y - 30 * s - i * 45 * s
        d.polygon([(x - w, yb), (x + w, yb), (x, yb - 90 * s)], fill=col)


def paisaje(sol=True):
    img = grad((245, 130, 95), (255, 205, 130))
    d = ImageDraw.Draw(img, "RGBA")
    if sol:
        d.ellipse([560, 560, 800, 800], fill=(255, 225, 120))
    for cx, cy, w in [(200, 420, 260), (820, 330, 220), (520, 520, 180)]:
        d.rounded_rectangle([cx - w / 2, cy - 30, cx + w / 2, cy + 30], 30, fill=(255, 190, 150, 200))
    rnd = random.Random(2)
    pts = [(0, 1000)] + [(x, 800 + rnd.randint(-70, 60)) for x in range(0, W + 120, 120)] + [(W, 1000)]
    d.polygon(pts, fill=(150, 100, 140))
    d.polygon([(620, 1000), (820, 640), (900, 640), (1100, 1000)], fill=(115, 80, 95))
    d.polygon([(820, 640), (900, 640), (880, 690), (840, 690)], fill=(255, 110, 40))
    d.line([(860, 680), (830, 760), (850, 820)], fill=(255, 110, 40), width=10)
    pts = [(0, 1200)] + [(x, 980 + 40 * math.sin(x / 140)) for x in range(0, W + 40, 40)] + [(W, 1200)]
    d.polygon(pts, fill=(120, 150, 85))
    rio = [(0, 1150), (300, 1080), (600, 1110), (W, 1060), (W, 1130), (620, 1180), (320, 1150), (0, 1230)]
    d.polygon(rio, fill=(90, 150, 200))
    for x, y, s in [(80, 1060, 0.8), (230, 1040, 0.6), (980, 1040, 0.7), (720, 1040, 0.5), (420, 1060, 0.55)]:
        pino(d, x, y, s, (55, 105, 70))
    pts = [(0, H)] + [(x, 1340 + 25 * math.sin(x / 90)) for x in range(0, W + 30, 30)] + [(W, H)]
    d.polygon(pts, fill=(150, 115, 75))
    d.rectangle([0, 1520, W, H], fill=(125, 95, 60))
    for i in range(40):
        x = rnd.randint(0, W)
        y = rnd.randint(1370, 1600)
        for k in (-1, 0, 1):
            d.line([(x, y), (x + k * 12, y - 26)], fill=(95, 135, 60), width=4)
    for x, y, s in [(40, 1420, 1.3), (1030, 1430, 1.2)]:
        pino(d, x, y, s, (40, 85, 55))
    return img


def de_noche(img):
    n = paisaje(sol=False)
    n.alpha_composite(Image.new("RGBA", (W, H), (10, 20, 70, 175)))
    d = ImageDraw.Draw(n, "RGBA")
    rnd = random.Random(5)
    for _ in range(80):
        x, y = rnd.randint(0, W), rnd.randint(200, 800)
        r = rnd.choice([2, 2, 3, 4])
        d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 255, 230, 220))
    d.ellipse([780, 240, 920, 380], fill=(245, 245, 225))
    d.ellipse([825, 250, 945, 365], fill=(42, 50, 100))
    return n


def cueva_fondo():
    img = grad((40, 25, 20), (80, 55, 40))
    d = ImageDraw.Draw(img, "RGBA")
    rnd = random.Random(9)
    for _ in range(30):
        x, y = rnd.randint(-100, W), rnd.randint(200, 1300)
        r = rnd.randint(80, 220)
        c = rnd.randint(55, 95)
        d.ellipse([x - r, y - r * 0.7, x + r, y + r * 0.7], fill=(c + 20, c, c - 15, 120))
    d.rounded_rectangle([60, 520, W - 60, 1180], 160, fill=(150, 115, 85))
    for _ in range(25):
        x, y = rnd.randint(100, W - 100), rnd.randint(560, 1150)
        d.ellipse([x - 40, y - 15, x + 40, y + 15], fill=(135, 100, 75, 140))
    for x in range(0, W, 90):
        h = rnd.randint(80, 200)
        d.polygon([(x, 190), (x + 90, 190), (x + 45, 190 + h)], fill=(50, 32, 25))
    d.rectangle([0, 0, W, 195], fill=(50, 32, 25))
    pts = [(0, H)] + [(x, 1400 + 30 * math.sin(x / 70)) for x in range(0, W + 30, 30)] + [(W, H)]
    d.polygon(pts, fill=(70, 48, 35))
    return img


# ------------------------------------------------------------------ personajes
def seg(p, ang, l, mira):
    return (p[0] + math.sin(math.radians(ang)) * l * mira, p[1] + math.cos(math.radians(ang)) * l)


POSES = {
    "pie": dict(lean=0, piernas=[(8, 0), (-8, 0)], brazos=[(18, 18), (-18, -18)]),
}


def pose_andar(ph, amp=28, correr=False):
    s = math.sin(ph)
    a = amp * (1.6 if correr else 1)
    pa = (a * s, max(0, -s) * 50)
    pb = (-a * s, max(0, s) * 50)
    if correr:
        return dict(lean=14, piernas=[pa, pb], brazos=[(-50 * s, -50 * s + 90), (50 * s, 50 * s + 90)])
    return dict(lean=3, piernas=[pa, pb], brazos=[(-22 * s, -22 * s + 10), (22 * s, 22 * s + 10)])


def stick(d, x, y, s=1.0, pose=None, cara="feliz", t=0.0, sem=0, mira=1, sombrero=None, gafas=False, bob=True):
    pose = pose or POSES["pie"]
    s = s * K
    lw = int(15 * s)
    hip = (x, y - 168 * s - (abs(math.sin(t * 6 + sem)) * 6 * s if bob else 0))
    lean = pose.get("lean", 0)
    neck = seg(hip, 180 - lean, 140 * s, mira)
    puntos = {"hip": hip, "neck": neck}
    sh = seg(neck, -lean, 14 * s, mira)
    for i, (h, k) in enumerate(pose["piernas"]):
        kn = seg(hip, h, 86 * s, mira)
        ft = seg(kn, h - k, 84 * s, mira)
        d.line([hip, kn, ft], fill=NEGRO, width=lw, joint="curve")
        d.line([ft, (ft[0] + 18 * s * mira, ft[1])], fill=NEGRO, width=lw)
        puntos[f"pie{i}"] = ft
    d.line([hip, neck], fill=NEGRO, width=lw)
    for i, (a1, a2) in enumerate(pose["brazos"]):
        el = seg(sh, a1, 72 * s, mira)
        hd = seg(el, a2, 66 * s, mira)
        d.line([sh, el, hd], fill=NEGRO, width=lw, joint="curve")
        d.ellipse([hd[0] - 9 * s, hd[1] - 9 * s, hd[0] + 9 * s, hd[1] + 9 * s], fill=NEGRO)
        puntos[f"mano{i}"] = hd
    for p in [hip, neck]:
        d.ellipse([p[0] - lw / 2, p[1] - lw / 2, p[0] + lw / 2, p[1] + lw / 2], fill=NEGRO)
    r = 64 * s
    hc = seg(neck, 180 - lean, r - 4 * s, mira)
    d.ellipse([hc[0] - r, hc[1] - r, hc[0] + r, hc[1] + r], fill=BLANCO, outline=NEGRO, width=int(9 * s))
    puntos["cabeza"] = hc
    fx = hc[0] + 16 * s * mira
    fy = hc[1]
    parp = 1 - max(0, math.sin(t * 2.1 + sem * 1.7)) ** 40
    grande = cara in ("susto", "confuso")
    ew, eh = (12 if grande else 7) * s, (17 if grande else 12) * s * parp
    for ex in (fx - 22 * s, fx + 20 * s):
        if cara == "listo":
            d.chord([ex - 9 * s, fy - 16 * s, ex + 9 * s, fy + 4 * s], 0, 180, fill=NEGRO)
            d.line([(ex - 14 * s, fy - 10 * s), (ex + 12 * s, fy - 12 * s)], fill=NEGRO, width=int(5 * s))
        else:
            d.ellipse([ex - ew, fy - 14 * s - eh, ex + ew, fy - 14 * s + eh], fill=NEGRO)
            if grande:
                d.ellipse([ex - 3 * s, fy - 22 * s, ex + 3 * s, fy - 16 * s], fill=BLANCO)
    my = fy + 24 * s
    if cara == "feliz":
        d.arc([fx - 22 * s, my - 18 * s, fx + 22 * s, my + 10 * s], 20, 160, fill=NEGRO, width=int(6 * s))
    elif cara == "susto":
        d.ellipse([fx - 11 * s, my - 8 * s, fx + 11 * s, my + 16 * s], fill=NEGRO)
    elif cara == "frio":
        pts = [(fx - 22 * s + i * 8 * s, my + (5 if i % 2 else -5) * s) for i in range(7)]
        d.line(pts, fill=NEGRO, width=int(5 * s))
    elif cara == "listo":
        d.line([(fx - 14 * s, my + 4 * s), (fx + 16 * s, my - 6 * s)], fill=NEGRO, width=int(6 * s))
    elif cara == "confuso":
        d.line([(fx - 16 * s, my + 2 * s), (fx - 4 * s, my - 4 * s), (fx + 8 * s, my + 4 * s), (fx + 18 * s, my - 2 * s)], fill=NEGRO, width=int(5 * s))
    if gafas:
        for ex in (fx - 22 * s, fx + 20 * s):
            d.ellipse([ex - 17 * s, fy - 31 * s, ex + 17 * s, fy + 3 * s], outline=NEGRO, width=int(5 * s))
        d.line([(fx - 5 * s, fy - 14 * s), (fx + 3 * s, fy - 14 * s)], fill=NEGRO, width=int(5 * s))
    if sombrero == "explorador":
        d.chord([hc[0] - 70 * s, hc[1] - 120 * s, hc[0] + 70 * s, hc[1] - 10 * s], 180, 360, fill=(215, 190, 130), outline=NEGRO, width=int(6 * s))
        d.rounded_rectangle([hc[0] - 95 * s, hc[1] - 72 * s, hc[0] + 95 * s, hc[1] - 56 * s], 8, fill=(190, 165, 110), outline=NEGRO, width=int(5 * s))
    elif sombrero == "pelo":
        d.chord([hc[0] - r, hc[1] - r - 6 * s, hc[0] + r, hc[1] + r * 0.2], 190, 350, fill=(90, 55, 30), outline=NEGRO, width=int(6 * s))
    return puntos


def stick_rotado(frame, x, y, ang, **kw):
    tmp = Image.new("RGBA", (1600, 1600), (0, 0, 0, 0))
    stick(ImageDraw.Draw(tmp, "RGBA"), 800, 800, bob=False, **kw)
    tmp = tmp.rotate(ang, resample=3, center=(800, 800))
    frame.alpha_composite(tmp, (int(x - 800), int(y - 800)))


def lanza(d, a, ang, l=260):
    b = (a[0] + math.cos(ang) * l, a[1] + math.sin(ang) * l)
    c = (a[0] - math.cos(ang) * l * 0.3, a[1] - math.sin(ang) * l * 0.3)
    d.line([c, b], fill=(110, 70, 40), width=9)
    px, py = -math.sin(ang), math.cos(ang)
    tip = (b[0] + math.cos(ang) * 50, b[1] + math.sin(ang) * 50)
    d.polygon([tip, (b[0] + px * 16, b[1] + py * 16), (b[0] - px * 16, b[1] - py * 16)], fill=(120, 120, 130), outline=NEGRO)


def mamut(d, x, y, s, t, mira=-1, ph=0.0, rugido=0.0, mono=None, cara="normal"):
    if mono is None:
        s = s * KM
    piel = mono or (125, 78, 50)
    osc = mono or (95, 55, 35)
    cy = y - 260 * s
    for i, dx in enumerate([-120, -60, 70, 130]):
        sw = math.sin(ph + i * math.pi / 2) * 18 * s
        lx = x + dx * s * mira + sw
        d.rounded_rectangle([lx - 32 * s, cy + 40 * s, lx + 32 * s, y], 22 * s, fill=osc if i % 2 else piel)
    d.ellipse([x - 190 * s, cy - 150 * s, x + 190 * s, cy + 120 * s], fill=piel)
    d.ellipse([x - 120 * s * mira - 90 * s, cy - 190 * s, x - 120 * s * mira + 90 * s, cy - 40 * s], fill=piel)
    if mono is None:
        for i in range(14):
            fx = x - 170 * s + i * 26 * s
            d.line([(fx, cy + 60 * s), (fx + 6 * s, cy + 125 * s)], fill=osc, width=int(8 * s))
    hx, hy = x + 175 * s * mira, cy - 70 * s
    d.ellipse([hx - 95 * s, hy - 95 * s, hx + 95 * s, hy + 95 * s], fill=piel)
    d.ellipse([hx - 40 * s * mira - 50 * s, hy - 60 * s, hx - 40 * s * mira + 50 * s, hy + 60 * s], fill=osc)
    sway = math.sin(t * 2.5) * 12
    alza = rugido
    pts = []
    for k in range(9):
        f = k / 8
        ang = math.radians(10 + sway + f * (40 - 230 * alza))
        px = hx + 70 * s * mira + math.sin(ang) * 170 * s * f * mira
        py = hy + 30 * s + math.cos(ang) * 170 * s * f
        pts.append((px, py))
    d.line(pts, fill=piel, width=int(46 * s), joint="curve")
    if mono is None:
        d.arc([hx + 10 * s * mira - 90 * s, hy + 10 * s, hx + 10 * s * mira + 90 * s, hy + 150 * s],
              (200 if mira < 0 else -20), (300 if mira < 0 else 80), fill=(245, 240, 220), width=int(16 * s))
        ex = hx + 35 * s * mira
        d.ellipse([ex - 11 * s, hy - 35 * s, ex + 11 * s, hy - 13 * s], fill=NEGRO)
        if cara == "susto":
            d.ellipse([ex - 18 * s, hy - 42 * s, ex + 18 * s, hy - 6 * s], outline=BLANCO, width=int(5 * s))
        elif rugido > 0.3:
            d.line([(ex - 25 * s, hy - 55 * s - 10 * s * mira), (ex + 25 * s, hy - 55 * s + 10 * s * mira)], fill=NEGRO, width=int(8 * s))


def dino(d, x, y, s, col=(90, 70, 90)):
    d.ellipse([x - 120 * s, y - 120 * s, x + 120 * s, y], fill=col)
    d.line([(x + 80 * s, y - 80 * s), (x + 150 * s, y - 260 * s), (x + 190 * s, y - 280 * s)], fill=col, width=int(36 * s), joint="curve")
    d.ellipse([x + 170 * s, y - 300 * s, x + 230 * s, y - 262 * s], fill=col)
    d.line([(x - 100 * s, y - 60 * s), (x - 250 * s, y - 20 * s)], fill=col, width=int(28 * s))
    for dx in (-70, -30, 40, 80):
        d.rectangle([x + dx * s - 14 * s, y - 40 * s, x + dx * s + 14 * s, y + 40 * s], fill=col)


def fuego(d, x, y, k, t):
    for a in (-0.4, 0.4):
        d.line([(x - math.cos(a) * 90, y + math.sin(a) * 25), (x + math.cos(a) * 90, y - math.sin(a) * 25)], fill=(100, 60, 30), width=24)
    if k <= 0:
        return
    for capa, (col, esc) in enumerate([((230, 60, 20), 1.0), ((255, 150, 30), 0.7), ((255, 230, 120), 0.4)]):
        pts = []
        n = 9
        for i in range(n + 1):
            f = i / n
            px = x - 80 * esc * k + f * 160 * esc * k
            alt = (math.sin(f * math.pi) * 230 + math.sin(t * 13 + i * 2.1 + capa) * 35) * esc * k
            pts.append((px, y - alt if i % 2 else y - alt * 0.55))
        pts += [(x + 80 * esc * k, y), (x - 80 * esc * k, y)]
        d.polygon(pts, fill=col)


_GLOW = {}


def brillo(frame, x, y, k, col=(255, 150, 50), r=520):
    key = (r, col)
    if key not in _GLOW:
        g = Image.new("RGBA", (r * 2, r * 2), (0, 0, 0, 0))
        ImageDraw.Draw(g).ellipse([r * 0.3, r * 0.3, r * 1.7, r * 1.7], fill=(*col, 150))
        _GLOW[key] = g.filter(ImageFilter.GaussianBlur(r // 4))
    g = _GLOW[key]
    if k < 0.98:
        a = g.getchannel("A").point(lambda v: int(v * k))
        g = g.copy()
        g.putalpha(a)
    frame.alpha_composite(g, (int(x - r), int(y - r)))


def mano_pintada(d, x, y, s, col):
    d.ellipse([x - 32 * s, y - 20 * s, x + 32 * s, y + 45 * s], fill=col)
    for i, (ang, l) in enumerate([(-60, 55), (-20, 75), (0, 82), (20, 75), (45, 60)]):
        a = math.radians(ang - 90)
        bx, by = x + math.cos(a) * 20 * s, y + math.sin(a) * 10 * s
        d.line([(bx, by), (bx + math.cos(a) * l * s, by + math.sin(a) * l * s)], fill=col, width=int(17 * s))


def movil(d, x, y, s, ang=0.0, pintado=False):
    col = OCRE if pintado else NEGRO
    if pintado:
        d.rounded_rectangle([x - 60 * s, y - 110 * s, x + 60 * s, y + 110 * s], 18 * s, outline=col, width=int(10 * s))
        d.rectangle([x - 40 * s, y - 80 * s, x + 40 * s, y + 70 * s], outline=col, width=int(5 * s))
        d.ellipse([x - 9 * s, y + 82 * s, x + 9 * s, y + 100 * s], fill=col)
    else:
        d.rounded_rectangle([x - 26 * s, y - 46 * s, x + 26 * s, y + 46 * s], 8 * s, fill=(240, 200, 30), outline=NEGRO, width=int(4 * s))
        d.rounded_rectangle([x - 20 * s, y - 38 * s, x + 20 * s, y + 38 * s], 5 * s, fill=(30, 35, 50))


def tarjeta_movil(frame, k, fase2):
    if k <= 0:
        return
    img = Image.new("RGBA", (560, 900), (0, 0, 0, 0))
    d = ImageDraw.Draw(img, "RGBA")
    d.rounded_rectangle([0, 0, 560, 900], 70, fill=(240, 200, 30), outline=NEGRO, width=10)
    d.rounded_rectangle([28, 28, 532, 872], 50, fill=(20, 24, 40))
    d.text((280, 110), "07:42", font=F(BLACK, 96), fill=BLANCO, anchor="mm")
    d.rounded_rectangle([60, 230, 500, 380], 30, fill=(60, 30, 40))
    d.text((280, 280), "✕ SIN COBERTURA", font=F(BLACK, 40), fill=(255, 90, 90), anchor="mm")
    d.text((280, 335), "0 redes disponibles", font=F(XBOLD, 30), fill=BLANCO, anchor="mm")
    if fase2:
        d.rounded_rectangle([60, 430, 500, 700], 30, fill=(255, 210, 40))
        d.text((280, 500), "AÑO", font=F(BLACK, 50), fill=NEGRO, anchor="mm")
        d.text((280, 590), "50.000 a.C.", font=F(BLACK, 76), fill=(200, 20, 30), anchor="mm")
        d.text((280, 660), "(antes de Cristo)", font=F(XBOLD, 28), fill=NEGRO, anchor="mm")
    s = max(k, 0.05)
    img = img.resize((int(560 * s * 0.9), int(900 * s * 0.9))).rotate(-5 + 5 * k, resample=3, expand=True)
    frame.alpha_composite(img, (int(720 - img.width / 2), int(820 - img.height / 2)))


def sello(frame, txt, k, y=420, col=(220, 30, 40), size=96):
    if k <= 0:
        return
    f = F(BLACK, size)
    tmp = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
    tw = tmp.textlength(txt, font=f)
    img = Image.new("RGBA", (int(tw + 80), int(size * 1.8)), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([4, 4, img.width - 4, img.height - 4], 24, fill=(255, 255, 255, 235), outline=col, width=10)
    d.text((img.width / 2, img.height / 2), txt, font=f, fill=col, anchor="mm")
    esc = (1 + 1.2 * (1 - eo(k))) * min(1.0, (W - 60) / img.width)
    img = img.resize((max(1, int(img.width * esc)), max(1, int(img.height * esc)))).rotate(-6, resample=3, expand=True)
    frame.alpha_composite(img, (int(W / 2 - img.width / 2), int(y - img.height / 2)))


# ------------------------------------------------------------------ escenas
FONDOS = {}


def esc_despertar(frame, p, e, ctx):
    t = ctx["t"]
    frame.alpha_composite(FONDOS["dia"])
    d = ImageDraw.Draw(frame, "RGBA")
    if p < 0.3:
        ang = -90 * (1 - eo(cl((p - 0.18) / 0.12)))
        stick_rotado(frame, 180, SUELO - 20, ang, cara="feliz" if p > 0.2 else "listo", t=t, sombrero="pelo")
        if p < 0.2:
            for i in range(3):
                f = (t * 0.7 + i / 3) % 1
                texto(d, (520 + f * 120, 1300 - f * 220 - i * 10), "Z", int(40 + 40 * f), BLANCO, stroke=5)
    else:
        arriba = eo(cl((p - 0.3) / 0.08))
        pose = dict(lean=0, piernas=[(8, 0), (-8, 0)], brazos=[(18 + 110 * arriba, 18 + 150 * arriba), (-18, -18)])
        cara = "susto" if p > 0.62 else "feliz"
        pts = stick(d, 230, SUELO, 1.0, pose, cara=cara, t=t, sombrero="pelo")
        movil(d, pts["mano0"][0], pts["mano0"][1] - 20, 1.0)
        tarjeta_movil(frame, eb(cl((p - 0.38) / 0.12)), p > 0.62)
    if p < 0.3:
        pildora(d, W / 2, 360, "ESTE ES PALITO", int(64 * max(eb(cl(p / 0.12)), .05)), AMARILLO, NEGRO)


def esc_dinos(frame, p, e, ctx):
    t = ctx["t"]
    frame.alpha_composite(FONDOS["dia"])
    d = ImageDraw.Draw(frame, "RGBA")
    if p < 0.55:
        dino(d, 640, 1080 + math.sin(t * 3) * 3, 0.55)
        kx = eb(cl((p - 0.1) / 0.1))
        if kx > 0:
            w = 120 * kx
            for sgn in (-1, 1):
                d.line([(700 - w, 1000 - w * sgn), (700 + w, 1000 + w * sgn)], fill=(220, 20, 30), width=26)
        sello(frame, "NO HAY DINOSAURIOS", cl((p - 0.1) / 0.12), y=400, size=72)
        if p > 0.25:
            k = eb(cl((p - 0.25) / 0.12))
            pildora(d, W / 2, 560, "se extinguieron 66 millones de años antes", int(36 * max(k, .05)), NEGRO, AMARILLO)
        pose = dict(lean=5, piernas=[(8, 0), (-8, 0)], brazos=[(120, 125), (-18, -18)])
        stick(d, 220, SUELO, 1.0, pose, cara="feliz" if p < 0.12 else "listo", t=t, sombrero="pelo")
    else:
        k = eo(cl((p - 0.55) / 0.35))
        mx = W + 400 - 560 * k
        walking = k < 0.99
        stick(d, 200, SUELO, 1.0, dict(lean=-8, piernas=[(8, 0), (-8, 0)], brazos=[(150, 170), (140, 160)]),
              cara="susto", t=t, sombrero="pelo")
        mamut(d, mx, SUELO + 10, 1.0, t, mira=-1, ph=t * 6 if walking else 0)
        if p > 0.72:
            texto(d, (W / 2, 420), "¡MAMUTS!", int(150 * max(eb(cl((p - 0.72) / 0.12)), .05)), AMARILLO, stroke=12)


def esc_fuego(frame, p, e, ctx):
    t = ctx["t"]
    frame.alpha_composite(FONDOS["noche"])
    fk = eo(cl((p - 0.74) / 0.12))
    if fk > 0:
        frame.alpha_composite(Image.new("RGBA", (W, H), (255, 120, 30, int(45 * fk))))
        brillo(frame, 760, 1500, fk)
    d = ImageDraw.Draw(frame, "RGBA")
    for i in range(14):
        x = 760 + (i % 7) * 25 - 70
        d.line([(x, 1545), (x + (i % 3 - 1) * 20, 1510)], fill=(220, 190, 90), width=5)
    fuego(d, 760, 1545, fk, t)
    if p < 0.35:
        jx = math.sin(t * 60) * 6
        stick(d, 330 + jx, SUELO, 1.0, dict(lean=6, piernas=[(6, 10), (-6, 10)], brazos=[(40, -80), (35, -85)]),
              cara="frio", t=t, sombrero="pelo")
        for i in range(2):
            f = (t * 0.8 + i / 2) % 1
            d.ellipse([450 + f * 60, 1000 - f * 80, 490 + f * 90, 1030 - f * 80], fill=(255, 255, 255, int(150 * (1 - f))))
        if p > 0.15:
            k = eb(cl((p - 0.15) / 0.12))
            texto(d, (W / 2, 400), "¿FUEGO SIN", int(100 * max(k, .05)), BLANCO, stroke=9)
            texto(d, (W / 2, 510), "MECHERO?", int(120 * max(k, .05)), AMARILLO, stroke=10)
    else:
        golpe = math.sin(t * 14)
        pose = dict(lean=12, piernas=[(30, 70), (-10, 40)], brazos=[(70, 100 + 25 * golpe), (60, 80 - 25 * golpe)])
        cara = "feliz" if fk > 0.3 else "listo"
        pts = stick(d, 330, SUELO, 1.0, pose, cara=cara, t=t, sombrero="pelo")
        a, b = pts["mano0"], pts["mano1"]
        d.polygon([(a[0] - 22, a[1] - 10), (a[0] + 6, a[1] - 26), (a[0] + 26, a[1] + 4), (a[0] - 4, a[1] + 22)], fill=(225, 185, 60), outline=NEGRO)
        d.polygon([(b[0] - 24, b[1]), (b[0], b[1] - 24), (b[0] + 22, b[1] + 6), (b[0] - 6, b[1] + 22)], fill=(150, 150, 160), outline=NEGRO)
        if p < 0.8 and abs(golpe) > 0.85:
            rnd = random.Random(int(t * 30))
            mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
            for _ in range(14):
                ang = rnd.uniform(-0.2, 1.7)
                l = rnd.uniform(40, 160)
                d.line([(mx, my), (mx + math.cos(ang) * l, my + math.sin(ang) * l)], fill=(255, 230, 90), width=4)
        if 0.35 < p < 0.74:
            k = eb(cl((p - 0.38) / 0.1))
            pildora(d, 300, 400, "PIRITA", int(56 * max(k, .05)), (225, 185, 60), NEGRO)
            k2 = eb(cl((p - 0.5) / 0.1))
            if k2 > 0:
                texto(d, (W / 2, 400), "+", int(80 * k2) + 1, BLANCO, stroke=6)
                pildora(d, 780, 400, "SÍLEX", int(56 * max(k2, .05)), (170, 170, 180), NEGRO)
        if fk > 0:
            texto(d, (W / 2, 450), "¡FUEGO!", int(150 * max(eb(cl((p - 0.8) / 0.1)), .05)), (255, 150, 40), stroke=12)


def esc_caza(frame, p, e, ctx):
    t = ctx["t"]
    frame.alpha_composite(FONDOS["dia"])
    d = ImageDraw.Draw(frame, "RGBA")
    rug = eo(cl((p - 0.18) / 0.06)) * (1 - cl((p - 0.38) / 0.06))
    grupo = p > 0.45
    mamut(d, 800, SUELO + 10, 1.0, t, mira=-1, rugido=rug, cara="susto" if grupo else "normal")
    if p < 0.3:
        x = 100 + 160 * eo(cl(p / 0.2))
        pts = stick(d, x, SUELO, 1.0, pose_andar(t * 8) if p < 0.2 else dict(lean=0, piernas=[(15, 0), (-15, 0)], brazos=[(80, 90), (-18, -18)]),
                    cara="listo" if p < 0.2 else "susto", t=t, sombrero="pelo")
        lanza(d, pts["mano0"], -0.15)
        if rug > 0.5:
            texto(d, (W / 2, 420), "¡SUICIDIO!", 130, (230, 40, 40), stroke=11)
    elif p < 0.45:
        k = cl((p - 0.3) / 0.15)
        stick(d, 260 - 560 * k, SUELO, 1.0, pose_andar(t * 16, correr=True), cara="susto", t=t, mira=-1, sombrero="pelo")
    else:
        k = eo(cl((p - 0.45) / 0.2))
        filas = [(0.0, 0.75, SUELO - 70), (0.2, 0.95, SUELO + 10)]
        for fi, (desf, s, yb) in enumerate(filas):
            for j in range(2):
                x = -300 + (110 + j * 190 + fi * 90) * k + 300 * k
                pts = stick(d, x, yb, s, pose_andar(t * 8 + j + fi) if k < 0.99 else dict(lean=10, piernas=[(25, 0), (-15, 0)], brazos=[(70, 60), (-10, -10)]),
                            cara="listo", t=t, sem=j + fi * 3, sombrero="pelo" if (j + fi) % 2 == 0 else None)
                lanza(d, pts["mano0"], -0.35 + 0.05 * math.sin(t * 5 + j))
        cartel_k = eb(cl((p - 0.45) / 0.12))
        texto(d, (W / 2, 400), "EN GRUPO", int(130 * max(cartel_k, .05)), AMARILLO, stroke=11)
        for i, (txt, col) in enumerate([("CARNE", (220, 70, 70)), ("PIEL", (170, 120, 70)), ("HUESOS", (235, 235, 225))]):
            ki = eb(cl((p - 0.75 - i * 0.06) / 0.08))
            if ki > 0:
                pildora(d, 210 + i * 330, 560, txt, int(52 * max(ki, .05)), col, NEGRO)


def pinturas(d, p_mamut, p_manos, extra=1.0):
    if p_mamut > 0:
        col = (*OCRE, int(230 * p_mamut))
        mamut(d, 560, 1100, 0.75, 0, mira=-1, mono=col)
    for i, (x, y, s) in enumerate([(200, 690, 1.0), (320, 630, 0.9), (460, 650, 0.85)]):
        k = cl(p_manos * 3 - i)
        if k > 0:
            mano_pintada(d, x, y, s, (*OCRE, int(220 * k)))
    if extra > 0:
        for i in range(6):
            d.ellipse([150 + i * 28, 1110, 168 + i * 28, 1128], fill=(*OCRE, int(200 * extra)))


def esc_cueva(frame, p, e, ctx):
    t = ctx["t"]
    frame.alpha_composite(FONDOS["cueva"])
    d = ImageDraw.Draw(frame, "RGBA")
    pinturas(d, eo(cl((p - 0.15) / 0.25)), cl((p - 0.05) / 0.3), cl((p - 0.35) / 0.1))
    fl = 0.85 + 0.15 * math.sin(t * 11)
    brillo(frame, 880, 1500, fl)
    d = ImageDraw.Draw(frame, "RGBA")
    fuego(d, 880, 1545, 0.9, t)
    pint = math.sin(t * 7)
    pts = stick(d, 330, SUELO, 1.0, dict(lean=-4, piernas=[(8, 0), (-8, 0)], brazos=[(150 + 10 * pint, 165 + 15 * pint), (-18, -18)]),
                cara="feliz", t=t, sombrero="pelo")
    if p > 0.5:
        sello(frame, "+40.000 AÑOS", cl((p - 0.5) / 0.12), y=400, col=OCRE, size=100)
    if p > 0.78:
        k = eb(cl((p - 0.78) / 0.1))
        pildora(d, W / 2, 1290, "¡y varias están en ESPAÑA!", int(54 * max(k, .05)), (200, 20, 40), AMARILLO)


def esc_final(frame, p, e, ctx):
    t = ctx["t"]
    frame.alpha_composite(FONDOS["cueva"])
    d = ImageDraw.Draw(frame, "RGBA")
    if p < 0.3:
        pinturas(d, 1, 1, 1)
        k = cl(p / 0.25)
        img = Image.new("RGBA", (300, 300), (0, 0, 0, 0))
        movil(ImageDraw.Draw(img, "RGBA"), 150, 150, 1.0, pintado=True)
        img = img.crop((0, 0, 300, max(1, int(300 * k))))
        frame.alpha_composite(img, (740, 600))
        brillo(frame, 880, 1500, 0.9)
        d = ImageDraw.Draw(frame, "RGBA")
        fuego(d, 880, 1545, 0.9, t)
        pint = math.sin(t * 9)
        stick(d, 560, SUELO, 1.0, dict(lean=-4, piernas=[(8, 0), (-8, 0)], brazos=[(155 + 12 * pint, 170 + 15 * pint), (-18, -18)]),
              cara="listo", t=t, sombrero="pelo")
        return
    frame.alpha_composite(Image.new("RGBA", (W, H), (0, 0, 0, 150)))
    d = ImageDraw.Draw(frame, "RGBA")
    pinturas(d, 0.6, 0.6, 0.6)
    movil(d, 890, 750, 1.0, pintado=True)
    beam = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(beam).polygon([(420, 1000), (760, 580), (1030, 700)], fill=(255, 250, 200, 70))
    frame.alpha_composite(beam)
    d = ImageDraw.Draw(frame, "RGBA")
    pts = stick(d, 240, SUELO, 1.0, dict(lean=-6, piernas=[(8, 0), (-8, 0)], brazos=[(130, 130), (60, -60)]),
                cara="confuso", t=t, sombrero="explorador", gafas=True)
    m = pts["mano0"]
    d.rounded_rectangle([m[0] - 15, m[1] - 30, m[0] + 15, m[1] + 30], 6, fill=(60, 60, 70), outline=NEGRO, width=3)
    for i in range(3):
        f = (t * 0.8 + i / 3) % 1
        texto(d, (120 + i * 80, 860 - f * 120), "?", int(60 + 30 * f), AMARILLO, stroke=6)
    if p < 0.4:
        flash = 1 - cl((p - 0.3) / 0.1)
        frame.alpha_composite(Image.new("RGBA", (W, H), (255, 255, 255, int(255 * flash))))
    d = ImageDraw.Draw(frame, "RGBA")
    k = eb(cl((p - 0.32) / 0.1))
    texto(d, (W / 2, 330), "50.000 AÑOS", int(100 * max(k, .05)), AMARILLO, stroke=9)
    texto(d, (W / 2, 440), "DESPUÉS…", int(90 * max(k, .05)), BLANCO, stroke=8)
    if p > 0.62:
        k2 = eb(cl((p - 0.62) / 0.12))
        img = Image.new("RGBA", (W, 240), (0, 0, 0, 0))
        di = ImageDraw.Draw(img)
        di.rounded_rectangle([150, 20, W - 150, 220], 50, fill=(230, 30, 50, 240), outline=BLANCO, width=6)
        di.text((W / 2, 85), "¿QUIERES LA PARTE 2?", font=F(BLACK, 54), fill=BLANCO, anchor="mm")
        di.text((W / 2, 160), "comenta «PARTE 2»", font=F(XBOLD, 46), fill=AMARILLO, anchor="mm")
        img = img.rotate(-3 * k2, resample=3).resize((W, max(1, int(240 * max(k2, .05)))))
        frame.alpha_composite(img, (0, 1240))


ESC = {"despertar": esc_despertar, "dinos": esc_dinos, "fuego": esc_fuego, "caza": esc_caza,
       "cueva": esc_cueva, "final": esc_final}


def main():
    gc.ETIQUETA[0], gc.ETIQUETA[1] = "HISTORIA", (240, 150, 40)
    FONDOS["dia"] = paisaje()
    FONDOS["noche"] = de_noche(FONDOS["dia"])
    FONDOS["cueva"] = cueva_fondo()
    segs, pcms, t = [], [], 0.0
    for e in ESCENAS:
        mp3, pal = asyncio.run(gs._tts(e["voz"], "es-ES-AlvaroNeural", "+10%", "+0Hz"))
        pcm = gs.mp3_a_pcm(mp3)
        nz = np.nonzero(np.abs(pcm) > 0.01)[0]
        pcm = pcm[: nz[-1] + int(0.05 * SR)] if len(nz) else pcm
        dur = len(pcm) / SR + 0.35
        segs.append({**e, "ini": t, "fin": t + dur, "pal": [(t + a, t + b, w) for a, b, w in pal]})
        pcms.append(np.concatenate([pcm, np.zeros(int(dur * SR) - len(pcm), np.float32)]))
        t += dur
        print(f"  {e['tipo']}: {dur:.1f}s")
    total = t + 0.4
    voz = np.concatenate(pcms + [np.zeros(int(0.4 * SR), np.float32)])
    voz = voz / (np.abs(voz).max() + 1e-6) * 0.95
    sfx = np.zeros_like(voz)

    def poner(snd, seg_, gain=1.0):
        i0 = max(0, int(seg_ * SR))
        x = snd[: max(0, len(sfx) - i0)]
        sfx[i0:i0 + len(x)] += x * gain

    S = {s["tipo"]: s for s in segs}

    def at(tipo, frac):
        s = S[tipo]
        return s["ini"] + frac * (s["fin"] - s["ini"])

    rng = np.random.default_rng(4)
    n = int(0.3 * SR)
    tt = np.arange(n) / SR
    golpe = rng.standard_normal(n) * np.exp(-tt * 40) * 0.6
    n2 = int(1.2 * SR)
    t2 = np.arange(n2) / SR
    rugido = (np.sin(2 * np.pi * (90 + 30 * np.sin(2 * np.pi * 7 * t2)) * t2) * 0.5 + rng.standard_normal(n2) * 0.15) * np.minimum(1, t2 * 8) * np.exp(-t2 * 1.5)
    n3 = int(2.0 * SR)
    fuego_snd = rng.standard_normal(n3) * 0.08 * np.minimum(1, np.arange(n3) / SR * 2)
    for i in range(0, n3, int(0.07 * SR)):
        if rng.random() < 0.5:
            fuego_snd[i:i + 200] += rng.standard_normal(200) * 0.4 * np.exp(-np.arange(200) / 40)
    sello_snd = np.sin(2 * np.pi * 110 * tt) * np.exp(-tt * 18) * 0.9
    flash = np.sin(2 * np.pi * (300 + 1500 * t2) * t2) * np.exp(-t2 * 3) * 0.2
    pasos = np.sin(2 * np.pi * 55 * tt) * np.exp(-tt * 15) * 0.9
    for s in segs[1:]:
        poner(gs.whoosh(), s["ini"] - 0.15, 0.6)
    poner(gs.pop(), at("despertar", 0.38), 1.0)
    poner(sello_snd, at("despertar", 0.62), 1.2)
    poner(sello_snd, at("dinos", 0.1), 1.2)
    for i in range(5):
        poner(pasos, at("dinos", 0.58 + i * 0.07), 1.0)
    fd = S["fuego"]["fin"] - S["fuego"]["ini"]
    tg = S["fuego"]["ini"] + 0.35 * fd
    while tg < S["fuego"]["ini"] + 0.78 * fd:
        poner(golpe, tg, 0.9)
        tg += math.pi / 14
    poner(fuego_snd, at("fuego", 0.76), 1.0)
    poner(rugido, at("caza", 0.18), 1.3)
    poner(sello_snd, at("cueva", 0.5), 1.0)
    poner(flash, at("final", 0.3), 1.0)
    for i in range(3):
        poner(gs.pop(), at("caza", 0.75 + i * 0.06), 0.8)
    mus = gs.musica(len(voz) / SR + 0.1)[: len(voz)] * 0.8
    mezcla = np.clip(voz + sfx + mus, -1, 1)
    wav = SALIDA / "stickman_prehistoria.wav"
    with wave.open(str(wav), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes((mezcla * 32767).astype(np.int16).tobytes())

    mp4 = SALIDA / "stickman_prehistoria.mp4"
    ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                           "-r", str(FPS), "-i", "pipe:0", "-i", str(wav), "-c:v", "libx264", "-preset", "medium",
                           "-crf", "19", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-shortest",
                           "-movflags", "+faststart", str(mp4)], stdin=subprocess.PIPE)
    ctx = {}
    for fi in range(int(total * FPS)):
        tt_ = fi / FPS
        s = next((x for x in segs if x["ini"] <= tt_ < x["fin"]), segs[-1])
        p = min(1.0, (tt_ - s["ini"]) / (s["fin"] - s["ini"]))
        ctx["t"] = tt_
        frame = Image.new("RGBA", (W, H), (0, 0, 0, 255))
        ESC[s["tipo"]](frame, p, s, ctx)
        shake = (s["tipo"] == "caza" and 0.18 < p < 0.3) or (s["tipo"] == "despertar" and 0.62 < p < 0.66)
        if shake:
            dx = int(math.sin(tt_ * 90) * 18)
            frame = frame.transform(frame.size, Image.AFFINE, (1, 0, dx, 0, 1, 0))
        cabecera(frame, tt_ / total)
        subtitulo(frame, s["pal"], tt_)
        ff.stdin.write(frame.convert("RGB").tobytes())
    ff.stdin.close()
    ff.wait()
    wav.unlink()
    print("Listo:", mp4)


if __name__ == "__main__":
    os.environ.setdefault("SSL_CERT_FILE", "/root/.ccr/ca-bundle.crt")
    main()
