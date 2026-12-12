#!/usr/bin/env python3
"""Short: ¿Qué pasa si se suelta el ascensor? (con Palito).

Uso:
    python3 shorts/generar_ascensor.py            # vídeo completo
    python3 shorts/generar_ascensor.py 1.0 5.5    # fotogramas de prueba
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
from generar_cielo import AMARILLO, BLANCO, BLACK, F, cabecera, cl, eb, eo, pildora, subtitulo, texto  # noqa: E402
import generar_stickman as st  # noqa: E402
from generar_stickman import W, H, FPS, SR, SALIDA, NEGRO, camara, sello, stick, tpal, vineta  # noqa: E402
from generar_palito2 import VOZ_N, VOZ_P, burbuja_palito  # noqa: E402
from generar_rayo import tachar, chispazos  # noqa: E402

ESCENAS = [
    {"tipo": "gancho", "lineas": [("N", "El ascensor de Palito se acaba de soltar… en el piso cuarenta.")]},
    {"tipo": "mito", "lineas": [("N", "Su plan: saltar justo antes del golpe. Error. Caes a la vez que el ascensor, a unos ciento setenta kilómetros por hora, y saltando solo le quitas unos diez."),
                                ("P", "¿Entonces qué hago?")]},
    {"tipo": "cables", "lineas": [("N", "Tranquilo: esto casi nunca pasa. Un ascensor cuelga de varios cables, y cada uno, él solito, podría aguantar el ascensor entero.")]},
    {"tipo": "freno", "lineas": [("N", "Y si se rompen todos, salta el freno de emergencia: unas garras que se clavan en los raíles. Lo inventó Elisha Otis hace más de ciento setenta años.")]},
    {"tipo": "cierre", "lineas": [("P", "¡Uf! Por las escaleras, mejor."),
                                  ("N", "Sígueme para más aventuras de Palito. Esto es lo último… y ya.")]},
]

CAB = (240, 560, 840, 1380)   # cabina: x0, y0, x1, y1
RAIL = (170, 910)
FONDOS = {}
METAL = (150, 158, 172)


# ------------------------------------------------------------------ dibujo
def hueco(fr, desplaz, oscuro=0.0):
    """Hueco del ascensor; `desplaz` mueve las marcas de piso hacia arriba (caída)."""
    fr.alpha_composite(FONDOS["hueco"])
    d = ImageDraw.Draw(fr, "RGBA")
    paso = 620
    off = desplaz % paso
    base = int(desplaz // paso)
    for i in range(-1, 5):
        y = i * paso - off + 200
        piso = 40 - ((base + i) % 34)
        d.rectangle([0, y, W, y + 26], fill=(70, 74, 90))
        d.rounded_rectangle([40, y + 50, 160, y + 130], 14, fill=(30, 32, 44))
        d.text((100, y + 90), str(max(piso, 0)), font=F(BLACK, 50), fill=(255, 200, 60), anchor="mm")
    for x in RAIL:
        d.rectangle([x - 16, 0, x + 16, H], fill=(110, 116, 130))
        d.rectangle([x - 6, 0, x + 6, H], fill=(175, 182, 196))
    if oscuro:
        fr.alpha_composite(Image.new("RGBA", (W, H), (0, 0, 0, int(160 * oscuro))))


def fondo_hueco():
    img = st.grad((34, 36, 50), (18, 19, 28))
    d = ImageDraw.Draw(img, "RGBA")
    rnd = random.Random(4)
    for _ in range(60):
        x, y = rnd.uniform(0, W), rnd.uniform(0, H)
        d.rectangle([x, y, x + rnd.uniform(40, 120), y + 6], fill=(44, 46, 62))
    return img


def cabina(fr, t, dy=0.0, luz=1.0, alarma=0.0, piso=None, cables=6, cable_k=None, garras=0.0, chispas=False):
    x0, y0, x1, y1 = CAB
    y0 += dy
    y1 += dy
    d = ImageDraw.Draw(fr, "RGBA")
    # cables
    if cables:
        for i in range(cables):
            cx = 440 + i * 40
            col = (200, 205, 215)
            if cable_k is not None and i == 2:
                col = (255, 214, 10)
            d.line([(cx, 0), (cx, y0)], fill=col, width=10 if col == (255, 214, 10) else 7)
    # garras de freno
    for x, lado in ((RAIL[0], -1), (RAIL[1], 1)):
        gy = y0 + 160
        cerr = 20 * garras
        d.rectangle([x - 60 + cerr * (0 if lado < 0 else 1), gy, x - 22 + cerr, gy + 120], fill=(200, 40, 40) if garras else (120, 125, 140))
        d.rectangle([x + 22 - cerr, gy, x + 60 - cerr * (1 if lado < 0 else 0), gy + 120], fill=(200, 40, 40) if garras else (120, 125, 140))
        d.line([(x, gy + 60), (x0 if lado < 0 else x1, gy + 60)], fill=(90, 95, 110), width=14)
        if chispas:
            chispazos(d, x, gy + 120, t, 10, 130, (255, 220, 80))
    # caja
    d.rectangle([x0, y0, x1, y1], fill=(96, 102, 118))
    inner = [x0 + 26, y0 + 26, x1 - 26, y1 - 26]
    c = int(200 * luz)
    d.rectangle(inner, fill=(c, int(c * 0.97), int(c * 0.9)))
    d.rectangle([inner[0], inner[3] - 90, inner[2], inner[3]], fill=(70, 74, 88))
    for x in range(inner[0] + 30, inner[2], 90):
        d.line([(x, inner[1] + 40), (x, inner[3] - 100)], fill=(c - 25, c - 27, c - 30), width=3)
    # pantalla de piso
    d.rounded_rectangle([W / 2 - 90, inner[1] + 20, W / 2 + 90, inner[1] + 110], 14, fill=(20, 20, 28))
    if piso is not None:
        d.text((W / 2, inner[1] + 65), piso, font=F(BLACK, 58), fill=(255, 60, 60) if alarma else (255, 200, 60), anchor="mm")
    if alarma:
        on = math.sin(t * 16) > 0
        d.ellipse([inner[2] - 80, inner[1] + 30, inner[2] - 30, inner[1] + 80], fill=(255, 40, 40) if on else (90, 20, 20))
    return inner


def velocimetro(ui, cx, cy, valor, maxv=200, r=180, etiqueta=""):
    d = ImageDraw.Draw(ui, "RGBA")
    d.pieslice([cx - r - 24, cy - r - 24, cx + r + 24, cy + r + 24], 180, 360, fill=(20, 22, 36, 235))
    d.arc([cx - r, cy - r, cx + r, cy + r], 180, 360, fill=(80, 85, 110), width=26)
    fin = 180 + 180 * min(valor, maxv) / maxv
    d.arc([cx - r, cy - r, cx + r, cy + r], 180, fin, fill=(255, 70, 60), width=26)
    a = math.radians(fin)
    d.line([(cx, cy), (cx + math.cos(a) * (r - 30), cy + math.sin(a) * (r - 30))], fill=BLANCO, width=12)
    d.ellipse([cx - 22, cy - 22, cx + 22, cy + 22], fill=BLANCO)
    texto(d, (cx, cy - 75), f"{int(valor)}", 80, BLANCO, stroke=6)
    texto(d, (cx, cy - 20), "km/h", 34, (190, 195, 215), stroke=4)
    if etiqueta:
        pildora(d, cx, 1540, etiqueta, 56, (255, 214, 10), NEGRO)


def palito_cabina(fr, inner, t, flota=0.0, cara="susto", brazos=None, salto=0.0):
    d = ImageDraw.Draw(fr, "RGBA")
    suelo = inner[3] - 90
    bob = math.sin(t * 9) * 14 * flota
    y = suelo - 60 * flota - bob - salto
    pose = dict(lean=0, piernas=[(25 * flota + 8, 30 * flota), (-25 * flota - 8, 30 * flota)],
                brazos=brazos or [(130 + 20 * math.sin(t * 12) * flota, 160), (-130 - 20 * math.sin(t * 12) * flota, -160)])
    return stick(d, W / 2 + 40, y, 0.78, pose, cara=cara, t=t, bob=False)


# ------------------------------------------------------------------ escenas
def esc_gancho(fr, ui, p, e, ctx):
    t = ctx["t"]
    tl = t - e["ini"]
    hueco(fr, 900 * tl * tl + 200 * tl)
    piso = max(40 - int(tl * tl * 3 + tl * 2), 30)
    inner = cabina(fr, t, luz=0.55 + 0.45 * (math.sin(t * 23) > -0.3), alarma=1.0, piso=str(piso), cables=0)
    palito_cabina(fr, inner, t, flota=1.0)
    du = ImageDraw.Draw(ui, "RGBA")
    k = eb(cl(p / 0.12))
    texto(du, (W / 2 + math.sin(t * 40) * 6, 400), "¡SE HA SOLTADO!", int(118 * max(k, .05)), (255, 70, 50), stroke=12)
    ctx["vig"] = ((220, 0, 20), 0.6 + 0.3 * (math.sin(t * 16) > 0))
    ctx["cam"] = (1.0 + 0.1 * eo(p), W / 2, 1000, math.sin(t * 60) * 10, math.cos(t * 47) * 8)


def esc_mito(fr, ui, p, e, ctx):
    t = ctx["t"]
    tl = t - e["ini"]
    pe = tpal(e, "error", defecto=0.18)
    pv = tpal(e, "ciento", defecto=0.4)
    pd = tpal(e, "diez", defecto=0.8)
    hueco(fr, 3000 + 2400 * tl)
    inner = cabina(fr, t, luz=0.7, alarma=1.0, piso="?", cables=0)
    saltando = p < pe + 0.1
    salto = abs(math.sin(t * 4)) * 90 if saltando else 0
    pts = palito_cabina(fr, inner, t, flota=0.4 if not saltando else 0.0, salto=salto,
                        brazos=[(160, 175), (160, 175)] if saltando else None, cara="listo" if p < pe else "susto")
    du = ImageDraw.Draw(ui, "RGBA")
    if p < pe:
        pildora(du, W / 2, 420, "PLAN: SALTAR JUSTO ANTES", 56, BLANCO, NEGRO)
    else:
        if p < pv:
            sello(ui, "NO SIRVE", cl((p - pe) / 0.06), y=430, col=(220, 30, 40), size=120)
        if p > pv - 0.03:
            v = 172 if p < pd else 172 - 10 * eo(cl((p - pd) / 0.08))
            velocimetro(ui, W / 2, 510, v, etiqueta="-10 km/h saltando" if p > pd else "cayendo")
    burbuja_palito(ui, e, ctx, (pts["cabeza"][0] - 170, pts["cabeza"][1] + 300))
    ctx["cam"] = (1.0, W / 2, H / 2, math.sin(t * 60) * 6, 0)


def esc_cables(fr, ui, p, e, ctx):
    t = ctx["t"]
    pc = tpal(e, "cables", defecto=0.4)
    pu = tpal(e, "solito", defecto=0.65)
    hueco(fr, 0)
    inner = cabina(fr, t, piso="40", cables=6, cable_k=1.0 if p > pu else None)
    palito_cabina(fr, inner, t, flota=0.0, cara="confuso", brazos=[(30, 60), (-30, -60)])
    du = ImageDraw.Draw(ui, "RGBA")
    k = eb(cl(p / 0.1))
    texto(du, (W / 2, 1540), "CASI NUNCA PASA", int(96 * max(k, .05)), (60, 220, 120), stroke=10)
    if p > pc:
        pildora(du, W / 2, 300, "varios cables de acero", int(54 * max(eb(cl((p - pc) / 0.08)), .05)), BLANCO, NEGRO)
    if p > pu:
        k2 = eb(cl((p - pu) / 0.1))
        du.rounded_rectangle([640, 380, 1060, 480], 30, fill=(255, 214, 10, 240))
        du.line([(530, 430), (640, 430)], fill=(255, 214, 10), width=8)
        texto(du, (850, 430), "¡AGUANTA TODO!", int(50 * max(k2, .05)), NEGRO)
    ctx["cam"] = (1.0, W / 2, H / 2)


def esc_freno(fr, ui, p, e, ctx):
    t = ctx["t"]
    tl = t - e["ini"]
    pr = tpal(e, "rompen", defecto=0.12)
    pf = tpal(e, "freno", defecto=0.3)
    pg = tpal(e, "garras", defecto=0.45)
    po = tpal(e, "otis", defecto=0.75)
    du = ImageDraw.Draw(ui, "RGBA")
    if p < pr:
        hueco(fr, 0)
        cabina(fr, t, piso="40", cables=6)
        ctx["cam"] = (1.0, W / 2, H / 2)
    elif p < pg:
        k = cl((p - pr) / max(pg - pr, 0.05))
        hueco(fr, 2000 * k * k * 4)
        inner = cabina(fr, t, luz=0.6, alarma=1.0, piso="!!", cables=0)
        palito_cabina(fr, inner, t, flota=1.0)
        d = ImageDraw.Draw(fr, "RGBA")
        for i in range(6):
            cx = 440 + i * 40
            ln = 300 + 80 * math.sin(t * 20 + i)
            d.line([(cx, 0), (cx + math.sin(t * 15 + i) * 60, ln)], fill=(200, 205, 215), width=7)
        if p > pf:
            pildora(du, W / 2, 420, "FRENO DE EMERGENCIA", int(64 * max(eb(cl((p - pf) / 0.08)), .05)), (220, 30, 40), BLANCO)
        ctx["vig"] = ((220, 0, 20), 0.7)
        ctx["cam"] = (1.0, W / 2, H / 2, math.sin(t * 60) * 12, math.cos(t * 50) * 10)
    else:
        kk = cl((p - pg) / 0.08)
        hueco(fr, 8000 + 200 * (1 - kk))
        inner = cabina(fr, t, luz=1.0, piso="21", cables=0, garras=1.0, chispas=kk < 1 or (p - pg) < 0.15)
        palito_cabina(fr, inner, t, flota=0.0, cara="susto", brazos=[(40, 60), (-40, -60)])
        sello(ui, "¡FRENADO!", kk, y=420, col=(40, 160, 80), size=120)
        # lupa sobre la garra
        d = ImageDraw.Draw(ui, "RGBA")
        gx, gy = RAIL[1], CAB[1] + 220
        d.ellipse([gx - 120, gy - 120, gx + 120, gy + 120], outline=AMARILLO, width=10)
        texto(d, (gx - 60, gy + 175), "garras", 50, AMARILLO, stroke=6)
        if p > po:
            k2 = eb(cl((p - po) / 0.08))
            pildora(du, W / 2, 560, "Elisha Otis · 1854", int(60 * max(k2, .05)), BLANCO, NEGRO)
        ctx["cam"] = (1.0, W / 2, H / 2, math.sin(t * 70) * 14 * max(0, 1 - (p - pg) / 0.06), 0)


def esc_cierre(fr, ui, p, e, ctx):
    t = ctx["t"]
    lins = e["lin"]
    p2 = (lins[1]["ini"] - e["ini"]) / (e["fin"] - e["ini"])
    pf = tpal(e, "esto", defecto=0.85)
    du = ImageDraw.Draw(ui, "RGBA")
    if p < p2:
        hueco(fr, 0)
        inner = cabina(fr, t, piso="21", cables=6)
        pts = palito_cabina(fr, inner, t, flota=0.0, cara="feliz", brazos=[(30, 70), (160, 175)])
        burbuja_palito(ui, e, ctx, (pts["cabeza"][0] - 160, pts["cabeza"][1] - 40))
        ctx["cam"] = (1.0, W / 2, H / 2)
    else:
        fr.alpha_composite(st.grad((10, 14, 40), (30, 20, 70)))
        d = ImageDraw.Draw(fr, "RGBA")
        k = eb(cl((p - p2) / 0.12))
        stick(d, W / 2, 1560, 0.6, dict(lean=0, piernas=[(12, 0), (-12, 0)], brazos=[(160, 175), (160, 175)]), cara="feliz", t=t)
        texto(du, (W / 2, 420), "SÍGUEME", int(150 * max(k, .05)), AMARILLO, stroke=13)
        texto(du, (W / 2, 560), "más aventuras de Palito", int(60 * max(k, .05)), BLANCO, stroke=7)
        if p > pf:
            k2 = eb(cl((p - pf) / 0.1))
            gs.rayo(du, W / 2 - 60, 650, 170, AMARILLO)
            texto(du, (W / 2, 900), "LO ÚLTIMO Y YA", int(90 * max(k2, .05)), BLANCO, stroke=9)
        ctx["cam"] = (1.0, W / 2, H / 2)


ESC = {"gancho": esc_gancho, "mito": esc_mito, "cables": esc_cables, "freno": esc_freno, "cierre": esc_cierre}
st.INTENSIDAD.update({"gancho": 1.0, "mito": 0.85, "cables": 0.4, "freno": 1.0, "cierre": 0.45})


def main(solo_frames=None):
    gc.ETIQUETA[0], gc.ETIQUETA[1] = "CIENCIA", (0, 200, 170)
    FONDOS["hueco"] = fondo_hueco()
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

    rng = np.random.default_rng(3)
    tt = np.arange(int(0.3 * SR)) / SR
    boom = np.sin(2 * np.pi * (40 + 60 * np.exp(-tt * 10)) * tt) * np.exp(-tt * 6)
    ding = np.sin(2 * np.pi * 1320 * tt) * np.exp(-tt * 6) * 0.3 + np.sin(2 * np.pi * 1980 * tt) * np.exp(-tt * 8) * 0.15
    tc = np.arange(int(0.35 * SR)) / SR
    chasquido = rng.standard_normal(len(tc)) * np.exp(-tc * 25) * 0.8
    tv = np.arange(int(1.0 * SR)) / SR
    caida = np.convolve(rng.standard_normal(len(tv)), np.ones(8) / 8, mode="same") * 1.5 * np.minimum(1, tv * 4)
    chirrido = np.sin(2 * np.pi * (2400 + 300 * np.sin(2 * np.pi * 30 * tv)) * tv) * 0.12 * np.exp(-tv * 1.5) + rng.standard_normal(len(tv)) * 0.15 * np.exp(-tv * 2)
    ta = np.arange(int(0.25 * SR)) / SR
    alarma = np.sign(np.sin(2 * np.pi * 760 * ta)) * 0.07
    x = 0.0
    while x < S["mito"]["fin"]:
        poner(alarma, x, 0.35)
        x += 0.5
    for i in range(int(S["mito"]["fin"])):
        poner(caida, i, 0.12)
    poner(chasquido, 0.0, 0.8)
    poner(boom, 0.05, 1.0)
    for s in segs[1:]:
        poner(gs.whoosh(), s["ini"] - 0.15, 0.6)
    poner(boom, at("mito", "error"), 1.0)
    poner(ding, at("mito", "diez"), 0.8)
    poner(ding, at("cables", "solito"), 1.0)
    for i in range(6):
        poner(chasquido, at("freno", "rompen") + i * 0.08, 0.9)
    poner(caida, at("freno", "rompen") + 0.3, 0.8)
    poner(chirrido, at("freno", "garras"), 1.4)
    poner(boom * 1.3, at("freno", "garras") + 0.25, 1.2)
    poner(ding, at("freno", "otis"), 0.9)
    poner(ding, at("cierre", "sigueme"), 1.0)
    mus = st.musica_tension(segs, len(voz))
    # la voz manda: baja efectos y música mientras se habla
    env = np.convolve(np.abs(voz), np.ones(int(0.05 * SR)) / int(0.05 * SR), mode="same")
    env = np.convolve(np.clip(env / 0.05, 0, 1), np.ones(int(0.25 * SR)) / int(0.25 * SR), mode="same")
    duck = 1 - 0.7 * env
    mezcla = np.clip(voz * 1.1 + (sfx * 0.9 + mus) * duck, -1, 1)
    wav = SALIDA / "ascensor.wav"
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
            render(int(seg_t * FPS)).save(SALIDA / f"asc_test_{seg_t:05.1f}.png")
        wav.unlink()
        print("segmentos:", [(s["tipo"], round(s["ini"], 1), round(s["fin"], 1)) for s in segs])
        return
    mp4 = SALIDA / "ascensor.mp4"
    ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                           "-r", str(FPS), "-i", "pipe:0", "-i", str(wav), "-c:v", "libx264", "-preset", "medium",
                           "-crf", "19", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-shortest",
                           "-movflags", "+faststart", str(mp4)], stdin=subprocess.PIPE)
    for fi in range(int(total * FPS)):
        ff.stdin.write(render(fi).tobytes())
    ff.stdin.close()
    ff.wait()
    wav.unlink()
    render(int(1.2 * FPS)).save(SALIDA / "ascensor_portada.jpg", quality=92)
    print("Listo:", mp4)


if __name__ == "__main__":
    os.environ.setdefault("SSL_CERT_FILE", "/root/.ccr/ca-bundle.crt")
    if len(sys.argv) > 1:
        main([float(x) for x in sys.argv[1:]])
    else:
        main()
