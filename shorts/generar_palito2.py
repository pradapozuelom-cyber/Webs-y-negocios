#!/usr/bin/env python3
"""Palito, parte 2: ¿qué había en la cueva? (oso de las cavernas).
Con diálogos: narrador + voz de Palito con bocadillos.

Uso:
    python3 shorts/generar_palito2.py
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
from generar_stickman import (W, H, FPS, SR, SALIDA, SUELO, NEGRO, brillo, camara, fuego, hud, mamut, pinturas,  # noqa: E402
                              sello, stick, tpal, vineta)

VOZ_N = ("es-ES-AlvaroNeural", "+12%", "+0Hz")
VOZ_P = ("es-ES-AlvaroNeural", "+18%", "+35Hz")
MARRON = (105, 68, 40)
MARRON_C = (150, 105, 65)

ESCENAS = [
    {"tipo": "recap", "lineas": [("N", "En la parte uno, Palito se escondió de un mamut en una cueva. Pero algo respiraba en la oscuridad…")]},
    {"tipo": "oso", "lineas": [("N", "Era un oso de las cavernas. De pie medía unos tres metros… y pesaba hasta seiscientos kilos."),
                               ("P", "Vale… osito bonito… tranquilo…")]},
    {"tipo": "plantas", "lineas": [("N", "La buena noticia: según los científicos, comía sobre todo plantas."),
                                   ("P", "¡Uf! Menos mal…")]},
    {"tipo": "invierno", "lineas": [("N", "La mala: es invierno, y Palito lo acaba de despertar de su hibernación. Y un oso recién despertado… está de muy mal humor.")]},
    {"tipo": "antorcha", "lineas": [("N", "Palito agita la antorcha. Casi todos los animales le tienen miedo al fuego."),
                                    ("P", "¡Atrás! ¡Atrás!")]},
    {"tipo": "atrapado", "lineas": [("N", "Pero en la entrada, el mamut sigue esperando. Atrapado entre un oso y un mamut, a Palito solo le queda una idea… y es una locura. ¿Parte tres? Sígueme.")]},
]


# ------------------------------------------------------------------ personaje nuevo
def oso(d, cx, y, s, t, rugido=0.0, enfado=False, mira=1, alto=1.0, dormido=False):
    """Oso de las cavernas de pie. y = suelo. alto 0..1 = se levanta."""
    resp = math.sin(t * 2.2) * 6 * s
    top = y - (330 + 560 * alto) * s
    for sx in (-1, 1):
        d.rounded_rectangle([cx + sx * 95 * s - 55 * s, y - 230 * s, cx + sx * 95 * s + 55 * s, y], 40 * s, fill=MARRON)
        for k in range(3):
            x = cx + sx * 95 * s - 30 * s + k * 30 * s
            d.polygon([(x - 8 * s, y - 4), (x + 8 * s, y - 4), (x, y + 18 * s)], fill=(235, 225, 200))
    d.ellipse([cx - 210 * s, top + 170 * s - resp, cx + 210 * s, y - 120 * s], fill=MARRON)
    d.ellipse([cx - 130 * s, top + 290 * s, cx + 130 * s, y - 170 * s], fill=MARRON_C)
    hx, hy = cx + 20 * s * mira, top + 120 * s - resp
    brazo_alto = rugido
    for sx in (-1, 1):
        sh = (cx + sx * 170 * s, top + 280 * s)
        ang = math.radians(sx * (20 + 120 * brazo_alto) + math.sin(t * 6 + sx) * 6 * brazo_alto)
        mano = (sh[0] + math.sin(ang) * 230 * s, sh[1] + math.cos(ang) * 230 * s)
        d.line([sh, mano], fill=MARRON, width=int(85 * s))
        d.ellipse([mano[0] - 50 * s, mano[1] - 50 * s, mano[0] + 50 * s, mano[1] + 50 * s], fill=MARRON)
        for k in range(4):
            a = ang + (k - 1.5) * 0.35
            px, py = mano[0] + math.sin(a) * 50 * s, mano[1] + math.cos(a) * 50 * s
            d.line([(px, py), (px + math.sin(a) * 34 * s, py + math.cos(a) * 34 * s)], fill=(240, 235, 215), width=int(10 * s))
    for sx in (-1, 1):
        ex = hx + sx * 95 * s
        d.ellipse([ex - 48 * s, hy - 130 * s, ex + 48 * s, hy - 34 * s], fill=MARRON)
        d.ellipse([ex - 24 * s, hy - 106 * s, ex + 24 * s, hy - 58 * s], fill=MARRON_C)
    d.ellipse([hx - 140 * s, hy - 110 * s, hx + 140 * s, hy + 110 * s], fill=MARRON)
    d.ellipse([hx - 70 * s + 25 * s * mira, hy + 5 * s, hx + 70 * s + 25 * s * mira, hy + 100 * s], fill=MARRON_C)
    nx = hx + 25 * s * mira
    d.ellipse([nx - 26 * s, hy + 10 * s, nx + 26 * s, hy + 40 * s], fill=NEGRO)
    for sx in (-1, 1):
        ex = hx + sx * 55 * s + 10 * s * mira
        if dormido:
            d.arc([ex - 20 * s, hy - 40 * s, ex + 20 * s, hy - 15 * s], 0, 180, fill=NEGRO, width=int(7 * s))
        else:
            d.ellipse([ex - 15 * s, hy - 45 * s, ex + 15 * s, hy - 15 * s], fill=(255, 210, 40) if enfado else NEGRO)
            d.ellipse([ex - 6 * s, hy - 36 * s, ex + 6 * s, hy - 24 * s], fill=NEGRO)
            if enfado:
                d.line([(ex - 32 * s, hy - 70 * s + sx * 10 * s), (ex + 32 * s, hy - 70 * s - sx * 10 * s)], fill=NEGRO, width=int(12 * s))
    if rugido > 0.2:
        mo = rugido
        d.chord([nx - 55 * s, hy + 40 * s, nx + 55 * s, hy + (60 + 90 * mo) * s], 0, 360, fill=(90, 10, 20))
        for k in range(4):
            x = nx - 40 * s + k * 27 * s
            d.polygon([(x - 8 * s, hy + 45 * s), (x + 8 * s, hy + 45 * s), (x, hy + 70 * s)], fill=BLANCO)
    else:
        d.arc([nx - 25 * s, hy + 40 * s, nx + 25 * s, hy + 65 * s], 20, 160, fill=NEGRO, width=int(6 * s))
    return (hx, hy)


def bocadillo(ui, x, y, txt, k):
    if k <= 0:
        return
    d = ImageDraw.Draw(ui, "RGBA")
    f = F(BLACK, int(46 * max(k, .05)))
    lineas = []
    for w in txt.split():
        if lineas and d.textlength(lineas[-1] + " " + w, font=f) < 520:
            lineas[-1] += " " + w
        else:
            lineas.append(w)
    tw = max(d.textlength(li, font=f) for li in lineas)
    hh = len(lineas) * 56 * max(k, .05)
    x0 = min(max(x - tw / 2 - 30, 20), W - tw - 80)
    d.rounded_rectangle([x0, y - hh - 30, x0 + tw + 60, y + 10], 30, fill=BLANCO, outline=NEGRO, width=6)
    d.polygon([(x - 20, y + 6), (x + 20, y + 6), (x - 10, y + 50)], fill=BLANCO, outline=NEGRO)
    d.line([(x - 18, y + 7), (x + 18, y + 7)], fill=BLANCO, width=8)
    for i, li in enumerate(lineas):
        d.text((x0 + 30, y - hh - 10 + i * 56 * max(k, .05)), li, font=f, fill=NEGRO)


def entrada(d, t, trompa=True):
    d.rounded_rectangle([860, 980, 1140, 1560], 140, fill=(25, 35, 80))
    if trompa:
        tr = [(1000 - f * 200, 1180 + math.sin(t * 9 + f * 4) * 80 * f) for f in [k / 8 for k in range(9)]]
        d.line(tr, fill=(125, 78, 50), width=46, joint="curve")
        d.ellipse([930, 1060, 1100, 1220], fill=(125, 78, 50))
        d.ellipse([960, 1110, 985, 1135], fill=NEGRO)


def luz(fr, x, y, nivel, base=160):
    fr.alpha_composite(Image.new("RGBA", (W, H), (0, 0, 0, base)))
    brillo(fr, x, y, nivel)


def antorcha(d, h, t, agita=0.0):
    ang = math.sin(t * 14) * 0.5 * agita
    top = (h[0] + math.sin(ang) * 90, h[1] - math.cos(ang) * 90)
    d.line([h, top], fill=(100, 60, 30), width=14)
    fuego(d, top[0], top[1] + 5, 0.45 + 0.05 * math.sin(t * 20), t)
    return top


# ------------------------------------------------------------------ escenas
FONDOS = {}


def lineas_de(e, quien):
    return [li for li in e["lin"] if li["quien"] == quien]


def burbuja_palito(ui, e, ctx, cabeza):
    for li in lineas_de(e, "P"):
        if li["ini"] - 0.05 <= ctx["t"] <= li["fin"] + 0.4:
            k = eb(cl((ctx["t"] - li["ini"] + 0.05) / 0.2))
            bocadillo(ui, cabeza[0] + 40, cabeza[1] - 130, li["texto"], k)


def esc_recap(fr, ui, p, e, ctx):
    t = ctx["t"]
    fr.alpha_composite(FONDOS["cueva"])
    d = ImageDraw.Draw(fr, "RGBA")
    pinturas(d, 0.6, 0.6, 0.6)
    entrada(d, t)
    pts = stick(d, 560, SUELO, 1.0, dict(lean=0, piernas=[(8, 0), (-8, 0)], brazos=[(120, 150), (-18, -18)]), cara="susto", t=t, sombrero="pelo", mira=-1)
    top = antorcha(d, pts["mano0"], t)
    luz(fr, top[0], top[1] - 40, 0.4 + 0.2 * abs(math.sin(t * 13)), 175)
    d2 = ImageDraw.Draw(fr, "RGBA")
    parp = 1 - max(0, math.sin(t * 1.7)) ** 30
    for ex in (190, 300):
        d2.ellipse([ex - 38, 930 - 22 * parp, ex + 38, 930 + 22 * parp], fill=(255, 220, 40))
        d2.ellipse([ex - 8, 930 - 18 * parp, ex + 8, 930 + 18 * parp], fill=(20, 10, 0))
    sello(ui, "PARTE 2", cl(p / 0.12), y=430, col=(230, 30, 50), size=110)
    ctx["vig"] = ((0, 0, 0), 1.0)
    ctx["hud"] = (1.0, 0.1, 1)
    ctx["cam"] = (1.2 + 0.4 * eo(p), 330, 1000)


def esc_oso(fr, ui, p, e, ctx):
    t = ctx["t"]
    fr.alpha_composite(FONDOS["cueva"])
    d = ImageDraw.Draw(fr, "RGBA")
    pinturas(d, 0.6, 0.6, 0.6)
    entrada(d, t)
    po = tpal(e, "oso", defecto=0.1)
    pm = tpal(e, "metros", defecto=0.3)
    pk = tpal(e, "seiscientos", defecto=0.5)
    alto = eo(cl((p - po) / 0.15))
    rug = eo(cl((p - pm + 0.05) / 0.06)) * (1 - cl((p - pk - 0.08) / 0.08))
    oso(d, 280, SUELO + 10, 1.05, t, rugido=rug, alto=0.35 + 0.65 * alto, mira=1)
    pts = stick(d, 660, SUELO, 1.0, dict(lean=-6, piernas=[(8, 0), (-8, 0)], brazos=[(120, 150), (40, 70)]),
                cara="susto", t=t, sombrero="pelo", mira=-1)
    top = antorcha(d, pts["mano0"], t)
    luz(fr, top[0] - 150, top[1], 0.75, 80)
    if p < pm:
        texto(ImageDraw.Draw(ui, "RGBA"), (W / 2, 430), "OSO DE LAS CAVERNAS", int(80 * max(eb(cl((p - po) / 0.1)), .05)), AMARILLO, stroke=8)
    if pm <= p < pk:
        sello(ui, "3 METROS", cl((p - pm) / 0.1), y=430, size=110)
    if p >= pk:
        sello(ui, "600 KG", cl((p - pk) / 0.1), y=430, size=120)
    burbuja_palito(ui, e, ctx, pts["cabeza"])
    ctx["hud"] = (1.0, 0.1, 1)
    if pm <= p < pk + 0.1:
        ctx["cam"] = (1.08, W / 2, H / 2, math.sin(t * 70) * 12, math.cos(t * 60) * 10)
    else:
        ctx["cam"] = (1.5 - 0.5 * alto, 420, 1000)


def esc_plantas(fr, ui, p, e, ctx):
    t = ctx["t"]
    fr.alpha_composite(FONDOS["cueva"])
    d = ImageDraw.Draw(fr, "RGBA")
    pinturas(d, 0.6, 0.6, 0.6)
    entrada(d, t)
    oso(d, 300, SUELO + 10, 1.05, t, mira=1)
    for i in range(3):
        x = 460 + i * 30
        d.line([(x, SUELO), (x - 20 + i * 20, SUELO - 70)], fill=(80, 150, 60), width=8)
        d.ellipse([x - 30 + i * 20, SUELO - 100, x - 0 + i * 20, SUELO - 60], fill=(100, 180, 70))
    alivio = p > tpal(e, "uf", defecto=0.7)
    pts = stick(d, 700, SUELO, 1.0, dict(lean=0, piernas=[(8, 0), (-8, 0)], brazos=[(120, 150), (-18, -18)] if not alivio else [(120, 150), (160, -20)]),
                cara="feliz" if alivio else "susto", t=t, sombrero="pelo", mira=-1)
    top = antorcha(d, pts["mano0"], t)
    luz(fr, top[0] - 150, top[1], 0.75, 70)
    pc = tpal(e, "plantas", defecto=0.5)
    if p > pc - 0.05:
        pildora(ImageDraw.Draw(ui, "RGBA"), W / 2, 470, "comía sobre todo PLANTAS", int(58 * max(eb(cl((p - pc + 0.05) / 0.1)), .05)), (90, 190, 80), NEGRO)
    texto(ImageDraw.Draw(ui, "RGBA"), (W / 2, 360), "LA BUENA NOTICIA", int(70 * max(eb(cl(p / 0.1)), .05)), (110, 230, 120), stroke=7)
    burbuja_palito(ui, e, ctx, pts["cabeza"])
    ctx["hud"] = (1.0, 0.1, 1)
    ctx["cam"] = (1.15, 480, 1100)


def esc_invierno(fr, ui, p, e, ctx):
    t = ctx["t"]
    fr.alpha_composite(FONDOS["cueva"])
    d = ImageDraw.Draw(fr, "RGBA")
    pinturas(d, 0.6, 0.6, 0.6)
    entrada(d, t)
    ph = tpal(e, "hibernacion", defecto=0.35)
    pmh = tpal(e, "malhumor", defecto=0.85)
    pmh = tpal(e, "humor", defecto=0.85)
    enf = p > ph
    rug = eo(cl((p - pmh + 0.12) / 0.08))
    oso(d, 300, SUELO + 10, 1.1, t, rugido=rug, enfado=enf, mira=1)
    pts = stick(d, 720, SUELO, 1.0, dict(lean=-10, piernas=[(8, 0), (-8, 0)], brazos=[(120, 150), (150, 170)]), cara="susto", t=t, sombrero="pelo", mira=-1)
    top = antorcha(d, pts["mano0"], t)
    luz(fr, top[0] - 150, top[1], 0.7, 85)
    du = ImageDraw.Draw(ui, "RGBA")
    texto(du, (W / 2, 360), "LA MALA", int(80 * max(eb(cl(p / 0.08)), .05)), (255, 70, 70), stroke=8)
    if p > ph:
        pildora(du, W / 2, 470, "lo has despertado de su HIBERNACIÓN", int(46 * max(eb(cl((p - ph) / 0.08)), .05)), (120, 190, 255), NEGRO)
    if rug > 0.3:
        texto(du, (W / 2 + math.sin(t * 50) * 10, 620), "¡GRAAAAR!", 140, (255, 60, 60), stroke=12)
        ctx["vig"] = ((200, 0, 20), 0.9)
        ctx["cam"] = (1.5, 330, 950, math.sin(t * 70) * 16, math.cos(t * 60) * 12)
    else:
        ctx["cam"] = (1.0 + 0.3 * eo(cl(p / 0.8)), 400, 1050)
    ctx["hud"] = (1.0, 0.1, 1)


def esc_antorcha(fr, ui, p, e, ctx):
    t = ctx["t"]
    fr.alpha_composite(FONDOS["cueva"])
    d = ImageDraw.Draw(fr, "RGBA")
    pinturas(d, 0.6, 0.6, 0.6)
    entrada(d, t)
    retro = eo(cl((p - 0.25) / 0.6))
    oso(d, 300 - 160 * retro, SUELO + 10, 1.1 - 0.1 * retro, t, rugido=0.4 * (1 - retro), enfado=True, mira=1)
    avance = 640 - 140 * retro
    pts = stick(d, avance, SUELO, 1.0, dict(lean=14, piernas=[(25, 0), (-15, 0)], brazos=[(110 + 25 * math.sin(t * 14), 120 + 30 * math.sin(t * 14)), (-30, -30)]),
                cara="listo", t=t, sombrero="pelo", mira=-1)
    top = antorcha(d, pts["mano0"], t, agita=1.0)
    rnd = random.Random(int(t * 20))
    for _ in range(10):
        a = rnd.uniform(0, 6.28)
        l = rnd.uniform(20, 120)
        d.line([top, (top[0] + math.cos(a) * l, top[1] + math.sin(a) * l)], fill=(255, 220, 90), width=4)
    luz(fr, top[0], top[1], 0.9, 70)
    pf = tpal(e, "fuego", defecto=0.5)
    if p > pf - 0.05:
        pildora(ImageDraw.Draw(ui, "RGBA"), W / 2, 470, "los animales temen al FUEGO", int(54 * max(eb(cl((p - pf + 0.05) / 0.1)), .05)), (255, 140, 40), NEGRO)
    burbuja_palito(ui, e, ctx, pts["cabeza"])
    ctx["hud"] = (1.0, 0.1, 1)
    ctx["cam"] = (1.1, 450, 1050, math.sin(t * 30) * 4, 0)


def esc_atrapado(fr, ui, p, e, ctx):
    t = ctx["t"]
    fr.alpha_composite(FONDOS["cueva"])
    d = ImageDraw.Draw(fr, "RGBA")
    pinturas(d, 0.6, 0.6, 0.6)
    pe = tpal(e, "entrada", defecto=0.12)
    pi = tpal(e, "idea", defecto=0.6)
    pp = tpal(e, "parte", defecto=0.85)
    entrada(d, t)
    oso(d, 130, SUELO + 10, 0.95, t, enfado=True, mira=1, rugido=0.3 + 0.2 * math.sin(t * 3))
    idea = p > pi
    pts = stick(d, 560, SUELO, 1.0, dict(lean=0, piernas=[(8, 0), (-8, 0)], brazos=[(120, 150), (160, 175) if idea else (-18, -18)]),
                cara="listo" if idea else "susto", t=t, sombrero="pelo", mira=1 if (p > pe and not idea) else -1)
    top = antorcha(d, pts["mano0"], t)
    luz(fr, top[0], top[1] - 40, 0.7, 80)
    du = ImageDraw.Draw(ui, "RGBA")
    if pe <= p < pi:
        texto(du, (W / 2, 400), "ATRAPADO", int(140 * max(eb(cl((p - pe) / 0.08)), .05)), (255, 70, 70), stroke=12)
        ctx["vig"] = ((200, 0, 20), 0.6 + 0.3 * math.sin(t * 8))
    if idea:
        h = pts["cabeza"]
        k = eb(cl((p - pi) / 0.08))
        fr2 = ImageDraw.Draw(fr, "RGBA")
        bx, by = h[0], h[1] - 200
        brillo(fr, bx, by, 0.8 * k, col=(255, 240, 120), r=260)
        fr2 = ImageDraw.Draw(fr, "RGBA")
        r = 55 * k
        fr2.ellipse([bx - r, by - r, bx + r, by + r], fill=(255, 235, 90), outline=NEGRO, width=5)
        fr2.rectangle([bx - 22 * k, by + r - 5, bx + 22 * k, by + r + 30 * k], fill=(160, 160, 170), outline=NEGRO, width=4)
        texto(du, (W / 2, 400), "UNA IDEA…", int(110 * max(k, .05)), AMARILLO, stroke=10)
        texto(du, (W / 2, 510), "Y ES UNA LOCURA", int(70 * max(eb(cl((p - pi - 0.08) / 0.08)), .05)), BLANCO, stroke=7)
    if p > pp:
        k2 = eb(cl((p - pp) / 0.1))
        img = Image.new("RGBA", (W, 240), (0, 0, 0, 0))
        di = ImageDraw.Draw(img)
        di.rounded_rectangle([150, 20, W - 150, 220], 50, fill=(230, 30, 50, 240), outline=BLANCO, width=6)
        di.text((W / 2, 85), "PARTE 3 MUY PRONTO", font=F(BLACK, 54), fill=BLANCO, anchor="mm")
        di.text((W / 2, 160), "sígueme para no perdértela", font=F(XBOLD, 42), fill=AMARILLO, anchor="mm")
        img = img.rotate(-3 * k2, resample=3).resize((W, max(1, int(240 * max(k2, .05)))))
        ui.alpha_composite(img, (0, 1300))
    ctx["hud"] = (1.0, 0.1, 1)
    ctx["cam"] = (1.0 + 0.25 * eo(cl((p - pi) / 0.3)) if idea else 1.0, 560, 1000)


ESC = {"recap": esc_recap, "oso": esc_oso, "plantas": esc_plantas, "invierno": esc_invierno,
       "antorcha": esc_antorcha, "atrapado": esc_atrapado}
st.INTENSIDAD.update({"recap": 0.3, "oso": 0.8, "plantas": 0.3, "invierno": 1.0, "antorcha": 0.9, "atrapado": 0.55})


def main():
    gc.ETIQUETA[0], gc.ETIQUETA[1] = "HISTORIA", (240, 150, 40)
    FONDOS["cueva"] = st.cueva_fondo()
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
            dur = len(pcm) / SR + 0.2
            words = [(t + a, t + b, w) for a, b, w in pal]
            lin.append({"quien": quien, "texto": txt, "ini": t, "fin": t + dur - 0.2})
            pal_all += words
            if quien == "N":
                pal_n += words
            trozos.append(np.concatenate([pcm, np.zeros(int(dur * SR) - len(pcm), np.float32)]))
            t += dur
        t += 0.1
        trozos.append(np.zeros(int(0.1 * SR), np.float32))
        segs.append({**e, "ini": ini, "fin": t, "pal": pal_all, "pal_n": pal_n, "lin": lin})
        pcms.append(np.concatenate(trozos))
        print(f"  {e['tipo']}: {t - ini:.1f}s")
    cola = 1.3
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

    rng = np.random.default_rng(7)
    tt = np.arange(int(0.3 * SR)) / SR
    boom = np.sin(2 * np.pi * (40 + 60 * np.exp(-tt * 10)) * tt) * np.exp(-tt * 6) * 1.0
    t2 = np.arange(int(1.4 * SR)) / SR
    rugido = (np.sin(2 * np.pi * (75 + 25 * np.sin(2 * np.pi * 6 * t2)) * t2) * 0.55 + rng.standard_normal(len(t2)) * 0.18) * np.minimum(1, t2 * 6) * np.exp(-t2 * 1.2)
    t3 = np.arange(int(2.5 * SR)) / SR
    respira = np.convolve(rng.standard_normal(len(t3)), np.ones(120) / 120, mode="same") * 2.2 * (0.5 + 0.5 * np.sin(2 * np.pi * 0.8 * t3))
    th = np.arange(int(0.12 * SR)) / SR
    latido = np.sin(2 * np.pi * 55 * th) * np.exp(-th * 25) * 0.9
    ding = np.sin(2 * np.pi * 1320 * tt) * np.exp(-tt * 6) * 0.3 + np.sin(2 * np.pi * 1980 * tt) * np.exp(-tt * 8) * 0.15
    for s in segs[1:]:
        poner(gs.whoosh(), s["ini"] - 0.15, 0.6)
    poner(boom, 0.05, 0.9)
    poner(respira, at("recap", "oscuridad"), 1.0)
    poner(rugido, at("oso", "oso"), 0.8)
    poner(rugido, at("oso", "metros"), 1.2)
    poner(boom, at("oso", "seiscientos"), 1.0)
    poner(rugido * 1.3, at("invierno", "humor") - 0.2, 1.3)
    x = at("invierno", frac=0.0)
    while x < S["invierno"]["fin"]:
        poner(latido, x, 0.9)
        poner(latido, x + 0.16, 0.6)
        x += 0.5
    for i in range(6):
        poner(gs.whoosh(), at("antorcha", frac=0.1 + i * 0.13), 0.5)
    poner(ding, at("atrapado", "idea"), 1.2)
    mus = st.musica_tension(segs, len(voz))
    mezcla = np.clip(voz + sfx * 0.9 + mus, -1, 1)
    wav = SALIDA / "palito_parte2.wav"
    with wave.open(str(wav), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes((mezcla * 32767).astype(np.int16).tobytes())
    mp4 = SALIDA / "palito_parte2.mp4"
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
        frame = camara(frame, *ctx["cam"])
        if tt_ - s["ini"] < 0.12 and s is not segs[0]:
            frame = camara(frame, 1 + 0.08 * (1 - (tt_ - s["ini"]) / 0.12), W / 2, H / 2)
        if ctx["vig"]:
            v = vineta(ctx["vig"][0], ctx["vig"][1])
            if v is not None:
                frame.alpha_composite(v)
        frame.alpha_composite(ui)
        if ctx["hud"]:
            hud(frame, *ctx["hud"], tt_)
        cabecera(frame, tt_ / total)
        subtitulo(frame, s["pal_n"], tt_)
        ff.stdin.write(frame.convert("RGB").tobytes())
    ff.stdin.close()
    ff.wait()
    wav.unlink()
    print("Listo:", mp4)


if __name__ == "__main__":
    os.environ.setdefault("SSL_CERT_FILE", "/root/.ccr/ca-bundle.crt")
    main()
