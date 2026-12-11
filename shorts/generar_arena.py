#!/usr/bin/env python3
"""Short: ¿Qué pasa si caes en arenas movedizas? (con Palito).

Uso:
    python3 shorts/generar_arena.py            # vídeo completo
    python3 shorts/generar_arena.py 1.0 5.5    # fotogramas de prueba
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
from generar_cielo import AMARILLO, BLANCO, BLACK, F, cabecera, cl, eb, eo, pildora, subtitulo, texto  # noqa: E402
import generar_stickman as st  # noqa: E402
from generar_stickman import W, H, FPS, SR, SALIDA, NEGRO, camara, sello, stick, tpal, vineta  # noqa: E402
from generar_palito2 import VOZ_N, VOZ_P, burbuja_palito  # noqa: E402
from generar_rayo import tachar, coche  # noqa: E402
from generar_avion import flecha  # noqa: E402

ESCENAS = [
    {"tipo": "gancho", "lineas": [("N", "Palito ha pisado arenas movedizas… y se está hundiendo.")]},
    {"tipo": "mito", "lineas": [("N", "En las películas te traga entero. Mentira. La arena movediza pesa el doble que tú, así que flotas: como mucho, te hundes hasta la cintura.")]},
    {"tipo": "trampa", "lineas": [("P", "¡Mi pierna no sale!"),
                                  ("N", "El problema es salir. Para sacar una pierna de golpe, haría falta la fuerza de levantar un coche.")]},
    {"tipo": "truco", "lineas": [("N", "El truco: mueve las piernas despacito, para que entre agua. Túmbate hacia atrás, como si flotaras en la piscina. Y sal poco a poco.")]},
    {"tipo": "cierre", "lineas": [("P", "¡Libre!"),
                                  ("N", "Sígueme para ver qué le pasa a Palito mañana. Esto es lo último… y ya.")]},
]

NIVEL = 1420          # superficie de la arena movediza
POZO = (540, 1440, 430, 120)  # cx, cy, rx, ry
FONDOS = {}
ARENA = (196, 160, 104)
ARENA_OSC = (150, 116, 70)


# ------------------------------------------------------------------ fondos
def palmera(d, x, base, h, s=1.0, col=(30, 90, 50)):
    tronco = [(x + math.sin(i / 10) * 30 * s, base - h * i / 10) for i in range(11)]
    d.line(tronco, fill=(120, 80, 45), width=int(34 * s), joint="curve")
    tx, ty = tronco[-1]
    for a in range(0, 360, 45):
        r = math.radians(a)
        pts = [(tx, ty)]
        for j in range(1, 6):
            pts.append((tx + math.cos(r) * 46 * j * s, ty + math.sin(r) * 22 * j * s + (j ** 2) * 6 * s))
        d.line(pts, fill=col, width=int(30 * s), joint="curve")


def fondo_jungla():
    img = st.grad((255, 196, 120), (255, 236, 190))
    d = ImageDraw.Draw(img, "RGBA")
    d.ellipse([700, 420, 900, 620], fill=(255, 246, 200))
    for i, (x, h, s, c) in enumerate([(80, 700, 1.0, (60, 110, 70)), (980, 650, 0.95, (60, 110, 70)), (300, 420, 0.6, (110, 150, 100)),
                                       (780, 380, 0.55, (110, 150, 100))]):
        palmera(d, x, 1270, h, s, c)
    d.rectangle([0, 1250, W, H], fill=ARENA)
    rnd = random.Random(2)
    for _ in range(140):
        x, y = rnd.uniform(0, W), rnd.uniform(1260, H)
        d.ellipse([x - 4, y - 2, x + 4, y + 2], fill=(175, 140, 90))
    cx, cy, rx, ry = POZO
    d.ellipse([cx - rx - 20, cy - ry - 10, cx + rx + 20, cy + ry + 10], fill=(170, 132, 82))
    d.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=ARENA_OSC)
    return img


# ------------------------------------------------------------------ Palito hundido
def palito_hundido(fr, x, hundido, t, pose=None, cara="susto", ang=0, nivel=NIVEL):
    """Dibuja a Palito con los pies a `hundido` px bajo la superficie, recortado por la arena."""
    capa = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    pts = None
    if ang:
        st.stick_rotado(capa, x, nivel + hundido, ang, pose=pose, cara=cara, t=t, mira=1)
    else:
        pts = stick(ImageDraw.Draw(capa, "RGBA"), x, nivel + hundido, 1.0, pose, cara=cara, t=t, mira=1, bob=False)
    a = np.array(capa)
    corte = int(nivel)
    a[corte:, :, 3] = 0
    fr.alpha_composite(Image.fromarray(a))
    d = ImageDraw.Draw(fr, "RGBA")
    rw = 150 if not ang else 330
    for j in range(3):
        r = ((t * 0.8 + j / 3) % 1)
        d.ellipse([x - rw * (0.6 + r) - (180 if ang else 0), nivel - 14 * (0.6 + r), x + rw * (0.6 + r) - (180 if ang else 0), nivel + 14 * (0.6 + r)],
                  outline=(120, 90, 50, int(200 * (1 - r))), width=5)
    return pts


def burbujas(d, t, k, cx=540, n=6):
    if k <= 0:
        return
    rnd = random.Random(int(t * 3))
    for i in range(n):
        x = cx + rnd.uniform(-330, 330)
        y = NIVEL + rnd.uniform(-10, 60)
        r = ((t * 2 + i * 0.37) % 1) * 26 * k
        d.ellipse([x - r, y - r * 0.6, x + r, y + r * 0.6], outline=(110, 82, 45), width=4)


def balanza(ui, k, t):
    if k <= 0:
        return
    d = ImageDraw.Draw(ui, "RGBA")
    cx, cy = W / 2, 1000
    ang = math.radians(-14 * eo(k))
    L = 340
    a = (cx - math.cos(ang) * L, cy - math.sin(ang) * L)
    b = (cx + math.cos(ang) * L, cy + math.sin(ang) * L)
    d.polygon([(cx, cy), (cx - 70, cy + 330), (cx + 70, cy + 330)], fill=(90, 70, 50))
    d.line([a, b], fill=(90, 70, 50), width=22)
    for (x, y), lado in ((a, 0), (b, 1)):
        d.line([(x, y), (x - 110, y + 150)], fill=(90, 70, 50), width=6)
        d.line([(x, y), (x + 110, y + 150)], fill=(90, 70, 50), width=6)
        d.chord([x - 140, y + 90, x + 140, y + 210], 0, 180, fill=(120, 95, 65))
        if lado == 0:
            stick(d, x, y + 145, 0.32, cara="feliz", t=t, bob=False)
            texto(d, (x, y + 250), "TÚ", 56, BLANCO, stroke=7)
        else:
            d.ellipse([x - 120, y + 40, x + 120, y + 160], fill=ARENA_OSC)
            texto(d, (x, y + 250), "ARENA ×2", 56, AMARILLO, stroke=7)


def checklist(ui, items, ks):
    d = ImageDraw.Draw(ui, "RGBA")
    y = 360
    for txt, k in zip(items, ks):
        if k <= 0:
            y += 110
            continue
        kk = eb(cl(k / 0.15))
        d.rounded_rectangle([70, y, 70 + int(940 * max(kk, .05)), y + 90], 45, fill=(255, 255, 255, 235))
        if kk > 0.6:
            d.ellipse([90, y + 15, 150, y + 75], fill=(40, 190, 100))
            d.line([(104, y + 45), (117, y + 58), (138, y + 30)], fill=BLANCO, width=8)
            d.text((175, y + 45), txt, font=F(BLACK, 44), fill=(20, 24, 40), anchor="lm")
        y += 110


# ------------------------------------------------------------------ escenas
def esc_gancho(fr, ui, p, e, ctx):
    t = ctx["t"]
    fr.alpha_composite(FONDOS["jungla"])
    hund = 110 + 120 * eo(p)
    v = math.sin(t * 14)
    palito_hundido(fr, 540, hund, t, dict(lean=0, piernas=[(8, 0), (-8, 0)], brazos=[(125 + 15 * v, 150), (-125 + 15 * v, -150)]))
    burbujas(ImageDraw.Draw(fr, "RGBA"), t, 1.0)
    du = ImageDraw.Draw(ui, "RGBA")
    k = eb(cl(p / 0.12))
    texto(du, (W / 2 + math.sin(t * 40) * 6, 430), "¡SE HUNDE!", int(170 * max(k, .05)), (255, 70, 50), stroke=14)
    ctx["vig"] = ((200, 0, 20), 0.5 + 0.3 * (math.sin(t * 10) > 0))
    ctx["cam"] = (1.0 + 0.25 * eo(p), 540, 1150, math.sin(t * 45) * 6, 0)


def esc_mito(fr, ui, p, e, ctx):
    t = ctx["t"]
    pm = tpal(e, "mentira", defecto=0.18)
    pd = tpal(e, "doble", defecto=0.4)
    pc = tpal(e, "cintura", defecto=0.85)
    du = ImageDraw.Draw(ui, "RGBA")
    fr.alpha_composite(FONDOS["jungla"])
    if p < pm + 0.06:
        hund = 230 + 600 * eo(cl(p / max(pm, 0.1)))
        palito_hundido(fr, 540, hund, t, dict(lean=0, piernas=[(8, 0), (-8, 0)], brazos=[(130, 150), (-130, -150)]))
        sep = Image.new("RGBA", (W, H), (120, 80, 30, 90))
        fr.alpha_composite(sep)
        d = ImageDraw.Draw(fr, "RGBA")
        for y in range(0, H, 140):
            d.rectangle([0, y, 50, y + 70], fill=(20, 20, 20))
            d.rectangle([W - 50, y, W, y + 70], fill=(20, 20, 20))
        texto(du, (W / 2, 430), "EN LAS PELIS…", 110, BLANCO, stroke=11)
        if p > pm:
            tachar(ui, W / 2, 1150, 300, cl((p - pm) / 0.06))
            sello(ui, "MENTIRA", cl((p - pm) / 0.05), y=640, col=(230, 30, 40), size=130)
        ctx["cam"] = (1.0, W / 2, H / 2)
    elif p < pc - 0.04:
        ui.alpha_composite(Image.new("RGBA", (W, H), (25, 20, 15, 200)))
        k = cl((p - pd + 0.05) / 0.12)
        texto(du, (W / 2, 420), "LA ARENA PESA", 96, BLANCO, stroke=10)
        if k > 0:
            texto(du, (W / 2, 540), "EL DOBLE QUE TÚ", int(100 * max(eb(k), .05)), AMARILLO, stroke=10)
        balanza(ui, k, t)
        pf = tpal(e, "flotas", defecto=0.65)
        if p > pf:
            pildora(du, W / 2, 1560, "así que FLOTAS", int(64 * max(eb(cl((p - pf) / 0.08)), .05)), (40, 190, 100), BLANCO)
        ctx["cam"] = (1.0, W / 2, H / 2)
    else:
        palito_hundido(fr, 540, 255, t, dict(lean=0, piernas=[(8, 0), (-8, 0)], brazos=[(115, 150), (-115, -150)]), cara="confuso")
        d = ImageDraw.Draw(ui, "RGBA")
        for x in range(120, 960, 50):
            d.line([(x, NIVEL - 6), (x + 28, NIVEL - 6)], fill=AMARILLO, width=8)
        k = eb(cl((p - pc + 0.04) / 0.08))
        sello(ui, "HASTA LA CINTURA", k, y=500, col=(40, 160, 80), size=84)
        ctx["cam"] = (1.0, W / 2, H / 2)


def esc_trampa(fr, ui, p, e, ctx):
    t = ctx["t"]
    fr.alpha_composite(FONDOS["jungla"])
    pg = tpal(e, "golpe", defecto=0.55)
    pc = tpal(e, "coche", defecto=0.85)
    fuerza = 1.0 if p < pg + 0.05 else 0.4
    v = math.sin(t * 22) * 8 * fuerza
    pts = palito_hundido(fr, 540, 255 - abs(v), t, dict(lean=-14 - v, piernas=[(8, 0), (-8, 0)], brazos=[(75, 150), (-75, -150)]), cara="susto")
    burbujas(ImageDraw.Draw(fr, "RGBA"), t, 0.6)
    du = ImageDraw.Draw(ui, "RGBA")
    if p < pg:
        texto(du, (W / 2 + math.sin(t * 40) * 5, 440), "¡ATRAPADO!", 130, (255, 80, 50), stroke=12)
    burbuja_palito(ui, e, ctx, (pts["cabeza"][0] - 100, pts["cabeza"][1] - 20))
    if p > pg:
        k = eb(cl((p - pg) / 0.1))
        pildora(du, W / 2, 420, "sacar una pierna DE GOLPE", int(56 * max(k, .05)), BLANCO, NEGRO)
    if p > pc - 0.08:
        k = eb(cl((p - pc + 0.08) / 0.1))
        capa = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        coche(capa, W / 2, 900 - (1 - k) * 500, 1.0, t)
        ui.alpha_composite(capa)
        flecha(du, (W / 2 - 380, 900), (W / 2 - 380, 640), AMARILLO, 24)
        flecha(du, (W / 2 + 380, 900), (W / 2 + 380, 640), AMARILLO, 24)
        texto(du, (W / 2, 1000), "= LEVANTAR UN COCHE", int(80 * max(k, .05)), AMARILLO, stroke=9)
        ctx["cam"] = (1.0, W / 2, H / 2, math.sin(t * 50) * 10 * max(0, 1 - (p - pc) / 0.1), 0)
    else:
        ctx["cam"] = (1.15, 540, 1150, math.sin(t * 50) * 4, 0)


def esc_truco(fr, ui, p, e, ctx):
    t = ctx["t"]
    fr.alpha_composite(FONDOS["jungla"])
    p1 = tpal(e, "despacito", defecto=0.15)
    p2 = tpal(e, "tumbate", defecto=0.45)
    p3 = tpal(e, "poco", defecto=0.85)
    d = ImageDraw.Draw(fr, "RGBA")
    if p < p2:
        v = math.sin(t * 6) * 10
        palito_hundido(fr, 540, 255, t, dict(lean=v * 0.6, piernas=[(8, 0), (-8, 0)], brazos=[(70, 20), (-70, -20)]), cara="listo")
        rnd = random.Random(int(t * 5))
        for _ in range(10):
            x = 540 + rnd.uniform(-200, 200)
            y = NIVEL - rnd.uniform(0, 40)
            d.ellipse([x - 9, y - 12, x + 9, y + 12], fill=(90, 170, 255))
    elif p < p3:
        k = eo(cl((p - p2) / 0.15))
        palito_hundido(fr, 650, 60, t, dict(lean=0, piernas=[(60, 0), (40, 0)], brazos=[(150, 170), (130, 160)]), cara="feliz", ang=75 * k + 0.01)
    else:
        k = eo(cl((p - p3) / 0.15))
        palito_hundido(fr, 650 - 520 * k, 60 - 30 * k, t, dict(lean=0, piernas=[(60, 0), (40, 0)], brazos=[(150, 170), (130, 160)]), cara="feliz", ang=75)
    checklist(ui, ["Mueve las piernas despacio", "Túmbate hacia atrás", "Sal poco a poco"],
              [p - p1, p - p2, p - p3])
    ctx["cam"] = (1.0, W / 2, H / 2)


def esc_cierre(fr, ui, p, e, ctx):
    t = ctx["t"]
    lins = e["lin"]
    p2 = (lins[1]["ini"] - e["ini"]) / (e["fin"] - e["ini"])
    pf = tpal(e, "esto", defecto=0.85)
    du = ImageDraw.Draw(ui, "RGBA")
    if p < p2:
        fr.alpha_composite(FONDOS["jungla"])
        d = ImageDraw.Draw(fr, "RGBA")
        salto = abs(math.sin(t * 7)) * 70
        pts = stick(d, 180, 1330 - salto, 0.8, dict(lean=0, piernas=[(15, 20), (-15, 20)], brazos=[(160, 175), (160, 175)]), cara="feliz", t=t, bob=False)
        burbuja_palito(ui, e, ctx, (pts["cabeza"][0] + 120, pts["cabeza"][1] + 30))
        sello(ui, "¡SALVADO!", cl(p / 0.1), y=460, col=(40, 160, 80), size=120)
        ctx["cam"] = (1.0, W / 2, H / 2)
    else:
        fr.alpha_composite(st.grad((10, 14, 40), (30, 20, 70)))
        d = ImageDraw.Draw(fr, "RGBA")
        k = eb(cl((p - p2) / 0.12))
        stick(d, W / 2, 1560, 0.6, dict(lean=0, piernas=[(12, 0), (-12, 0)], brazos=[(160, 175), (160, 175)]), cara="feliz", t=t)
        texto(du, (W / 2, 420), "SÍGUEME", int(150 * max(k, .05)), AMARILLO, stroke=13)
        texto(du, (W / 2, 560), "mañana, otra de Palito", int(60 * max(k, .05)), BLANCO, stroke=7)
        if p > pf:
            k2 = eb(cl((p - pf) / 0.1))
            gs.rayo(du, W / 2 - 60, 650, 170, AMARILLO)
            texto(du, (W / 2, 900), "LO ÚLTIMO Y YA", int(90 * max(k2, .05)), BLANCO, stroke=9)
        ctx["cam"] = (1.0, W / 2, H / 2)


ESC = {"gancho": esc_gancho, "mito": esc_mito, "trampa": esc_trampa, "truco": esc_truco, "cierre": esc_cierre}
st.INTENSIDAD.update({"gancho": 1.0, "mito": 0.6, "trampa": 0.9, "truco": 0.55, "cierre": 0.45})


def main(solo_frames=None):
    gc.ETIQUETA[0], gc.ETIQUETA[1] = "SUPERVIVENCIA", (255, 150, 40)
    FONDOS["jungla"] = fondo_jungla()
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

    rng = np.random.default_rng(4)
    tt = np.arange(int(0.3 * SR)) / SR
    boom = np.sin(2 * np.pi * (40 + 60 * np.exp(-tt * 10)) * tt) * np.exp(-tt * 6)
    ding = np.sin(2 * np.pi * 1320 * tt) * np.exp(-tt * 6) * 0.3 + np.sin(2 * np.pi * 1980 * tt) * np.exp(-tt * 8) * 0.15
    tg = np.arange(int(0.16 * SR)) / SR
    glup = np.sin(2 * np.pi * (180 + 500 * tg) * tg) * np.exp(-tg * 18) * 0.45
    tc = np.arange(int(0.5 * SR)) / SR
    chof = np.convolve(rng.standard_normal(len(tc)), np.ones(40) / 40, mode="same") * 3 * np.exp(-tc * 7)
    x = 0.1
    while x < S["mito"]["ini"] + 1.5:
        poner(glup, x + rng.uniform(0, 0.1), rng.uniform(0.6, 1.0))
        x += 0.32
    poner(chof, 0.0, 1.2)
    for s in segs[1:]:
        poner(gs.whoosh(), s["ini"] - 0.15, 0.6)
    poner(boom, at("mito", "mentira"), 1.0)
    poner(ding, at("mito", "flotas"), 1.0)
    poner(ding, at("mito", "cintura"), 0.8)
    for f in (0.1, 0.25, 0.4):
        poner(chof, at("trampa", frac=f), 0.9)
    poner(boom * 1.3, at("trampa", "coche"), 1.2)
    for w in ("despacito", "tumbate", "poco"):
        poner(ding, at("truco", w), 0.9)
    poner(chof, at("truco", "poco"), 0.7)
    poner(ding, S["cierre"]["ini"], 1.2)
    poner(ding, at("cierre", "sigueme"), 1.0)
    mus = st.musica_tension(segs, len(voz))
    mezcla = np.clip(voz + sfx * 0.9 + mus, -1, 1)
    wav = SALIDA / "arenas_movedizas.wav"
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
        subtitulo(frame, s["pal_n"], tt_)
        return frame.convert("RGB")

    if solo_frames:
        for seg_t in solo_frames:
            render(int(seg_t * FPS)).save(SALIDA / f"arena_test_{seg_t:05.1f}.png")
        wav.unlink()
        print("segmentos:", [(s["tipo"], round(s["ini"], 1), round(s["fin"], 1)) for s in segs])
        return
    mp4 = SALIDA / "arenas_movedizas.mp4"
    ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                           "-r", str(FPS), "-i", "pipe:0", "-i", str(wav), "-c:v", "libx264", "-preset", "medium",
                           "-crf", "19", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-shortest",
                           "-movflags", "+faststart", str(mp4)], stdin=subprocess.PIPE)
    for fi in range(int(total * FPS)):
        ff.stdin.write(render(fi).tobytes())
    ff.stdin.close()
    ff.wait()
    wav.unlink()
    render(int(1.5 * FPS)).save(SALIDA / "arenas_movedizas_portada.jpg", quality=92)
    print("Listo:", mp4)


if __name__ == "__main__":
    os.environ.setdefault("SSL_CERT_FILE", "/root/.ccr/ca-bundle.crt")
    if len(sys.argv) > 1:
        main([float(x) for x in sys.argv[1:]])
    else:
        main()
