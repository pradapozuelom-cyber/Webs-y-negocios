#!/usr/bin/env python3
"""Palito, parte 3: la idea loca (humo), pelea de gigantes, misión cumplida y nuevo destino: Egipto.

Uso:
    python3 shorts/generar_palito3.py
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
from generar_stickman import (W, H, FPS, SR, SALIDA, SUELO, NEGRO, brillo, camara, hud, mamut, pinturas,  # noqa: E402
                              sello, stick, tpal, vineta, pose_andar, movil)
from generar_palito2 import VOZ_N, VOZ_P, oso, bocadillo, entrada, luz, antorcha, burbuja_palito  # noqa: E402

ESCENAS = [
    {"tipo": "recap", "lineas": [("N", "Palito está atrapado entre un oso de seiscientos kilos y un mamut de seis toneladas. Y su idea para salir vivo es… humo.")]},
    {"tipo": "humo", "lineas": [("N", "Echa hierba húmeda a la antorcha. La hierba mojada arde mal, y suelta muchísimo humo."),
                                ("P", "¡Toma, osito!")]},
    {"tipo": "estampida", "lineas": [("N", "El oso, medio ahogado, sale corriendo hacia la única salida… justo donde espera el mamut.")]},
    {"tipo": "pelea", "lineas": [("N", "Choque de gigantes: seiscientos kilos contra seis toneladas. Y mientras se pelean…"),
                                 ("P", "Yo me voy por aquí, sin molestar…")]},
    {"tipo": "amanecer", "lineas": [("N", "Sale el sol. Misión cumplida: Palito ha sobrevivido a la noche.")]},
    {"tipo": "egipto", "lineas": [("N", "Y entonces, el móvil vibra: nuevo destino. Dato loco: los últimos mamuts vivieron hace solo cuatro mil años, cuando en Egipto ya existían las pirámides. ¿Quieres ver a Palito en Egipto? Sígueme.")]},
]

FONDOS = {}


def nubes_humo(fr, k, t, x0=0, x1=W, y0=500, y1=1500, col=(170, 170, 175)):
    if k <= 0:
        return
    capa = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(capa, "RGBA")
    rnd = random.Random(5)
    for i in range(int(26 * k)):
        bx = rnd.uniform(x0, x1)
        by = rnd.uniform(y0, y1)
        r = rnd.uniform(90, 200)
        dx = math.sin(t * 0.7 + i) * 40
        dy = -((t * 30 + i * 37) % 120)
        d.ellipse([bx + dx - r, by + dy - r, bx + dx + r, by + dy + r], fill=(*col, int(120 * k)))
    fr.alpha_composite(capa.filter(ImageFilter.GaussianBlur(14)))


def nube_pelea(d, cx, cy, t, k):
    rnd = random.Random(int(t * 12))
    for i in range(14):
        a = i * 2 * math.pi / 14
        r = 220 * k + rnd.uniform(-20, 20)
        x, y = cx + math.cos(a) * r, cy + math.sin(a) * r * 0.7
        rr = 110 * k
        d.ellipse([x - rr, y - rr, x + rr, y + rr], fill=(200, 180, 150))
    d.ellipse([cx - 230 * k, cy - 170 * k, cx + 230 * k, cy + 170 * k], fill=(215, 195, 165))
    for _ in range(4):
        a = rnd.uniform(0, 6.28)
        x, y = cx + math.cos(a) * 200 * k, cy + math.sin(a) * 140 * k
        col = rnd.choice([(105, 68, 40), (125, 78, 50)])
        d.line([(x, y), (x + math.cos(a) * 140, y + math.sin(a) * 140)], fill=col, width=40)
        d.ellipse([x + math.cos(a) * 140 - 30, y + math.sin(a) * 140 - 30, x + math.cos(a) * 140 + 30, y + math.sin(a) * 140 + 30], fill=col)
    for _ in range(5):
        x, y = cx + rnd.uniform(-260, 260), cy + rnd.uniform(-220, 220)
        pts = []
        for j in range(10):
            ang = j * math.pi / 5 - math.pi / 2
            r = 34 if j % 2 == 0 else 14
            pts.append((x + math.cos(ang) * r, y + math.sin(ang) * r))
        d.polygon(pts, fill=AMARILLO, outline=NEGRO)


def piramide(d, cx, base, w, h, col=(230, 190, 110), sombra=(190, 145, 80)):
    d.polygon([(cx - w / 2, base), (cx, base - h), (cx + w / 2, base)], fill=col)
    d.polygon([(cx, base - h), (cx + w / 2, base), (cx + w * 0.12, base)], fill=sombra)


def tarjeta_destino(ui, k):
    if k <= 0:
        return
    img = Image.new("RGBA", (560, 900), (0, 0, 0, 0))
    d = ImageDraw.Draw(img, "RGBA")
    d.rounded_rectangle([0, 0, 560, 900], 70, fill=(240, 200, 30), outline=NEGRO, width=10)
    d.rounded_rectangle([28, 28, 532, 872], 50, fill=(20, 24, 40))
    d.text((280, 110), "NUEVO DESTINO", font=F(BLACK, 50), fill=AMARILLO, anchor="mm")
    d.rounded_rectangle([60, 180, 500, 560], 30, fill=(255, 205, 120))
    d.ellipse([340, 210, 440, 310], fill=(255, 240, 160))
    piramide(d, 210, 520, 260, 200)
    piramide(d, 370, 520, 180, 140)
    d.rounded_rectangle([60, 600, 500, 820], 30, fill=(255, 210, 40))
    d.text((280, 660), "EGIPTO", font=F(BLACK, 80), fill=(200, 20, 30), anchor="mm")
    d.text((280, 760), "2.560 a.C.", font=F(BLACK, 56), fill=NEGRO, anchor="mm")
    s = max(k, 0.05) * 0.9
    img = img.resize((int(560 * s), int(900 * s))).rotate(-5 + 5 * k, resample=3, expand=True)
    ui.alpha_composite(img, (int(680 - img.width / 2), int(900 - img.height / 2)))


# ------------------------------------------------------------------ escenas
def esc_recap(fr, ui, p, e, ctx):
    t = ctx["t"]
    fr.alpha_composite(FONDOS["cueva"])
    d = ImageDraw.Draw(fr, "RGBA")
    pinturas(d, 0.6, 0.6, 0.6)
    entrada(d, t)
    oso(d, 130, SUELO + 10, 0.95, t, enfado=True, mira=1, rugido=0.3 + 0.2 * math.sin(t * 3))
    ph = tpal(e, "humo", defecto=0.8)
    idea = p > ph
    pts = stick(d, 560, SUELO, 1.0, dict(lean=0, piernas=[(8, 0), (-8, 0)], brazos=[(120, 150), (160, 175) if idea else (-18, -18)]),
                cara="listo" if idea else "susto", t=t, sombrero="pelo", mira=-1)
    top = antorcha(d, pts["mano0"], t)
    luz(fr, top[0], top[1] - 40, 0.7, 80)
    texto(ImageDraw.Draw(ui, "RGBA"), (W / 2, 430), "ATRAPADO", 140, (255, 70, 70), stroke=12)
    if idea:
        texto(ImageDraw.Draw(ui, "RGBA"), (W / 2, 600), "¿HUMO?", int(140 * max(eb(cl((p - ph) / 0.1)), .05)), AMARILLO, stroke=12)
    ctx["vig"] = ((200, 0, 20), 0.5)
    ctx["hud"] = (1.0, 0.1, 1)
    ctx["cam"] = (1.0 + 0.2 * eo(p), 560, 1050)


def esc_humo(fr, ui, p, e, ctx):
    t = ctx["t"]
    fr.alpha_composite(FONDOS["cueva"])
    d = ImageDraw.Draw(fr, "RGBA")
    pinturas(d, 0.6, 0.6, 0.6)
    entrada(d, t)
    k = eo(cl((p - 0.15) / 0.6))
    tos = k > 0.4
    oso(d, 200 + (math.sin(t * 25) * 8 if tos else 0), SUELO + 10, 0.95, t, enfado=not tos, dormido=tos, mira=1, rugido=0.5 if tos and math.sin(t * 9) > 0 else 0)
    pts = stick(d, 620, SUELO, 1.0, dict(lean=10, piernas=[(20, 0), (-15, 0)], brazos=[(100, 120), (60, 80)]), cara="listo", t=t, sombrero="pelo", mira=-1)
    top = antorcha(d, pts["mano0"], t)
    m = pts["mano1"]
    d.line([(m[0] - 30, m[1]), (m[0] + 30, m[1] - 40)], fill=(90, 160, 70), width=14)
    luz(fr, top[0], top[1], 0.75, 80)
    nubes_humo(fr, k, t, 0, 800, 600, 1500)
    du = ImageDraw.Draw(ui, "RGBA")
    if tos:
        texto(du, (230 + math.sin(t * 30) * 10, 820), "¡COF, COF!", 80, BLANCO, stroke=8)
    pm = tpal(e, "mojada", defecto=0.4)
    if p > pm:
        pildora(du, W / 2, 470, "la hierba mojada suelta MUCHO HUMO", int(46 * max(eb(cl((p - pm) / 0.08)), .05)), (200, 200, 205), NEGRO)
    burbuja_palito(ui, e, ctx, pts["cabeza"])
    ctx["hud"] = (1.0, 0.1, 1)
    ctx["cam"] = (1.1, 450, 1050)


def esc_estampida(fr, ui, p, e, ctx):
    t = ctx["t"]
    fr.alpha_composite(FONDOS["cueva"])
    d = ImageDraw.Draw(fr, "RGBA")
    pinturas(d, 0.6, 0.6, 0.6)
    entrada(d, t)
    k = eo(cl((p - 0.1) / 0.6))
    pts = stick(d, 240, SUELO, 0.9, dict(lean=-5, piernas=[(8, 0), (-8, 0)], brazos=[(120, 150), (160, 175)]), cara="susto", t=t, sombrero="pelo", mira=1)
    top = antorcha(d, pts["mano0"], t)
    oso(d, 380 + 560 * k, SUELO + 10, 0.85, t, rugido=0.8, enfado=True, mira=1)
    luz(fr, top[0], top[1], 0.75, 70)
    nubes_humo(fr, 0.7, t, 0, 900, 600, 1500)
    d2 = ImageDraw.Draw(fr, "RGBA")
    st.lineas_vel(d2, t, 0.8, dirx=-1)
    pc = tpal(e, "justo", defecto=0.7)
    if p > pc:
        texto(ImageDraw.Draw(ui, "RGBA"), (W / 2, 450), "¡¡CUIDADO!!", int(140 * max(eb(cl((p - pc) / 0.08)), .05)), (255, 60, 60), stroke=12)
        ctx["vig"] = ((200, 0, 20), 0.8)
    ctx["hud"] = (1.0, 0.1, 1)
    ctx["cam"] = (1.05, W / 2, 1100, math.sin(t * 50) * 8, 0)


def esc_pelea(fr, ui, p, e, ctx):
    t = ctx["t"]
    fr.alpha_composite(FONDOS["noche"])
    d = ImageDraw.Draw(fr, "RGBA")
    d.ellipse([-420, 900, 300, 1800], fill=(70, 55, 50))
    d.ellipse([-260, 1080, 120, 1640], fill=(5, 5, 8))
    k = eb(cl(p / 0.12))
    nube_pelea(d, 650, 1250, t, k)
    pp = tpal(e, "voy", defecto=0.75)
    x = 120 + 280 * eo(cl((p - pp + 0.1) / 0.5))
    pts = stick(d, x, SUELO + 40, 0.8, pose_andar(t * 5, amp=16), cara="listo", t=t, sombrero="pelo", mira=1)
    du = ImageDraw.Draw(ui, "RGBA")
    ps = tpal(e, "seiscientos", defecto=0.3)
    if p > ps - 0.02:
        texto(du, (W / 2, 420), "600 KG", int(100 * max(eb(cl((p - ps) / 0.08)), .05)), (220, 160, 100), stroke=9)
        texto(du, (W / 2, 520), "VS", 80, BLANCO, stroke=8)
        pt = tpal(e, "toneladas", defecto=0.45)
        if p > pt - 0.05:
            texto(du, (W / 2, 630), "6 TONELADAS", int(110 * max(eb(cl((p - pt + 0.05) / 0.08)), .05)), (255, 90, 60), stroke=10)
    burbuja_palito(ui, e, ctx, pts["cabeza"])
    ctx["hud"] = (1.0, 0.1, 1)
    ctx["cam"] = (1.04, W / 2, 1150, math.sin(t * 60) * 10, math.cos(t * 47) * 8)


def esc_amanecer(fr, ui, p, e, ctx):
    t = ctx["t"]
    k = eo(cl(p / 0.5))
    fr.alpha_composite(Image.blend(FONDOS["noche"], FONDOS["dia"], k))
    d = ImageDraw.Draw(fr, "RGBA")
    salto = abs(math.sin(t * 6)) * 60 if p > 0.5 else 0
    stick(d, 540, SUELO - salto, 1.0, dict(lean=0, piernas=[(15, 20), (-15, 20)], brazos=[(160, 175), (160, 175)]) if p > 0.5 else None,
          cara="feliz", t=t, sombrero="pelo", bob=False)
    if p > 0.5:
        rnd = random.Random(int(t * 8))
        for _ in range(30):
            x, y = rnd.uniform(0, W), (rnd.uniform(0, H) + t * 300) % H
            d.rectangle([x, y, x + 14, y + 24], fill=rnd.choice([AMARILLO, (230, 40, 60), (60, 170, 255), (110, 210, 80)]))
        sello(ui, "MISIÓN CUMPLIDA", cl((p - 0.5) / 0.1), y=450, col=(40, 160, 60), size=90)
    ctx["hud"] = (1.0, 0.1 + 0.0 * p, 1 - cl((p - 0.6) / 0.2))
    ctx["cam"] = (1.0, W / 2, H / 2)


def esc_egipto(fr, ui, p, e, ctx):
    t = ctx["t"]
    pd = tpal(e, "dato", defecto=0.2)
    pq = tpal(e, "quieres", defecto=0.85)
    du = ImageDraw.Draw(ui, "RGBA")
    if p < pd:
        fr.alpha_composite(FONDOS["dia"])
        d = ImageDraw.Draw(fr, "RGBA")
        pts = stick(d, 250, SUELO, 1.0, dict(lean=0, piernas=[(8, 0), (-8, 0)], brazos=[(128, 168), (-18, -18)]), cara="susto", t=t, sombrero="pelo")
        movil(d, pts["mano0"][0], pts["mano0"][1] - 20, 1.0)
        tarjeta_destino(ui, eb(cl((p - 0.03) / 0.1)))
        ctx["cam"] = (1.0, W / 2, H / 2, math.sin(t * 80) * 6 if p < 0.1 else 0, 0)
    else:
        fr.alpha_composite(st.grad((255, 180, 100), (255, 225, 160)))
        d = ImageDraw.Draw(fr, "RGBA")
        d.ellipse([700, 320, 900, 520], fill=(255, 240, 170))
        piramide(d, 350, 1250, 620, 470)
        piramide(d, 760, 1250, 440, 330)
        d.rectangle([0, 1250, W, H], fill=(225, 185, 110))
        k = eo(cl((p - pd) / 0.2))
        mamut(d, -250 + 600 * k, SUELO + 10, 0.9, t, mira=1, ph=t * 5 if k < 1 else 0)
        texto(du, (W / 2, 400), "DATO LOCO", int(90 * max(eb(cl((p - pd) / 0.08)), .05)), AMARILLO, stroke=9)
        pc = tpal(e, "cuatro", defecto=0.4)
        if p > pc:
            pildora(du, W / 2, 520, "últimos mamuts: hace ~4.000 años", int(50 * max(eb(cl((p - pc) / 0.08)), .05)), (125, 78, 50), BLANCO)
        pe = tpal(e, "piramides", defecto=0.6)
        if p > pe:
            pildora(du, W / 2, 620, "¡las pirámides ya existían!", int(54 * max(eb(cl((p - pe) / 0.08)), .05)), (200, 20, 40), AMARILLO)
        ctx["cam"] = (1.0, W / 2, H / 2)
    if p > pq:
        k2 = eb(cl((p - pq) / 0.1))
        img = Image.new("RGBA", (W, 240), (0, 0, 0, 0))
        di = ImageDraw.Draw(img)
        di.rounded_rectangle([150, 20, W - 150, 220], 50, fill=(230, 30, 50, 240), outline=BLANCO, width=6)
        di.text((W / 2, 85), "PRÓXIMO: PALITO EN EGIPTO", font=F(BLACK, 48), fill=BLANCO, anchor="mm")
        di.text((W / 2, 160), "sígueme para no perdértelo", font=F(XBOLD, 42), fill=AMARILLO, anchor="mm")
        img = img.rotate(-3 * k2, resample=3).resize((W, max(1, int(240 * max(k2, .05)))))
        ui.alpha_composite(img, (0, 1300))


ESC = {"recap": esc_recap, "humo": esc_humo, "estampida": esc_estampida, "pelea": esc_pelea,
       "amanecer": esc_amanecer, "egipto": esc_egipto}
st.INTENSIDAD.update({"recap": 0.5, "humo": 0.6, "estampida": 1.0, "pelea": 1.0, "amanecer": 0.3, "egipto": 0.4})


def main():
    gc.ETIQUETA[0], gc.ETIQUETA[1] = "HISTORIA", (240, 150, 40)
    FONDOS["cueva"] = st.cueva_fondo()
    FONDOS["dia"] = st.paisaje()
    FONDOS["noche"] = st.de_noche(FONDOS["dia"])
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

    rng = np.random.default_rng(9)
    tt = np.arange(int(0.3 * SR)) / SR
    boom = np.sin(2 * np.pi * (40 + 60 * np.exp(-tt * 10)) * tt) * np.exp(-tt * 6) * 1.0
    t2 = np.arange(int(1.4 * SR)) / SR
    rugido = (np.sin(2 * np.pi * (75 + 25 * np.sin(2 * np.pi * 6 * t2)) * t2) * 0.55 + rng.standard_normal(len(t2)) * 0.18) * np.minimum(1, t2 * 6) * np.exp(-t2 * 1.2)
    tos = rng.standard_normal(int(0.18 * SR)) * np.exp(-np.arange(int(0.18 * SR)) / SR * 18) * 0.5
    t3 = np.arange(int(3.0 * SR)) / SR
    pelea = rng.standard_normal(len(t3)) * 0.1
    for i in range(0, len(t3) - 4000, int(0.22 * SR)):
        pelea[i:i + 4000] += boom[:4000] * rng.uniform(0.4, 0.9)
    ding = np.sin(2 * np.pi * 1320 * tt) * np.exp(-tt * 6) * 0.3 + np.sin(2 * np.pi * 1980 * tt) * np.exp(-tt * 8) * 0.15
    vibra = np.sign(np.sin(2 * np.pi * 150 * t2[: int(0.8 * SR)])) * 0.08 * (np.sin(2 * np.pi * 6 * t2[: int(0.8 * SR)]) > 0)
    for s in segs[1:]:
        poner(gs.whoosh(), s["ini"] - 0.15, 0.6)
    poner(boom, 0.05, 0.9)
    poner(ding, at("recap", "humo"), 1.0)
    x = at("humo", frac=0.45)
    while x < S["humo"]["fin"]:
        poner(tos, x, 1.0)
        poner(tos, x + 0.25, 0.8)
        x += 0.9
    poner(rugido, at("estampida", frac=0.1), 1.2)
    poner(boom * 1.2, S["pelea"]["ini"], 1.2)
    poner(pelea, S["pelea"]["ini"] + 0.1, 1.0)
    poner(pelea, S["pelea"]["ini"] + 3.1, 0.8)
    poner(rugido, S["pelea"]["ini"] + 1.0, 0.8)
    poner(ding, at("amanecer", "cumplida"), 1.2)
    poner(vibra, at("egipto", "vibra"), 1.2)
    mus = st.musica_tension(segs, len(voz))
    mezcla = np.clip(voz + sfx * 0.9 + mus, -1, 1)
    wav = SALIDA / "palito_parte3.wav"
    with wave.open(str(wav), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes((mezcla * 32767).astype(np.int16).tobytes())
    mp4 = SALIDA / "palito_parte3.mp4"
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
        if ctx["hud"] and ctx["hud"][2] > 0:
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
