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
        col = (245, 240, 220)
        tusk = [(hx + (20 + 60 * f) * s * mira, hy + (40 + 110 * math.sin(f * 2.2)) * s) for f in [k / 8 for k in range(9)]]
        tusk += [(hx + (80 + 50 * f) * s * mira, hy + (40 + 110 * math.sin(2.2) - 90 * f) * s) for f in [k / 6 for k in range(1, 7)]]
        d.line(tusk, fill=(60, 50, 40), width=int(24 * s), joint="curve")
        d.line(tusk, fill=col, width=int(16 * s), joint="curve")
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



# ------------------------------------------------------------------ escenas
FONDOS = {}

ESCENAS = [
    {"tipo": "teaser", "voz": "Palito está a un metro de que lo aplaste un mamut. ¿Cómo ha llegado hasta aquí?"},
    {"tipo": "gancho", "voz": "Hace tres horas, se despertó cincuenta mil años en el pasado. Misión: sobrevivir una noche. Si falla… no vuelve a casa."},
    {"tipo": "frio", "voz": "Pero el sol se esconde, y la temperatura cae en picado. Sin fuego, Palito no llega a mañana."},
    {"tipo": "fuego", "voz": "Coge dos piedras, pirita y sílex, y las golpea. Nada. Otra vez. Nada. Última oportunidad… ¡Fuego!"},
    {"tipo": "hambre", "voz": "Pero ahora le ruge la tripa. Y la única comida que hay cerca… pesa seis toneladas."},
    {"tipo": "ataque", "voz": "Le tira una lanza… y rebota. Mala idea. ¡Corre, Palito!"},
    {"tipo": "persecucion", "voz": "¡Lo tiene encima! ¡Una cueva! ¡Salta!"},
    {"tipo": "cueva", "voz": "El mamut no cabe. ¡Salvado! Enciende una antorcha, y en la pared hay pinturas, como las de las cuevas de España. Pero de repente… algo respira en la oscuridad. Parte dos, muy pronto."},
]


def _norm(w):
    import unicodedata
    w = "".join(c for c in unicodedata.normalize("NFD", w.lower()) if unicodedata.category(c) != "Mn")
    return "".join(c for c in w if c.isalnum())


def tpal(e, palabra, n=0, defecto=0.5):
    """Fracción p (0-1) de la escena en la que empieza la n-ésima aparición de `palabra`."""
    obj = _norm(palabra)
    hits = [a for a, b, w in e["pal"] if _norm(w) == obj]
    if len(hits) <= n:
        return defecto
    return (hits[n] - e["ini"]) / (e["fin"] - e["ini"])


_VIG = {}


def vineta(col, k):
    if k <= 0:
        return None
    if col not in _VIG:
        yy, xx = np.mgrid[0:H, 0:W]
        dd = np.sqrt(((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2)
        a = (np.clip((dd - 0.75) / 0.6, 0, 1) ** 1.6 * 200).astype(np.uint8)
        img = Image.new("RGBA", (W, H), (*col, 0))
        img.putalpha(Image.fromarray(a, "L"))
        _VIG[col] = img
    v = _VIG[col]
    if k < 0.99:
        v = v.copy()
        v.putalpha(v.getchannel("A").point(lambda x: int(x * k)))
    return v


def nieve(d, t, k, n=70):
    if k <= 0:
        return
    rnd = random.Random(11)
    for i in range(int(n * k)):
        x0, vel, r = rnd.uniform(0, W), rnd.uniform(120, 260), rnd.choice([3, 4, 5, 6])
        y = (rnd.uniform(0, H) + t * vel) % H
        x = x0 + math.sin(t * 1.5 + i) * 25
        d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 255, 255, 220))


def hud(ui, calor, comida, k, t):
    if k <= 0:
        return
    d = ImageDraw.Draw(ui, "RGBA")
    y0 = 215
    for i, (nombre, v, col) in enumerate([("CALOR", calor, (255, 120, 40)), ("COMIDA", comida, (110, 210, 80))]):
        y = y0 + i * 62
        x0 = 60 - (1 - k) * 600
        d.rounded_rectangle([x0, y, x0 + 470, y + 48], 24, fill=(10, 10, 20, 200), outline=BLANCO, width=3)
        d.text((x0 + 20, y + 24), nombre, font=F(BLACK, 28), fill=BLANCO, anchor="lm")
        bx = x0 + 165
        d.rounded_rectangle([bx, y + 12, bx + 285, y + 36], 12, fill=(60, 60, 70))
        c = col
        if v < 0.3 and math.sin(t * 14) > 0:
            c = (255, 40, 40)
        if v > 0.02:
            d.rounded_rectangle([bx, y + 12, bx + 285 * v, y + 36], 12, fill=c)


def camara(img, z, fx, fy, sx=0.0, sy=0.0):
    if z <= 1.001 and not sx and not sy:
        return img
    z = max(z, 1.04 if (sx or sy) else z)
    w, h = W / z, H / z
    x0 = min(max(fx - w / 2 + sx, 0), W - w)
    y0 = min(max(fy - h / 2 + sy, 0), H - h)
    return img.resize((W, H), Image.BILINEAR, box=(x0, y0, x0 + w, y0 + h))


def lineas_vel(d, t, k, dirx=1):
    rnd = random.Random(int(t * 12))
    for _ in range(int(18 * k)):
        y = rnd.uniform(250, 1600)
        x = rnd.uniform(-200, W)
        l = rnd.uniform(150, 400)
        d.line([(x, y), (x + l * dirx, y)], fill=(255, 255, 255, 120), width=rnd.choice([3, 4, 6]))


def chispas(d, x, y, n, sem, alcance=150):
    rnd = random.Random(sem)
    for _ in range(n):
        ang = rnd.uniform(-math.pi, 0.4)
        l = rnd.uniform(30, alcance)
        d.line([(x, y), (x + math.cos(ang) * l, y + math.sin(ang) * l)], fill=(255, 230, 90), width=4)


def piedras(d, a, b):
    d.polygon([(a[0] - 22, a[1] - 10), (a[0] + 6, a[1] - 26), (a[0] + 26, a[1] + 4), (a[0] - 4, a[1] + 22)], fill=(225, 185, 60), outline=NEGRO)
    d.polygon([(b[0] - 24, b[1]), (b[0], b[1] - 24), (b[0] + 22, b[1] + 6), (b[0] - 6, b[1] + 22)], fill=(150, 150, 160), outline=NEGRO)


def esc_gancho(fr, ui, p, e, ctx):
    t = ctx["t"]
    fr.alpha_composite(FONDOS["dia"])
    d = ImageDraw.Draw(fr, "RGBA")
    pose = dict(lean=0, piernas=[(8, 0), (-8, 0)], brazos=[(128, 168), (-18, -18)])
    pts = stick(d, 260, SUELO, 1.0, pose, cara="susto" if p > 0.06 else "listo", t=t, sombrero="pelo")
    movil(d, pts["mano0"][0], pts["mano0"][1] - 20, 1.0)
    m = tpal(e, "mision", defecto=0.42)
    kc = eb(cl(p / 0.05)) * (1 - eo(cl((p - m + 0.04) / 0.06)))
    tarjeta_movil(ui, kc, True)
    du = ImageDraw.Draw(ui, "RGBA")
    if p < 0.2:
        kr = 1 - cl((p - 0.12) / 0.08)
        du.polygon([(330, 1300), (390, 1260), (390, 1340)], fill=(255, 255, 255, int(255 * kr)))
        du.polygon([(390, 1300), (450, 1260), (450, 1340)], fill=(255, 255, 255, int(255 * kr)))
        texto(du, (700, 1300), "HACE 3 HORAS", 70, (255, 255, 255, int(255 * kr)), stroke=7)
        if p < 0.06:
            rnd = random.Random(int(ctx["t"] * 30))
            for _ in range(14):
                y = rnd.uniform(0, H)
                du.rectangle([0, y, W, y + rnd.uniform(4, 30)], fill=(255, 255, 255, rnd.randint(30, 110)))
    if p > m:
        k = eb(cl((p - m) / 0.1))
        texto(du, (W / 2, 470), "MISIÓN:", int(80 * max(k, .05)), BLANCO, stroke=8)
        sello(ui, "SOBREVIVIR 1 NOCHE", cl((p - m - 0.05) / 0.1), y=600, size=80)
    hk = eo(cl((p - m - 0.12) / 0.1))
    ctx["hud"] = (1.0, 0.7, hk)
    v = tpal(e, "falla", defecto=0.75)
    if p > v:
        ctx["vig"] = ((200, 0, 20), 0.6 + 0.3 * math.sin(t * 8))
        k = eb(cl((p - v) / 0.1))
        texto(du, (W / 2, 1300), "¿Y SI FALLA…?", int(80 * max(k, .05)), (255, 70, 70), stroke=8)
    ctx["cam"] = (1 + 0.35 * eo(cl((p - m) / 0.4)), pts["cabeza"][0] + 150, pts["cabeza"][1] + 420)


def esc_frio(fr, ui, p, e, ctx):
    t = ctx["t"]
    k = eo(cl(p / 0.45))
    fr.alpha_composite(Image.blend(FONDOS["dia"], FONDOS["noche"], k))
    d = ImageDraw.Draw(fr, "RGBA")
    temb = k * 7
    stick(d, 330 + math.sin(t * 60) * temb, SUELO, 1.0, dict(lean=6, piernas=[(6, 10), (-6, 10)], brazos=[(40, -80), (35, -85)]),
          cara="frio" if k > 0.4 else "susto", t=t, sombrero="pelo")
    if k > 0.4:
        for i in range(2):
            f = (t * 0.8 + i / 2) % 1
            d.ellipse([460 + f * 60, 1000 - f * 80, 500 + f * 90, 1030 - f * 80], fill=(255, 255, 255, int(150 * (1 - f))))
    nieve(d, t, cl((p - 0.2) / 0.3))
    du = ImageDraw.Draw(ui, "RGBA")
    temp = 12 - 22 * eo(cl((p - 0.1) / 0.6))
    col = (255, 200, 80) if temp > 0 else (120, 200, 255)
    texto(du, (W / 2, 470), f"{temp:.0f} °C".replace("-", "−"), int(150 if temp < 0 else 120), col, stroke=12)
    calor = 1 - 0.85 * eo(cl((p - 0.15) / 0.6))
    ctx["hud"] = (calor, 0.7, 1)
    if calor < 0.35:
        ctx["vig"] = ((40, 120, 255), 0.7)
    ctx["cam"] = (1 + 0.4 * eo(cl((p - 0.35) / 0.65)), 380, 1150)


def esc_fuego(fr, ui, p, e, ctx):
    t = ctx["t"]
    fr.alpha_composite(FONDOS["noche"])
    golpes = [tpal(e, "golpea", defecto=0.25) + 0.04, tpal(e, "otra", defecto=0.45) + 0.02, tpal(e, "ultima", defecto=0.7) + 0.08]
    nadas = [tpal(e, "nada", 0, 0.32), tpal(e, "nada", 1, 0.55)]
    pf = tpal(e, "fuego", defecto=0.88)
    fk = eo(cl((p - pf) / 0.08))
    if fk > 0:
        fr.alpha_composite(Image.new("RGBA", (W, H), (255, 120, 30, int(50 * fk))))
        brillo(fr, 640, 1500, fk)
    d = ImageDraw.Draw(fr, "RGBA")
    for i in range(14):
        x = 640 + (i % 7) * 25 - 70
        d.line([(x, 1545), (x + (i % 3 - 1) * 20, 1510)], fill=(220, 190, 90), width=5)
    fuego(d, 640, 1545, fk, t)
    nieve(d, t, 1 - fk * 0.7, 50)
    eventos = golpes + [pf]
    dist = min(abs(p - g) for g in eventos)
    sep = min(1, dist * 14)
    pose = dict(lean=14, piernas=[(30, 70), (-10, 40)], brazos=[(70, 75 + 50 * sep), (60, 105 - 50 * sep)])
    pts = stick(d, 330, SUELO, 1.0, pose, cara="feliz" if fk > 0.3 else ("susto" if p > golpes[2] - 0.08 else "listo"), t=t, sombrero="pelo")
    a, b = pts["mano0"], pts["mano1"]
    piedras(d, a, b)
    mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
    for g in golpes:
        if 0 <= p - g < 0.04:
            chispas(d, mx, my, 6, int(g * 1000))
    if 0 <= p - pf < 0.08:
        chispas(d, mx, my, 30, 7, 300)
    du = ImageDraw.Draw(ui, "RGBA")
    if p < golpes[0]:
        pildora(du, 300, 470, "PIRITA", 56, (225, 185, 60), NEGRO)
        texto(du, (W / 2, 470), "+", 80, BLANCO, stroke=6)
        pildora(du, 780, 470, "SÍLEX", 56, (170, 170, 180), NEGRO)
    for n in nadas:
        if 0 <= p - n < 0.1:
            k = eb(cl((p - n) / 0.04))
            texto(du, (W / 2 + math.sin(t * 50) * 8, 520), "NADA", int(150 * max(k, .05)), (255, 60, 60), stroke=12)
    u = tpal(e, "ultima", defecto=0.68)
    if u <= p < pf:
        ctx["vig"] = ((0, 0, 0), 0.9)
        texto(du, (W / 2, 520), "ÚLTIMA OPORTUNIDAD", 76, AMARILLO, stroke=8)
    if fk > 0:
        texto(du, (W / 2, 520), "¡FUEGO!", int(170 * max(eb(cl((p - pf) / 0.06)), .05)), (255, 150, 40), stroke=13)
        if p - pf < 0.05:
            ui.alpha_composite(Image.new("RGBA", (W, H), (255, 255, 255, int(200 * (1 - (p - pf) / 0.05)))))
    calor = 0.15 + 0.85 * fk
    ctx["hud"] = (calor, 0.7, 1)
    if p < pf:
        z = 1.6 + (0.4 * cl((p - u) / (pf - u)) if p > u else 0)
        ctx["cam"] = (z, mx, my + 80)
    else:
        z = 1.6 - 0.6 * eo(cl((p - pf) / 0.1))
        ctx["cam"] = (z, mx, my + 80)


def esc_hambre(fr, ui, p, e, ctx):
    t = ctx["t"]
    fr.alpha_composite(FONDOS["noche"])
    fr.alpha_composite(Image.new("RGBA", (W, H), (255, 120, 30, 40)))
    brillo(fr, 470, 1500, 0.9)
    d = ImageDraw.Draw(fr, "RGBA")
    fuego(d, 470, 1545, 0.8, t)
    pc = tpal(e, "comida", defecto=0.45)
    pt = tpal(e, "toneladas", defecto=0.85)
    mamut(d, 860, SUELO + 10, 1.0, t, mira=-1, ph=0)
    rug = 0.1 < p < 0.4
    jx = math.sin(t * 40) * 5 if rug else 0
    stick(d, 220 + jx, SUELO, 1.0, dict(lean=12, piernas=[(8, 0), (-8, 0)], brazos=[(40, -40), (30, -50)]),
          cara="listo" if p > pt else ("susto" if rug else "frio"), t=t, sombrero="pelo")
    du = ImageDraw.Draw(ui, "RGBA")
    if rug:
        texto(du, (260 + math.sin(t * 30) * 10, 900), "GRRRR", 80, AMARILLO, stroke=7)
    comida = 0.7 - 0.6 * eo(cl((p - 0.05) / 0.35))
    ctx["hud"] = (1.0, comida, 1)
    if p > pt - 0.02:
        sello(ui, "6 TONELADAS", cl((p - pt + 0.02) / 0.08), y=520, size=100)
    if p < pc:
        ctx["cam"] = (1.7, 260, 1150)
    else:
        z = 1.7 - 0.7 * eo(cl((p - pc) / 0.2))
        ctx["cam"] = (z, 260 + 300 * eo(cl((p - pc) / 0.2)), 1150)


def esc_ataque(fr, ui, p, e, ctx):
    t = ctx["t"]
    fr.alpha_composite(FONDOS["noche"])
    d = ImageDraw.Draw(fr, "RGBA")
    ptira = tpal(e, "lanza", defecto=0.15)
    preb = tpal(e, "rebota", defecto=0.3)
    pmal = tpal(e, "mala", defecto=0.4)
    pgr = tpal(e, "grupo", defecto=0.65)
    pco = tpal(e, "corre", defecto=0.85)
    rug = eo(cl((p - pmal) / 0.06))
    mamut(d, 800, SUELO + 10, 1.0, t, mira=-1, rugido=rug, cara="normal")
    if p < pco:
        lanzado = p > ptira
        brazo = (-60, -40) if not lanzado else (100, 95)
        cara = "listo" if p < preb else "susto"
        pts = stick(d, 230, SUELO, 1.0, dict(lean=8, piernas=[(20, 0), (-15, 0)], brazos=[brazo, (30, 20)]), cara=cara, t=t, sombrero="pelo")
        if not lanzado:
            lanza(d, pts["mano0"], -0.3)
        else:
            k = cl((p - ptira) / max(0.02, preb - ptira))
            x0, y0 = pts["mano0"]
            x1, y1 = 600, 1050
            if k < 1:
                x = x0 + (x1 - x0) * k
                y = y0 + (y1 - y0) * k - math.sin(k * math.pi) * 150
                lanza(d, (x, y), -0.2 + 0.4 * k, l=200)
            else:
                kb = cl((p - preb) / 0.12)
                x = x1 - 250 * kb
                y = y1 - math.sin(kb * math.pi) * 200 + 400 * kb * kb
                lanza(d, (x, min(y, SUELO - 10)), math.pi + 0.3 + kb * 6, l=200)
    else:
        k = cl((p - pco) / 0.12)
        stick(d, 230 - 450 * k, SUELO, 1.0, pose_andar(t * 16, correr=True), cara="susto", t=t, mira=-1, sombrero="pelo")
    du = ImageDraw.Draw(ui, "RGBA")
    if preb <= p < preb + 0.1:
        texto(du, (600, 900), "¡CLINC!", 90, BLANCO, stroke=8)
    if pmal <= p < pgr:
        texto(du, (W / 2, 520), "MALA IDEA", int(130 * max(eb(cl((p - pmal) / 0.06)), .05)), (255, 60, 60), stroke=11)
    if pgr <= p < pco:
        k = eb(cl((p - pgr) / 0.08))
        pildora(du, W / 2, 500, "los de verdad cazaban EN GRUPO", int(48 * max(k, .05)), AMARILLO, NEGRO)
    if p >= pco:
        texto(du, (W / 2, 520), "¡CORRE!", int(190 * max(eb(cl((p - pco) / 0.06)), .05)), (255, 60, 60), stroke=14)
        ctx["vig"] = ((200, 0, 20), 0.8)
    ctx["hud"] = (1.0, 0.1, 1)
    if pmal <= p < pgr:
        ctx["cam"] = (1.6, 620, 1100, math.sin(t * 70) * 14, math.cos(t * 60) * 10)
    else:
        ctx["cam"] = (1.0, W / 2, H / 2)


def esc_persecucion(fr, ui, p, e, ctx):
    t = ctx["t"]
    off = int((t * 1600) % W)
    fr.alpha_composite(FONDOS["noche"], (off, 0))
    fr.alpha_composite(FONDOS["noche"], (off - W, 0))
    d = ImageDraw.Draw(fr, "RGBA")
    lineas_vel(d, t, 1.0)
    pcv = tpal(e, "cueva", defecto=0.65)
    psa = tpal(e, "salta", defecto=0.85)
    gana = eo(cl(p / pcv))
    mx = 1050 - 260 * gana
    if p > pcv - 0.1:
        k = eo(cl((p - pcv + 0.1) / 0.15))
        cxv = -500 + 620 * k
        d.ellipse([cxv - 300, 900, cxv + 300, 1700], fill=(70, 55, 50))
        d.ellipse([cxv - 170, 1100, cxv + 170, 1620], fill=(5, 5, 8))
    ks = cl((p - psa) / 0.12)
    if ks < 1:
        px = 430 - 330 * ks
        py = SUELO - math.sin(ks * math.pi) * 300
        stick(d, px, py, 1.0, pose_andar(t * 18, correr=True), cara="susto", t=t, mira=-1, sombrero="pelo")
        rnd = random.Random(int(t * 15))
        for _ in range(5):
            x = px + rnd.uniform(30, 160)
            r = rnd.uniform(15, 40)
            d.ellipse([x - r, SUELO - r, x + r, SUELO + r * 0.4], fill=(160, 140, 120, 120))
    mamut(d, mx, SUELO + 10, 1.0, t, mira=-1, ph=t * 14, rugido=0.6)
    du = ImageDraw.Draw(ui, "RGBA")
    dist = max(1, round(10 - 9 * gana))
    pildora(du, W / 2, 500, f"DISTANCIA: {dist} m", 64, (200, 20, 30), BLANCO)
    if p > pcv:
        texto(du, (W / 2, 650), "¡UNA CUEVA!", int(110 * max(eb(cl((p - pcv) / 0.08)), .05)), AMARILLO, stroke=10)
    ctx["hud"] = (1.0, 0.1, 1)
    ctx["vig"] = ((200, 0, 20), 0.55 + 0.4 * abs(math.sin(t * 7)))
    ctx["cam"] = (1.08, W / 2, 1150, math.sin(t * 50) * 10, math.cos(t * 43) * 10)


def esc_cueva(fr, ui, p, e, ctx):
    t = ctx["t"]
    fr.alpha_composite(FONDOS["cueva"])
    d = ImageDraw.Draw(fr, "RGBA")
    pan = tpal(e, "antorcha", defecto=0.25)
    ppi = tpal(e, "pinturas", defecto=0.38)
    pre = tpal(e, "repente", defecto=0.65)
    ppa = tpal(e, "parte", defecto=0.88)
    pinturas(d, eo(cl((p - ppi) / 0.12)), cl((p - ppi) / 0.15), cl((p - ppi - 0.1) / 0.05))
    d.rounded_rectangle([860, 980, 1140, 1560], 140, fill=(25, 35, 80))
    tr = []
    for k in range(9):
        f = k / 8
        tr.append((1000 - f * 200, 1180 + math.sin(t * 9 + f * 4) * 80 * f))
    d.line(tr, fill=(125, 78, 50), width=46, joint="curve")
    d.ellipse([930, 1060, 1100, 1220], fill=(125, 78, 50))
    d.ellipse([960, 1110, 985, 1135], fill=NEGRO)
    asustado = p >= pre
    alumbra = p >= pan
    pose = dict(lean=20, piernas=[(15, 0), (-15, 0)], brazos=[(40, 10), (30, 0)]) if not alumbra else \
        dict(lean=0, piernas=[(8, 0), (-8, 0)], brazos=[(120, 150), (-18, -18)])
    pts = stick(d, 560, SUELO, 1.0, pose, cara="susto" if asustado else "feliz", t=t, sombrero="pelo", mira=-1 if asustado else 1)
    if alumbra:
        h = pts["mano0"]
        d.line([h, (h[0], h[1] - 90)], fill=(100, 60, 30), width=14)
        fuego(d, h[0], h[1] - 85, 0.45 + 0.05 * math.sin(t * 20), t)
    oscuro = 165 if not alumbra else (110 if not asustado else 150 + int(40 * abs(math.sin(t * 13))))
    fr.alpha_composite(Image.new("RGBA", (W, H), (0, 0, 0, oscuro)))
    if alumbra:
        h = pts["mano0"]
        brillo(fr, h[0], h[1] - 120, 0.6 if not asustado else 0.4 + 0.2 * abs(math.sin(t * 13)))
    if asustado:
        d2 = ImageDraw.Draw(fr, "RGBA")
        ke = eo(cl((p - pre - 0.03) / 0.1))
        parp = 1 - max(0, math.sin(t * 1.7)) ** 30
        for ex in (190, 300):
            d2.ellipse([ex - 38, 930 - 22 * parp * ke, ex + 38, 930 + 22 * parp * ke], fill=(255, 220, 40, int(255 * ke)))
            d2.ellipse([ex - 8, 930 - 18 * parp * ke, ex + 8, 930 + 18 * parp * ke], fill=(20, 10, 0, int(255 * ke)))
    du = ImageDraw.Draw(ui, "RGBA")
    if p < pan:
        texto(du, (W / 2, 520), "¡SALVADO!", int(150 * max(eb(cl(p / 0.08)), .05)), (110, 230, 120), stroke=12)
    elif p < pre and p > ppi:
        pildora(du, W / 2, 500, "como las de las cuevas de ESPAÑA", int(46 * max(eb(cl((p - ppi) / 0.08)), .05)), (200, 20, 40), AMARILLO)
    if asustado:
        ctx["vig"] = ((0, 0, 0), 1.0)
        texto(du, (W / 2, 520), "¿QUÉ HAY EN", 90, BLANCO, stroke=9)
        texto(du, (W / 2, 630), "LA CUEVA?", 120, (255, 200, 40), stroke=11)
    if p > ppa:
        k2 = eb(cl((p - ppa) / 0.1))
        img = Image.new("RGBA", (W, 240), (0, 0, 0, 0))
        di = ImageDraw.Draw(img)
        di.rounded_rectangle([150, 20, W - 150, 220], 50, fill=(230, 30, 50, 240), outline=BLANCO, width=6)
        di.text((W / 2, 85), "PARTE 2 MUY PRONTO", font=F(BLACK, 54), fill=BLANCO, anchor="mm")
        di.text((W / 2, 160), "sígueme para no perdértela", font=F(XBOLD, 42), fill=AMARILLO, anchor="mm")
        img = img.rotate(-3 * k2, resample=3).resize((W, max(1, int(240 * max(k2, .05)))))
        ui.alpha_composite(img, (0, 1300))
    ctx["hud"] = (1.0, 0.1, 1 - cl((p - pre) / 0.1))
    if asustado:
        ctx["cam"] = (1 + 0.7 * eo(cl((p - pre) / 0.3)), 250, 1000)
    else:
        ctx["cam"] = (1.0, W / 2, H / 2)


def esc_teaser(fr, ui, p, e, ctx):
    esc_persecucion(fr, ui, 0.25 + 0.28 * p, e, ctx)
    du = ImageDraw.Draw(ui, "RGBA")
    pc = tpal(e, "como", defecto=0.55)
    if p > pc:
        k = eb(cl((p - pc) / 0.1))
        texto(du, (W / 2, 680), "¿CÓMO HA", int(100 * max(k, .05)), BLANCO, stroke=9)
        texto(du, (W / 2, 800), "LLEGADO AQUÍ?", int(110 * max(k, .05)), AMARILLO, stroke=10)
    ctx["hud"] = None


ESC = {"teaser": esc_teaser, "gancho": esc_gancho, "frio": esc_frio, "fuego": esc_fuego, "hambre": esc_hambre,
       "ataque": esc_ataque, "persecucion": esc_persecucion, "cueva": esc_cueva}

INTENSIDAD = {"teaser": 1.0, "gancho": 0.55, "frio": 0.4, "fuego": 0.6, "hambre": 0.5, "ataque": 0.8, "persecucion": 1.0, "cueva": 0.25}


def musica_tension(segs, n):
    tt = np.arange(n) / SR
    inten = np.zeros(n)
    for s in segs:
        inten[int(s["ini"] * SR):int(s["fin"] * SR)] = INTENSIDAD[s["tipo"]]
    k = int(0.3 * SR)
    inten = np.convolve(inten, np.ones(k) / k, mode="same")
    drone = (np.sin(2 * np.pi * 55 * tt) + 0.5 * np.sin(2 * np.pi * 82.4 * tt) + 0.3 * np.sin(2 * np.pi * 110 * tt * (1 + 0.002 * np.sin(tt)))) * 0.06
    out = drone * (0.6 + 0.6 * inten)
    kl = int(0.25 * SR)
    kt = np.arange(kl) / SR
    kick = np.sin(2 * np.pi * (45 + 110 * np.exp(-kt * 30)) * kt) * np.exp(-kt * 10) * 0.55
    hat = np.random.default_rng(2).standard_normal(int(0.05 * SR)) * np.exp(-np.arange(int(0.05 * SR)) / SR * 80) * 0.12
    beat = 60 / 110
    b = 0.0
    while b < n / SR - 0.3:
        i0 = int(b * SR)
        it = inten[i0]
        if it > 0.3:
            seg_ = kick[: n - i0]
            out[i0:i0 + len(seg_)] += seg_ * it
        if it > 0.55:
            j = int((b + beat / 2) * SR)
            if j < n - len(hat):
                out[j:j + len(hat)] += hat * it
        if it > 0.9:
            j = int((b + beat / 4) * SR)
            seg_ = kick[: n - j]
            out[j:j + len(seg_)] += seg_ * 0.6
        b += beat
    return out


def main():
    gc.ETIQUETA[0], gc.ETIQUETA[1] = "HISTORIA", (240, 150, 40)
    FONDOS["dia"] = paisaje()
    FONDOS["noche"] = de_noche(FONDOS["dia"])
    FONDOS["cueva"] = cueva_fondo()
    segs, pcms, t = [], [], 0.0
    for e in ESCENAS:
        mp3, pal = asyncio.run(gs._tts(e["voz"], "es-ES-AlvaroNeural", "+12%", "+0Hz"))
        pcm = gs.mp3_a_pcm(mp3)
        nz = np.nonzero(np.abs(pcm) > 0.01)[0]
        pcm = pcm[: nz[-1] + int(0.05 * SR)] if len(nz) else pcm
        dur = len(pcm) / SR + 0.25
        segs.append({**e, "ini": t, "fin": t + dur, "pal": [(t + a, t + b, w) for a, b, w in pal]})
        pcms.append(np.concatenate([pcm, np.zeros(int(dur * SR) - len(pcm), np.float32)]))
        t += dur
        print(f"  {e['tipo']}: {dur:.1f}s")
    cola = 1.2
    total = t + cola
    voz = np.concatenate(pcms + [np.zeros(int(cola * SR), np.float32)])
    voz = voz / (np.abs(voz).max() + 1e-6) * 0.95
    sfx = np.zeros_like(voz)

    def poner(snd, seg_, gain=1.0):
        i0 = max(0, int(seg_ * SR))
        x = snd[: max(0, len(sfx) - i0)]
        sfx[i0:i0 + len(x)] += x * gain

    S = {s["tipo"]: s for s in segs}

    def at(tipo, palabra=None, frac=0.0, n=0):
        s = S[tipo]
        f = tpal(s, palabra, n, frac) if palabra else frac
        return s["ini"] + f * (s["fin"] - s["ini"])

    rng = np.random.default_rng(4)
    tt = np.arange(int(0.3 * SR)) / SR
    golpe = rng.standard_normal(len(tt)) * np.exp(-tt * 40) * 0.6
    boom = np.sin(2 * np.pi * (40 + 60 * np.exp(-tt * 10)) * tt) * np.exp(-tt * 6) * 1.0 + rng.standard_normal(len(tt)) * np.exp(-tt * 20) * 0.3
    clinc = np.sin(2 * np.pi * 2300 * tt) * np.exp(-tt * 14) * 0.35 + np.sin(2 * np.pi * 3400 * tt) * np.exp(-tt * 20) * 0.2
    t2 = np.arange(int(1.3 * SR)) / SR
    rugido = (np.sin(2 * np.pi * (90 + 30 * np.sin(2 * np.pi * 7 * t2)) * t2) * 0.5 + rng.standard_normal(len(t2)) * 0.15) * np.minimum(1, t2 * 8) * np.exp(-t2 * 1.4)
    tripa = np.sin(2 * np.pi * (70 + 40 * np.sin(2 * np.pi * 9 * t2)) * t2) * np.exp(-t2 * 2) * 0.45
    t3 = np.arange(int(2.5 * SR)) / SR
    viento = np.convolve(rng.standard_normal(len(t3)), np.ones(40) / 40, mode="same") * 0.9 * np.sin(np.pi * t3 / t3[-1])
    crepita = rng.standard_normal(len(t3)) * 0.05 * np.minimum(1, t3 * 2)
    for i in range(0, len(t3) - 300, int(0.06 * SR)):
        if rng.random() < 0.5:
            crepita[i:i + 200] += rng.standard_normal(200) * 0.35 * np.exp(-np.arange(200) / 40)
    th = np.arange(int(0.12 * SR)) / SR
    latido1 = np.sin(2 * np.pi * 55 * th) * np.exp(-th * 25) * 0.9
    respira = np.convolve(rng.standard_normal(len(t3)), np.ones(120) / 120, mode="same") * 2.2 * (0.5 + 0.5 * np.sin(2 * np.pi * 0.8 * t3))
    gru = (np.sin(2 * np.pi * (60 + 10 * np.sin(2 * np.pi * 13 * t2)) * t2) + rng.standard_normal(len(t2)) * 0.2) * np.minimum(1, t2 * 3) * 0.5

    def latidos(ini, fin, periodo=0.6, g=1.0):
        x = ini
        while x < fin:
            poner(latido1, x, g)
            poner(latido1, x + 0.16, g * 0.7)
            x += periodo

    for s in segs[1:]:
        poner(gs.whoosh(), s["ini"] - 0.15, 0.6)
    poner(rugido, 0.0, 1.0)
    tx = S["teaser"]
    x = 0.0
    while x < tx["fin"]:
        poner(golpe * 0.5 + boom * 0.4, x, 0.9)
        x += 0.32
    latidos(0.0, tx["fin"], 0.38, 0.9)
    tr = np.arange(int(0.7 * SR)) / SR
    rebobina = np.sin(2 * np.pi * (1800 - 1500 * tr / tr[-1]) * tr) * 0.12 + rng.standard_normal(len(tr)) * 0.06
    poner(rebobina, at("gancho", frac=0.0), 1.0)
    poner(boom, at("gancho", frac=0.0) + 0.6, 0.9)
    poner(boom, at("gancho", "mision"), 0.8)
    poner(viento, at("frio", frac=0.15), 0.8)
    poner(viento, at("frio", frac=0.15) + 2.2, 0.6)
    fs = S["fuego"]
    for w_, n_, extra in [("golpea", 0, 0.04), ("otra", 0, 0.02), ("ultima", 0, 0.08)]:
        poner(golpe, at("fuego", w_, n=n_) + extra * (fs["fin"] - fs["ini"]), 1.0)
    latidos(at("fuego", "ultima"), at("fuego", "fuego"), 0.45, 1.0)
    poner(boom, at("fuego", "fuego"), 1.0)
    poner(crepita, at("fuego", "fuego"), 1.0)
    poner(tripa, at("hambre", frac=0.1), 1.2)
    poner(boom, at("hambre", "toneladas"), 1.1)
    poner(gs.whoosh(), at("ataque", "lanza"), 0.9)
    poner(clinc, at("ataque", "rebota"), 1.0)
    poner(rugido, at("ataque", "mala"), 1.4)
    pe = S["persecucion"]
    x = pe["ini"]
    while x < pe["fin"]:
        poner(golpe * 0.5 + boom * 0.4, x, 0.9)
        x += 0.32
    latidos(pe["ini"], pe["fin"], 0.38, 0.9)
    poner(gs.whoosh(), at("persecucion", "salta"), 1.0)
    poner(boom, at("persecucion", "salta") + 0.35, 0.8)
    latidos(at("cueva", "repente"), total, 0.7, 1.1)
    poner(respira, at("cueva", "respira"), 0.9)
    poner(gru, at("cueva", "oscuridad") + 0.3, 1.0)
    mus = musica_tension(segs, len(voz))
    mezcla = np.clip(voz + sfx * 0.9 + mus, -1, 1)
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
    for fi in range(int(total * FPS)):
        tt_ = fi / FPS
        s = next((x for x in segs if x["ini"] <= tt_ < x["fin"]), segs[-1])
        p = min(1.0, (tt_ - s["ini"]) / (s["fin"] - s["ini"]))
        ctx = {"t": tt_, "cam": (1.0, W / 2, H / 2), "hud": None, "vig": None}
        frame = Image.new("RGBA", (W, H), (0, 0, 0, 255))
        ui = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ESC[s["tipo"]](frame, ui, p, s, ctx)
        cam = ctx["cam"]
        frame = camara(frame, *cam)
        # transición: pequeño zoom-punch al entrar en cada escena
        if tt_ - s["ini"] < 0.12 and s is not segs[0]:
            frame = camara(frame, 1 + 0.08 * (1 - (tt_ - s["ini"]) / 0.12), W / 2, H / 2)
        if ctx["vig"]:
            v = vineta(*ctx["vig"][:1], ctx["vig"][1])
            if v is not None:
                frame.alpha_composite(v)
        frame.alpha_composite(ui)
        if ctx["hud"]:
            hud(frame, *ctx["hud"], tt_)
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
