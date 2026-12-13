#!/usr/bin/env python3
"""Short: ¿Qué pasa si caes al agua con el coche? (con Palito).

Uso:
    python3 shorts/generar_coche_agua.py            # vídeo completo
    python3 shorts/generar_coche_agua.py 1.0 5.5    # fotogramas de prueba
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
import generar_cielo as gc  # noqa: E402
from generar_cielo import AMARILLO, BLANCO, BLACK, XBOLD, F, cabecera, cl, eb, eo, pildora, subtitulo, texto  # noqa: E402
import generar_stickman as st  # noqa: E402
from generar_stickman import W, H, FPS, SR, SALIDA, NEGRO, camara, sello, stick, tpal, vineta  # noqa: E402
from generar_palito2 import VOZ_N, VOZ_P, burbuja_palito  # noqa: E402
from generar_rayo import coche, tachar, VENT_DEL, VENT_TRA  # noqa: E402
from generar_avion import flecha  # noqa: E402
from generar_arena import checklist  # noqa: E402
from generar_ballena import medidor, palito_nada, burbujas  # noqa: E402

ESCENAS = [
    {"tipo": "gancho", "peligro": 9, "lineas": [("N", "Palito acaba de caer al río con su coche… y tiene un minuto antes de que se hunda.")]},
    {"tipo": "puerta", "peligro": 8, "lineas": [("P", "¡La puerta no se abre!"),
                                                ("N", "Claro que no: el agua empuja desde fuera con cientos de kilos. Es imposible abrirla.")]},
    {"tipo": "mito", "peligro": 10, "lineas": [("N", "Y hay un consejo que circula por ahí: esperar a que el coche se llene de agua para abrir. Error: para entonces, ya no te queda aire.")]},
    {"tipo": "salida", "peligro": 4, "lineas": [("N", "Lo correcto: fuera el cinturón, baja la ventanilla y sal por ahí. Si no baja, rómpela con un martillo de emergencia. El parabrisas no: ese es casi imposible de romper."),
                                                ("P", "¡Estoy fuera!")]},
    {"tipo": "dato", "peligro": 2, "lineas": [("N", "Lo ha estudiado el científico canadiense Gordon Giesbrecht: tienes más o menos un minuto. Así que nada de llamar por teléfono. Primero, salir.")]},
    {"tipo": "cierre", "peligro": 0, "lineas": [("N", "Mándaselo a alguien que conduzca: puede salvarle la vida. Esto es lo último… y ya.")]},
]

FONDOS = {}
AGUA = (30, 110, 170)
SUP = 1150  # nivel del río en el gancho


# ------------------------------------------------------------------ fondos
def fondo_rio():
    img = st.grad((120, 190, 245), (220, 240, 255))
    d = ImageDraw.Draw(img, "RGBA")
    rnd = random.Random(4)
    for i in range(5):
        x = 500 + i * 160
        d.polygon([(x - 160, SUP), (x, SUP - rnd.uniform(140, 260)), (x + 160, SUP)], fill=(90, 140, 90))
    for x in range(380, W, 90):
        st.pino(d, x, SUP - 20, 0.7, (40, 110, 60))
    # puente
    d.rectangle([0, 860, 420, 900], fill=(120, 120, 130))
    d.rectangle([0, 900, 420, 930], fill=(90, 90, 100))
    for x in (60, 300):
        d.rectangle([x, 930, x + 50, SUP], fill=(100, 100, 110))
    d.line([(0, 820), (380, 820)], fill=(200, 200, 210), width=8)
    for x in range(0, 380, 40):
        d.line([(x, 820), (x, 860)], fill=(200, 200, 210), width=6)
    # barandilla rota
    d.line([(380, 820), (430, 790)], fill=(200, 200, 210), width=8)
    d.rectangle([0, SUP, W, H], fill=AGUA)
    for y in range(SUP + 30, H, 70):
        for x in range(-40, W, 150):
            d.arc([x + (y % 140), y, x + 110 + (y % 140), y + 30], 200, 340, fill=(110, 180, 230), width=5)
    return img


def fondo_cerca():
    img = st.grad((150, 205, 250), (220, 240, 255))
    d = ImageDraw.Draw(img, "RGBA")
    for x in range(-40, W, 120):
        st.pino(d, x, 900, 0.9, (40, 110, 60))
    d.rectangle([0, 900, W, H], fill=AGUA)
    return img


def fondo_hondo():
    return st.grad((20, 70, 120), (4, 16, 40))


# ------------------------------------------------------------------ utilidades
def coche_rotado(fr, cx, cy, s, t, ang, **kw):
    capa = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    pts = coche(capa, cx, cy, s, t, **kw)
    if abs(ang) > 0.1:
        capa = capa.rotate(ang, resample=Image.BICUBIC, center=(cx, cy - 150 * s))
    fr.alpha_composite(capa)
    return pts


def agua_encima(fr, nivel, t, alpha=140, col=AGUA):
    """Capa de agua translúcida por encima de todo lo que esté bajo el nivel."""
    capa = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(capa, "RGBA")
    pts = [(x, nivel + math.sin(x / 70 + t * 3) * 10) for x in range(0, W + 30, 30)]
    d.polygon(pts + [(W, H), (0, H)], fill=(*col, alpha))
    d.line(pts, fill=(200, 235, 255, 220), width=6)
    fr.alpha_composite(capa)


def salpicadura(d, x, y, k, seed):
    if k <= 0 or k >= 1:
        return
    rnd = random.Random(seed)
    for _ in range(40):
        a = math.radians(rnd.uniform(200, 340))
        v = rnd.uniform(200, 520)
        px = x + math.cos(a) * v * k
        py = y + math.sin(a) * v * k + 600 * k * k
        r = rnd.uniform(8, 20) * (1 - k * 0.5)
        d.ellipse([px - r, py - r, px + r, py + r], fill=(210, 240, 255, int(255 * (1 - k))))


def cronometro(ui, x, y, r, quedan, k=1.0):
    if k <= 0:
        return
    d = ImageDraw.Draw(ui, "RGBA")
    r = r * max(eb(cl(k)), .05)
    d.rectangle([x - r * 0.15, y - r * 1.28, x + r * 0.15, y - r * 1.08], fill=(230, 230, 240))
    d.ellipse([x - r * 1.08, y - r * 1.08, x + r * 1.08, y + r * 1.08], fill=(230, 230, 240))
    d.ellipse([x - r, y - r, x + r, y + r], fill=(20, 24, 40))
    frac = cl(quedan / 60)
    col = (60, 200, 100) if frac > 0.5 else (255, 200, 40) if frac > 0.25 else (240, 50, 50)
    if frac > 0:
        d.pieslice([x - r * 0.9, y - r * 0.9, x + r * 0.9, y + r * 0.9], -90, -90 + 360 * frac, fill=col)
    d.ellipse([x - r * 0.62, y - r * 0.62, x + r * 0.62, y + r * 0.62], fill=(20, 24, 40))
    s = int(quedan)
    d.text((x, y), f"{s // 60}:{s % 60:02d}", font=F(BLACK, int(r * 0.5)), fill=BLANCO, anchor="mm")


def martillo(d, x, y, s, ang):
    a = math.radians(ang)
    c, sn = math.cos(a), math.sin(a)
    R = lambda px, py: (x + (px * c - py * sn) * s, y + (px * sn + py * c) * s)  # noqa: E731
    d.polygon([R(-14, 0), R(14, 0), R(14, 170), R(-14, 170)], fill=(220, 40, 40), outline=NEGRO)
    d.polygon([R(-60, -30), R(60, -30), R(80, 0), R(60, 30), R(-60, 30)], fill=(70, 70, 80), outline=NEGRO)
    d.polygon([R(60, -30), R(95, 0), R(60, 30)], fill=(200, 200, 210))


def grietas(d, cx, cy, k, seed=3):
    rnd = random.Random(seed)
    for i in range(9):
        a = rnd.uniform(0, 2 * math.pi)
        l = rnd.uniform(40, 90) * k
        mx = cx + math.cos(a) * l * 0.5 + rnd.uniform(-8, 8)
        my = cy + math.sin(a) * l * 0.5 + rnd.uniform(-8, 8)
        d.line([(cx, cy), (mx, my), (cx + math.cos(a) * l, cy + math.sin(a) * l)], fill=(255, 255, 255, 230), width=4)


def movil(d, x, y, s):
    d.rounded_rectangle([x - 90 * s, y - 160 * s, x + 90 * s, y + 160 * s], 26 * s, fill=(30, 30, 40), outline=BLANCO, width=int(6 * s))
    d.rounded_rectangle([x - 72 * s, y - 130 * s, x + 72 * s, y + 120 * s], 12 * s, fill=(60, 140, 220))
    d.text((x, y - 10 * s), "112", font=F(BLACK, int(60 * s)), fill=BLANCO, anchor="mm")


# ------------------------------------------------------------------ escenas
def esc_gancho(fr, ui, p, e, ctx):
    t = ctx["t"]
    fr.alpha_composite(FONDOS["rio"])
    d = ImageDraw.Draw(fr, "RGBA")
    ph = tpal(e, "río", defecto=0.35)
    pm = tpal(e, "minuto", defecto=0.6)
    du = ImageDraw.Draw(ui, "RGBA")
    if p < ph:
        q = eo(cl(p / ph)) if ph > 0 else 1
        q = cl(p / ph)
        cx = 200 + 560 * q
        cy = 860 - 160 * math.sin(math.pi * q * 0.6) + 480 * q * q
        coche_rotado(fr, cx, cy, 0.9, t, -32 * q, cara="susto")
        ctx["cam"] = (1.0, W / 2, H / 2)
    else:
        k = cl((p - ph) / 0.12)
        bob = math.sin(t * 2.4) * 10
        cy = SUP + 150 - 120 * eo(k) + bob + 60 * (1 - k)
        coche_rotado(fr, 760, cy, 0.9, t, -14 + 3 * math.sin(t * 1.7), cara="susto", brazos=[(130, 160), (-130, -160)])
        agua_encima(fr, SUP, t)
        salpicadura(d, 760, SUP, cl((p - ph) / 0.25), 9)
        sello(ui, "¡AL AGUA!", cl((p - ph) / 0.08), y=420, col=(30, 120, 220), size=130)
        sx = math.sin(t * 60) * 14 * (1 - cl((p - ph) / 0.1))
        ctx["cam"] = (1.08, 700, 1150, sx, 0)
    if p > pm:
        k = cl((p - pm) / 0.1)
        cronometro(ui, W / 2, 1390, 110, 60, k)
        pildora(du, W / 2, 1565, "antes de hundirse", int(50 * max(eb(k), .05)), BLANCO, NEGRO)
    ctx["vig"] = ((0, 0, 30), 0.5)


def esc_puerta(fr, ui, p, e, ctx):
    t = ctx["t"]
    lins = e["lin"]
    p2 = (lins[1]["ini"] - e["ini"]) / (e["fin"] - e["ini"])
    pk = tpal(e, "kilos", defecto=0.6)
    pi = tpal(e, "imposible", defecto=0.85)
    fr.alpha_composite(FONDOS["cerca"])
    nivel = 980 - 40 * p
    bob = math.sin(t * 2.4) * 8
    v = math.sin(t * 22) * 8
    pts = coche_rotado(fr, 540, 1260 + bob, 1.55, t, -4, cara="susto", brazos=[(100 + v, 80 + v), (110 - v, 90 - v)])
    agua_encima(fr, nivel, t)
    du = ImageDraw.Draw(ui, "RGBA")
    if p > p2:
        k = eb(cl((p - p2) / 0.1))
        for i, y in enumerate((1080, 1200)):
            off = math.sin(t * 6 + i) * 14
            flecha(du, (0 - 120 * (1 - k), y), (150 + off, y), (255, 90, 60), 26)
            flecha(du, (W + 120 * (1 - k), y), (W - 150 - off, y), (255, 90, 60), 26)
        texto(du, (W / 2, 1420), "EL AGUA EMPUJA", int(64 * max(k, .05)), BLANCO, stroke=8)
    if p > pk:
        pildora(du, W / 2, 560, "cientos de kilos", int(66 * max(eb(cl((p - pk) / 0.08)), .05)), AMARILLO, NEGRO)
    if p > pi:
        tachar(ui, 560, 1130, 130, cl((p - pi) / 0.12))
        texto(du, (W / 2, 420), "NO SE ABRE", int(120 * max(eb(cl((p - pi) / 0.08)), .05)), (255, 70, 50), stroke=12)
    burbuja_palito(ui, e, ctx, (pts["cabeza"][0] + 60, pts["cabeza"][1] - 60))
    ctx["cam"] = (1.0 + 0.05 * p, W / 2, 1100, math.sin(t * 1.5) * 4, 0)


def esc_mito(fr, ui, p, e, ctx):
    t = ctx["t"]
    pe = tpal(e, "error", defecto=0.55)
    pa = tpal(e, "aire", defecto=0.85)
    fr.alpha_composite(FONDOS["hondo"])
    d = ImageDraw.Draw(fr, "RGBA")
    cx, cy, s = 540, 1300, 1.55
    pts = coche(fr, cx, cy, s, t, cara="susto", brazos=[(60, 95), (55, 100)])
    # agua que sube por dentro (solo se ve en las ventanillas)
    P = lambda x, y: (cx + x * s, cy + y * s)  # noqa: E731
    top, bot = cy - 280 * s, cy - 200 * s
    nivel = bot - (bot - top) * eo(cl(p / 0.85)) - 10
    capa = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    dc = ImageDraw.Draw(capa, "RGBA")
    dc.rectangle([0, nivel, W, H], fill=(20, 90, 150, 200))
    mask = Image.new("L", (W, H), 0)
    dm = ImageDraw.Draw(mask)
    for v in (VENT_DEL, VENT_TRA):
        dm.polygon([P(*q) for q in v], fill=255)
    capa.putalpha(Image.fromarray(np.minimum(np.array(capa.getchannel("A")), np.array(mask))))
    fr.alpha_composite(capa)
    agua_encima(fr, 300, t, alpha=110, col=(10, 50, 100))
    burbujas(d, t, 18, 11, 150, 950)
    du = ImageDraw.Draw(ui, "RGBA")
    k = eb(cl(p / 0.1))
    pildora(du, W / 2, 440, "«espera a que se llene»", int(62 * max(k, .05)), BLANCO, NEGRO)
    if p > pe:
        tachar(ui, W / 2, 440, 110, cl((p - pe) / 0.12))
        texto(du, (W / 2, 600), "¡ERROR!", int(120 * max(eb(cl((p - pe) / 0.08)), .05)), (255, 70, 50), stroke=12)
    if p > pa:
        sello(ui, "SIN AIRE", cl((p - pa) / 0.08), y=1560, col=(220, 30, 40), size=110)
    ctx["vig"] = ((200, 0, 20), 0.4 + 0.3 * (math.sin(t * 8) > 0) * cl((p - 0.5) / 0.1))
    ctx["cam"] = (1.0 + 0.1 * p, pts["cabeza"][0], pts["cabeza"][1] + 200, math.sin(t * 25) * 3, 0)


def esc_salida(fr, ui, p, e, ctx):
    t = ctx["t"]
    lins = e["lin"]
    p2 = (lins[1]["ini"] - e["ini"]) / (e["fin"] - e["ini"])
    pc = tpal(e, "cinturón", defecto=0.08)
    pv = tpal(e, "ventanilla", defecto=0.18)
    ps = tpal(e, "sal", defecto=0.28)
    pm = tpal(e, "martillo", defecto=0.5)
    pp = tpal(e, "parabrisas", defecto=0.7)
    fr.alpha_composite(FONDOS["cerca"])
    d = ImageDraw.Draw(fr, "RGBA")
    nivel = 940
    bob = math.sin(t * 2.4) * 8
    cx, cy, s = 540, 1300 + bob, 1.55
    fuera = p > ps + 0.06
    coche_rotado(fr, cx, cy, s, t, -4, cara="listo" if p > pc else "susto", palito=not fuera,
                 brazos=[(150, 170), (40, 60)] if p > pv else None)
    agua_encima(fr, nivel, t)
    du = ImageDraw.Draw(ui, "RGBA")
    if fuera:
        q = eo(cl((p - ps - 0.06) / 0.12))
        x = cx + 80 * s + 200 * q
        y0 = cy - 200 * s
        y = y0 + (nivel + 250 - y0) * q
        cara = "feliz" if p > p2 else "susto"
        pts = palito_nada(d, x, y, t, s=0.6, cara=cara)
        if p > p2:
            sello(ui, "¡A SALVO!", cl((p - p2) / 0.1), y=1440, col=(40, 160, 80), size=100)
        burbuja_palito(ui, e, ctx, (pts["cabeza"][0] - 40, pts["cabeza"][1] - 60))
    if p < p2:
        checklist(ui, ["1. Fuera el cinturón", "2. Baja la ventanilla", "3. Sal por ahí"],
                  [p - pc, p - pv, p - ps])
    wx, wy = cx + 76 * s, cy - 240 * s
    if pm < p < p2:
        k = cl((p - pm) / 0.15)
        golpe = math.sin(k * math.pi * 3) * 30
        martillo(du, wx + 230, wy - 40, 0.9, -40 + golpe)
        grietas(du, wx, wy, eo(cl((p - pm - 0.06) / 0.08)))
        pildora(du, wx + 120, 1430, "martillo de emergencia", int(46 * max(eb(cl((p - pm) / 0.08)), .05)), (220, 40, 40), BLANCO)
    if pp < p < p2:
        k = cl((p - pp) / 0.1)
        fx, fy = cx + 230 * s, cy - 220 * s
        du.line([(fx - 70, fy - 70), (fx + 40, fy + 60)], fill=AMARILLO, width=8)
        pildora(du, W / 2, 1560, "PARABRISAS: NO", int(56 * max(eb(k), .05)), BLANCO, NEGRO)
        tachar(ui, fx - 10, fy, 70, cl((p - pp - 0.04) / 0.1))
    ctx["cam"] = (1.0, W / 2, H / 2)


def esc_dato(fr, ui, p, e, ctx):
    t = ctx["t"]
    pg = tpal(e, "Giesbrecht", defecto=0.2)
    pmi = tpal(e, "minuto", defecto=0.45)
    pt = tpal(e, "teléfono", defecto=0.72)
    pp = tpal(e, "Primero", defecto=0.88)
    fr.alpha_composite(st.grad((14, 30, 70), (6, 10, 28)))
    du = ImageDraw.Draw(ui, "RGBA")
    k = eb(cl(p / 0.1))
    pildora(du, W / 2, 420, "LO DICE LA CIENCIA", int(58 * max(k, .05)), AMARILLO, NEGRO)
    if p > pg:
        k2 = eb(cl((p - pg) / 0.08))
        texto(du, (W / 2, 540), "Gordon Giesbrecht", int(62 * max(k2, .05)), BLANCO, stroke=7)
        texto(du, (W / 2, 610), "Universidad de Manitoba (Canadá)", int(38 * max(k2, .05)), (180, 200, 230), stroke=5)
    quedan = 60 - 40 * cl((p - pmi) / 0.6) if p > pmi else 60
    cx = W / 2 if p < pt else 330
    cronometro(ui, cx, 1000, 200, quedan, cl((p - 0.05) / 0.12))
    if p > pmi:
        texto(du, (cx, 1300), "≈ 1 MINUTO", int(80 * max(eb(cl((p - pmi) / 0.08)), .05)), AMARILLO, stroke=9)
    if p > pt:
        k3 = eb(cl((p - pt) / 0.08))
        movil(du, 790, 1000, 1.1 * max(k3, .05))
        tachar(ui, 790, 1000, 140, cl((p - pt - 0.03) / 0.1))
    if p > pp:
        sello(ui, "PRIMERO, SALIR", cl((p - pp) / 0.08), y=1500, col=(40, 160, 80), size=84)
    ctx["cam"] = (1.0, W / 2, H / 2)


def esc_cierre(fr, ui, p, e, ctx):
    t = ctx["t"]
    pf = tpal(e, "Esto", defecto=0.65)
    pv = tpal(e, "vida", defecto=0.5)
    fr.alpha_composite(st.grad((10, 14, 40), (30, 20, 70)))
    d = ImageDraw.Draw(fr, "RGBA")
    du = ImageDraw.Draw(ui, "RGBA")
    if p < pf:
        k = eb(cl(p / 0.1))
        texto(du, (W / 2, 420), "MÁNDASELO", int(140 * max(k, .05)), AMARILLO, stroke=12)
        texto(du, (W / 2, 560), "a alguien que conduzca", int(64 * max(k, .05)), BLANCO, stroke=7)
        # icono compartir
        x, y = W / 2, 820
        a = max(k, .05)
        du.line([(x - 110 * a, y + 60 * a), (x - 110 * a, y - 10 * a), (x + 40 * a, y - 10 * a)], fill=BLANCO, width=int(26 * a), joint="curve")
        du.polygon([(x + 40 * a, y - 80 * a), (x + 140 * a, y - 10 * a), (x + 40 * a, y + 60 * a)], fill=BLANCO)
        coche(fr, W / 2, 1420, 0.9, t, cara="feliz")
        if p > pv:
            pildora(du, W / 2, 1050, "puede salvarle la vida", int(56 * max(eb(cl((p - pv) / 0.08)), .05)), (40, 160, 80), BLANCO)
    else:
        k = eb(cl((p - pf) / 0.1))
        stick(d, W / 2, 1560, 0.6, dict(lean=0, piernas=[(12, 0), (-12, 0)], brazos=[(160, 175), (160, 175)]), cara="feliz", t=t)
        texto(du, (W / 2, 420), "SÍGUEME", int(150 * max(k, .05)), AMARILLO, stroke=13)
        texto(du, (W / 2, 560), "más aventuras de Palito", int(60 * max(k, .05)), BLANCO, stroke=7)
        gs.rayo(du, W / 2 - 60, 650, 170, AMARILLO)
        texto(du, (W / 2, 900), "LO ÚLTIMO Y YA", int(90 * max(k, .05)), BLANCO, stroke=9)
    ctx["cam"] = (1.0, W / 2, H / 2)


ESC = {"gancho": esc_gancho, "puerta": esc_puerta, "mito": esc_mito, "salida": esc_salida, "dato": esc_dato, "cierre": esc_cierre}
st.INTENSIDAD.update({"gancho": 1.0, "puerta": 0.8, "mito": 0.9, "salida": 0.6, "dato": 0.4, "cierre": 0.4})


def main(solo_frames=None):
    gc.ETIQUETA[0], gc.ETIQUETA[1] = "CIENCIA", (0, 200, 170)
    FONDOS["rio"] = fondo_rio()
    FONDOS["cerca"] = fondo_cerca()
    FONDOS["hondo"] = fondo_hondo()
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

    rng = np.random.default_rng(5)
    n = len(voz)
    tt = np.arange(int(0.3 * SR)) / SR
    boom = np.sin(2 * np.pi * (40 + 60 * np.exp(-tt * 10)) * tt) * np.exp(-tt * 6)
    ding = np.sin(2 * np.pi * 1320 * tt) * np.exp(-tt * 6) * 0.3 + np.sin(2 * np.pi * 1980 * tt) * np.exp(-tt * 8) * 0.15
    tb = np.arange(int(0.12 * SR)) / SR
    blup = np.sin(2 * np.pi * (300 + 900 * tb) * tb) * np.exp(-tb * 25) * 0.3
    ts = np.arange(int(1.2 * SR)) / SR
    splash = np.convolve(rng.standard_normal(len(ts)), np.ones(6) / 6, mode="same") * 1.2 * np.exp(-ts * 3)
    tk = np.arange(int(0.05 * SR)) / SR
    tic = np.sin(2 * np.pi * 2200 * tk) * np.exp(-tk * 90) * 0.4
    tg = np.arange(int(0.15 * SR)) / SR
    crack = rng.standard_normal(len(tg)) * np.exp(-tg * 30) * 0.8
    tch = np.arange(int(0.6 * SR)) / SR
    chirrido = np.sin(2 * np.pi * (90 + 30 * np.sin(2 * np.pi * 7 * tch)) * tch) * 0.25 * np.sin(np.pi * tch / tch[-1])
    tf = np.arange(int(0.8 * SR)) / SR
    frenazo = np.sin(2 * np.pi * (900 - 300 * tf) * tf) * 0.18 * np.exp(-tf * 2) + rng.standard_normal(len(tf)) * 0.12 * np.exp(-tf * 3)
    agua = np.convolve(rng.standard_normal(n), np.ones(200) / 200, mode="same") * 0.7
    agua[: int(at("gancho", "río") * SR)] *= 0.1
    agua[int(S["dato"]["ini"] * SR):] *= 0.1
    sfx += agua
    poner(frenazo, 0.0, 1.0)
    poner(splash, at("gancho", "río") - 0.05, 1.3)
    poner(boom, at("gancho", "río"), 1.0)
    poner(ding, at("gancho", "minuto"), 0.8)
    for s in segs[1:]:
        poner(gs.whoosh(), s["ini"] - 0.15, 0.6)
    for i in range(3):
        poner(chirrido, S["puerta"]["ini"] + 0.1 + i * 0.6, 0.8)
    poner(boom, at("puerta", "imposible"), 0.9)
    x = S["mito"]["ini"]
    while x < S["mito"]["fin"]:
        poner(blup, x + rng.uniform(0, 0.2), 0.7)
        x += 0.35
    poner(boom * 1.3, at("mito", "error"), 1.1)
    poner(boom, at("mito", "aire"), 1.0)
    for w in ("cinturón", "ventanilla", "sal"):
        poner(ding, at("salida", w), 0.9)
    for i in range(3):
        poner(crack, at("salida", "martillo") + 0.1 + i * 0.18, 0.9)
    poner(splash * 0.6, at("salida", "sal") + 0.3, 0.8)
    x = S["dato"]["ini"]
    while x < S["dato"]["fin"]:
        poner(tic, x, 0.8)
        x += 0.5
    poner(ding, at("dato", "Primero"), 1.0)
    poner(ding, at("cierre", "Esto"), 1.0)
    mus = st.musica_tension(segs, n)
    env = np.convolve(np.abs(voz), np.ones(int(0.05 * SR)) / int(0.05 * SR), mode="same")
    env = np.convolve(np.clip(env / 0.05, 0, 1), np.ones(int(0.25 * SR)) / int(0.25 * SR), mode="same")
    duck = 1 - 0.7 * env
    mezcla = np.clip(voz * 1.1 + (sfx * 0.9 + mus) * duck, -1, 1)
    wav = SALIDA / "coche_agua.wav"
    with wave.open(str(wav), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes((mezcla * 32767).astype(np.int16).tobytes())

    niveles = [(s["ini"], s["fin"], s["peligro"]) for s in segs]

    def nivel_en(tt_):
        for i, (a, b, n_) in enumerate(niveles):
            if a <= tt_ < b:
                previo = niveles[i - 1][2] if i > 0 else n_
                return previo + (n_ - previo) * eo(cl((tt_ - a) / 0.6))
        return 0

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
            render(int(seg_t * FPS)).save(SALIDA / f"cag_test_{seg_t:05.1f}.png")
        wav.unlink()
        print("segmentos:", [(s["tipo"], round(s["ini"], 1), round(s["fin"], 1)) for s in segs])
        return
    mp4 = SALIDA / "coche_agua.mp4"
    ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                           "-r", str(FPS), "-i", "pipe:0", "-i", str(wav), "-c:v", "libx264", "-preset", "medium",
                           "-crf", "19", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-shortest",
                           "-movflags", "+faststart", str(mp4)], stdin=subprocess.PIPE)
    for fi in range(int(total * FPS)):
        ff.stdin.write(render(fi).tobytes())
    ff.stdin.close()
    ff.wait()
    wav.unlink()
    print("Listo:", mp4)


if __name__ == "__main__":
    os.environ.setdefault("SSL_CERT_FILE", "/root/.ccr/ca-bundle.crt")
    if len(sys.argv) > 1:
        main([float(x) for x in sys.argv[1:]])
    else:
        main()
