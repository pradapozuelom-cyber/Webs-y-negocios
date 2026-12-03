#!/usr/bin/env python3
"""Short de carrera de coches: ¿quién llega antes a 100 km/h?
Coches vistos desde arriba, semáforo de salida, humo, sonido de motores, cámara lenta,
velocímetros, votación del espectador y podio final.

Uso:
    python3 shorts/generar_carrera.py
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
from generar_cielo import AMARILLO, BLANCO, BLACK, XBOLD, SEMI, F, cabecera, cl, eb, eo, pildora, subtitulo, texto  # noqa: E402

W, H, FPS, SR = 1080, 1920, 30, gs.SR
SALIDA = Path(__file__).parent / "salida"
ROJO = (235, 50, 60)
CAMARA_LENTA = 3.0  # 1 s real = 3 s de vídeo

COCHES = [
    {"l": "A", "n": "Bugatti Chiron", "t": 2.4, "c": (30, 60, 160), "tipo": "hiper"},
    {"l": "B", "n": "Lamborghini Revuelto", "t": 2.5, "c": (250, 190, 20), "tipo": "hiper"},
    {"l": "C", "n": "McLaren 750S", "t": 2.8, "c": (255, 120, 20), "tipo": "berlina"},
    {"l": "D", "n": "Patinete eléctrico", "t": 2.2, "c": (90, 210, 120), "tipo": "patinete", "vmax": 25},
]
CARRIL = W // 4
Y0, Y100 = 1230, 560

ESCENAS = [
    {"tipo": "gancho", "voz": "Tres superdeportivos y un invitado sorpresa. ¿Quién llega antes a cien kilómetros por hora?"},
    {"tipo": "parrilla", "pausa": 3.0, "voz": "Un Bugatti Chiron, un Lamborghini Revuelto, un McLaren setecientos cincuenta S, y un patinete eléctrico. Elige uno en comentarios. Tres, dos, uno."},
    {"tipo": "semaforo", "voz": "Luces fuera."},
    {"tipo": "carrera", "voz": "¡Salen! Bugatti y Lamborghini van pegados, el McLaren aprieta, ¡y el patinete hace lo que puede!"},
    {"tipo": "podio", "voz": "¡Foto finish! Gana el Bugatti en dos coma cuatro segundos, el Lamborghini en dos coma cinco, y el McLaren en dos coma ocho. ¿Y el patinete? No pasa de veinticinco, porque en España está limitado por ley."},
    {"tipo": "porque", "voz": "¿Por qué gana el Bugatti? Porque tiene mil quinientos caballos y tracción a las cuatro ruedas, así que pone toda esa fuerza en el suelo sin derrapar."},
    {"tipo": "cta", "voz": "¿Acertaste? Comenta tu letra, y sígueme para la próxima carrera."},
]


# ------------------------------------------------------------------ dibujo
def asfalto(t, velocidad):
    img = Image.new("RGBA", (W, H), (32, 33, 38, 255))
    d = ImageDraw.Draw(img, "RGBA")
    rnd = random.Random(3)
    for _ in range(500):
        x, y = rnd.uniform(0, W), rnd.uniform(0, H)
        g = rnd.randint(40, 60)
        d.point((x, y), fill=(g, g, g + 4, 255))
    off = (t * velocidad) % 120
    for i in range(1, 4):
        x = i * CARRIL
        y = -120 + off
        while y < H:
            d.rectangle([x - 5, y, x + 5, y + 60], fill=(230, 230, 230, 200))
            y += 120
    d.rectangle([0, 0, 14, H], fill=(230, 200, 40))
    d.rectangle([W - 14, 0, W, H], fill=(230, 200, 40))
    return img


def meta(d, y):
    for i in range(0, W, 40):
        for j in range(2):
            col = (255, 255, 255) if (i // 40 + j) % 2 == 0 else (20, 20, 20)
            d.rectangle([i, y + j * 20, i + 40, y + 20 + j * 20], fill=col)
    pildora(d, W / 2, y - 45, "100 KM/H", 40, AMARILLO, (20, 20, 30))


def coche(capa, cx, cy, c, tipo, vib=0.0):
    d = ImageDraw.Draw(capa, "RGBA")
    cx += vib
    if tipo == "patinete":
        d.rounded_rectangle([cx - 22, cy - 90, cx + 22, cy + 90], 16, fill=(40, 40, 45))
        d.rounded_rectangle([cx - 16, cy - 84, cx + 16, cy + 84], 12, fill=c)
        d.rectangle([cx - 60, cy - 100, cx + 60, cy - 88], fill=(30, 30, 30))
        d.ellipse([cx - 26, cy - 40, cx + 26, cy + 12], fill=(240, 200, 160))
        d.ellipse([cx - 30, cy - 46, cx + 30, cy + 6], outline=(255, 255, 255), width=6)
        return
    if tipo == "f1":
        d.rectangle([cx - 70, cy - 95, cx + 70, cy - 75], fill=c)                       # alerón delantero
        d.rounded_rectangle([cx - 22, cy - 100, cx + 22, cy + 100], 18, fill=c)        # morro y cuerpo
        d.rounded_rectangle([cx - 45, cy - 10, cx + 45, cy + 70], 16, fill=c)
        d.rectangle([cx - 65, cy + 95, cx + 65, cy + 115], fill=(30, 30, 30))           # alerón trasero
        for sx, sy in ((-58, -55), (58, -55), (-62, 70), (62, 70)):
            d.rounded_rectangle([cx + sx - 16, cy + sy - 26, cx + sx + 16, cy + sy + 26], 6, fill=(15, 15, 15))
        d.ellipse([cx - 14, cy - 5, cx + 14, cy + 25], fill=(250, 210, 40))           # casco
        return
    w, h = (78, 160) if tipo == "hiper" else ((80, 170) if tipo == "berlina" else (74, 150))
    for sx, sy in ((-1, -0.6), (1, -0.6), (-1, 0.62), (1, 0.62)):
        d.rounded_rectangle([cx + sx * w - 14, cy + sy * h - 28, cx + sx * w + 14, cy + sy * h + 28], 6, fill=(15, 15, 15))
    d.rounded_rectangle([cx - w, cy - h, cx + w, cy + h], 42 if tipo == "hiper" else 34, fill=c)
    d.rounded_rectangle([cx - w + 14, cy - h * 0.45, cx + w - 14, cy - h * 0.1], 16, fill=(25, 35, 55))
    d.rounded_rectangle([cx - w + 18, cy + h * 0.25, cx + w - 18, cy + h * 0.5], 14, fill=(25, 35, 55))
    d.rectangle([cx - w + 10, cy - h + 6, cx - w + 40, cy - h + 18], fill=(255, 250, 200))
    d.rectangle([cx + w - 40, cy - h + 6, cx + w - 10, cy - h + 18], fill=(255, 250, 200))
    if tipo == "hiper":
        d.line([(cx, cy - h + 10), (cx, cy + h - 10)], fill=(255, 255, 255, 120), width=6)


def humo(capa, cx, cy, fuerza, t, semilla):
    if fuerza <= 0:
        return
    d = ImageDraw.Draw(capa, "RGBA")
    rnd = random.Random(semilla + int(t * 20))
    for _ in range(14):
        r = rnd.uniform(30, 80) * fuerza
        x = cx + rnd.uniform(-90, 90)
        y = cy + 150 + rnd.uniform(0, 160) * fuerza
        d.ellipse([x - r, y - r, x + r, y + r], fill=(220, 220, 225, int(90 * fuerza)))


def velocimetro(d, cx, cy, v, c):
    r = 92
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(10, 12, 20, 230), outline=(255, 255, 255, 60), width=4)
    ang0, ang1 = 135, 405
    d.arc([cx - r + 12, cy - r + 12, cx + r - 12, cy + r - 12], ang0, ang1, fill=(255, 255, 255, 50), width=12)
    frac = min(1, v / 100)
    if frac > 0:
        d.arc([cx - r + 12, cy - r + 12, cx + r - 12, cy + r - 12], ang0, ang0 + (ang1 - ang0) * frac, fill=AMARILLO if frac < 1 else (60, 220, 120), width=12)
    a = math.radians(ang0 + (ang1 - ang0) * frac)
    d.line([(cx, cy), (cx + (r - 30) * math.cos(a), cy + (r - 30) * math.sin(a))], fill=ROJO, width=6)
    d.text((cx, cy + 36), f"{int(v)}", font=F(BLACK, 40), fill=BLANCO, anchor="mm")


def velocidad(coche_, t_real):
    return min(coche_.get("vmax", 100.0), 100.0 * t_real / coche_["t"])


def pista_con_coches(frame, t_real, ctx, mostrar_vel=True, vib_global=0.0, humo_k=0.0):
    vmed = sum(velocidad(c, t_real) for c in COCHES) / 4
    frame.alpha_composite(asfalto(ctx["t"], 30 + vmed * 18))
    d = ImageDraw.Draw(frame, "RGBA")
    meta(d, Y100)
    capa = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    for i, c in enumerate(COCHES):
        v = velocidad(c, t_real)
        cx = CARRIL * i + CARRIL / 2
        cy = Y0 - (Y0 - Y100 - 60) * (v / 100)
        vib = math.sin(ctx["t"] * 90 + i) * vib_global
        if humo_k > 0:
            humo(capa, cx, cy, humo_k * (1 - v / 140), ctx["t"], i * 7)
        if 0 < v < 100 and v > 20:
            for k in range(5):
                y = cy + 190 + k * 50
                d.line([(cx - 40 + k * 20, y), (cx - 40 + k * 20, y + 40 * v / 100)], fill=(255, 255, 255, 80), width=4)
        coche(capa, cx, cy, c["c"], c["tipo"], vib)
    frame.alpha_composite(capa)
    if mostrar_vel:
        for i, c in enumerate(COCHES):
            cx = CARRIL * i + CARRIL / 2
            velocimetro(d, cx, 1400, velocidad(c, t_real), c["c"])
    for i, c in enumerate(COCHES):
        cx = CARRIL * i + CARRIL / 2
        d.ellipse([cx - 30, 1530 - 30, cx + 30, 1530 + 30], fill=AMARILLO)
        d.text((cx, 1530), c["l"], font=F(BLACK, 40), fill=(20, 20, 30), anchor="mm")
        fs = 26
        while d.textlength(c["n"], font=F(XBOLD, fs)) > CARRIL - 16:
            fs -= 2
        d.text((cx, 1595), c["n"], font=F(XBOLD, fs), fill=BLANCO, anchor="mm", stroke_width=3, stroke_fill=(0, 0, 0))


def esc_gancho(frame, p, e, ctx):
    pista_con_coches(frame, 0, ctx, mostrar_vel=False, vib_global=4, humo_k=0.4 * (0.5 + 0.5 * math.sin(ctx["t"] * 6)))
    d = ImageDraw.Draw(frame, "RGBA")
    d.rectangle([0, 0, W, 900], fill=(0, 0, 0, 120))
    k = eb(cl(p / 0.2))
    texto(d, (W / 2, 330), "¿QUIÉN LLEGA ANTES", int(84 * max(k, .05)), BLANCO, stroke=8)
    texto(d, (W / 2, 480), "A 100 KM/H?", int(150 * max(k, .05)), AMARILLO, stroke=12)
    if p > 0.45:
        k2 = eb(cl((p - 0.45) / 0.2))
        pildora(d, W / 2, 650, "y un invitado sorpresa", int(46 * max(k2, .05)), ROJO, BLANCO)


def esc_parrilla(frame, p, e, ctx):
    pista_con_coches(frame, 0, ctx, mostrar_vel=False, vib_global=3, humo_k=0.2)
    d = ImageDraw.Draw(frame, "RGBA")
    d.rectangle([0, 160, W, 400], fill=(0, 0, 0, 150))
    texto(d, (W / 2, 230), "ELIGE TU COCHE", 84, AMARILLO, stroke=8)
    texto(d, (W / 2, 330), "y escribe la letra en comentarios", 44, BLANCO, fuente=XBOLD, stroke=4)
    pausa = e["pausa"] / (e["fin"] - e["ini"])
    ini = 1 - pausa
    # resaltar coches uno a uno mientras se presentan
    idx = int(cl(p / max(ini, 0.01)) * 4)
    if p < ini and idx < 4:
        cx = CARRIL * idx + CARRIL / 2
        d.rounded_rectangle([cx - CARRIL / 2 + 8, Y0 - 200, cx + CARRIL / 2 - 8, 1630], 30, outline=AMARILLO, width=8)
    if p > ini:
        q = (p - ini) / pausa
        n = 3 - int(q * 3)
        sub = (q * 3) % 1
        cx, cy = W / 2, 900
        rr = 140 * (1.15 - 0.15 * eo(sub * 2))
        d.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], fill=(10, 10, 30, 230))
        d.arc([cx - rr, cy - rr, cx + rr, cy + rr], -90, -90 + 360 * (1 - sub), fill=AMARILLO, width=16)
        texto(d, (cx, cy), str(max(n, 1)), int(160 * (1.2 - 0.2 * eo(sub * 3))), BLANCO)


def esc_semaforo(frame, p, e, ctx):
    pista_con_coches(frame, 0, ctx, mostrar_vel=True, vib_global=6, humo_k=0.6)
    d = ImageDraw.Draw(frame, "RGBA")
    encendidas = min(5, int(p / 0.15) + 1)
    apagadas = p > 0.85
    d.rounded_rectangle([140, 180, W - 140, 330], 30, fill=(15, 15, 18, 240))
    for i in range(5):
        cx = 220 + i * 160
        on = (i < encendidas) and not apagadas
        if on:
            glow = Image.new("RGBA", (220, 220), (0, 0, 0, 0))
            ImageDraw.Draw(glow).ellipse([60, 60, 160, 160], fill=(255, 40, 40, 200))
            frame.alpha_composite(glow.filter(ImageFilter.GaussianBlur(25)), (int(cx - 110), 145))
        d.ellipse([cx - 50, 205, cx + 50, 305], fill=(255, 40, 40) if on else (60, 15, 15))
    if apagadas:
        texto(d, (W / 2, 420), "¡GO!", 150, (60, 220, 120), stroke=12)


def esc_carrera(frame, p, e, ctx):
    dur = e["fin"] - e["ini"]
    t_real = min(2.95, (p * dur) / CAMARA_LENTA)
    pista_con_coches(frame, t_real, ctx, mostrar_vel=True, vib_global=3, humo_k=max(0, 1 - t_real * 1.5))
    d = ImageDraw.Draw(frame, "RGBA")
    pildora(d, W / 2, 200, "CÁMARA LENTA x3", 40, (0, 0, 0, 180), BLANCO)
    texto(d, (W / 2, 300), f"{t_real:.2f} s", 90, AMARILLO, stroke=8)
    for i, c in enumerate(COCHES):
        if t_real >= c["t"] and c.get("vmax", 100) < 100:
            cx = CARRIL * i + CARRIL / 2
            pildora(d, cx, Y0 - 230, "MÁX 25", 34, (235, 50, 60), BLANCO, pad=14)
            continue
        if t_real >= c["t"]:
            cx = CARRIL * i + CARRIL / 2
            k = eb(cl((t_real - c["t"]) / 0.15))
            pildora(d, cx, Y100 - 130, f"{c['t']:.2f} s".replace(".", ","), int(38 * max(k, .05)), (60, 220, 120), (10, 30, 15), pad=18)


def esc_podio(frame, p, e, ctx):
    frame.alpha_composite(gc.degradado((15, 15, 30), (40, 30, 80)))
    d = ImageDraw.Draw(frame, "RGBA")
    texto(d, (W / 2, 260), "RESULTADO", 90, AMARILLO, stroke=8)
    alturas = [(1, 0, 420), (2, 1, 320), (3, 2, 240)]
    xs = {1: W / 2, 2: W / 2 - 320, 3: W / 2 + 320}
    for pos, idx, h in alturas:
        k = eo(cl((p - (3 - pos) * 0.08) / 0.25))
        c = COCHES[idx]
        x = xs[pos]
        top = 1200 - h * k
        d.rounded_rectangle([x - 140, top, x + 140, 1200], 20, fill=(200, 160, 40) if pos == 1 else ((190, 190, 200) if pos == 2 else (190, 120, 60)))
        texto(d, (x, top + 70), str(pos), 90, (30, 20, 10))
        if k > 0.6:
            capa = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            coche(capa, x, top - 190, c["c"], c["tipo"])
            frame.alpha_composite(capa)
            d = ImageDraw.Draw(frame, "RGBA")
            fs = 30
            while d.textlength(c["n"], font=F(XBOLD, fs)) > 270:
                fs -= 2
            d.text((x, 1240), c["n"], font=F(XBOLD, fs), fill=BLANCO, anchor="mm")
            d.text((x, 1290), f"{c['t']:.2f} s".replace(".", ","), font=F(BLACK, 40), fill=AMARILLO, anchor="mm")
    if p > 0.6:
        k = eb(cl((p - 0.6) / 0.2))
        d.rounded_rectangle([110, 1380, W - 110, 1560], 40, fill=(10, 14, 40, 230), outline=(120, 200, 90), width=5)
        capa = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        coche(capa, 230, 1470, COCHES[3]["c"], "patinete")
        capa = capa.resize((W, H))
        texto(d, (620, 1440), "El patinete:", int(46 * max(k, .05)), BLANCO, fuente=XBOLD)
        texto(d, (620, 1505), "25 km/h (por ley)", int(64 * max(k, .05)), (120, 200, 90), stroke=5)


def esc_porque(frame, p, e, ctx):
    frame.alpha_composite(gc.degradado((10, 20, 50), (20, 60, 120)))
    d = ImageDraw.Draw(frame, "RGBA")
    texto(d, (W / 2, 300), "¿POR QUÉ GANA", 90, BLANCO, stroke=8)
    texto(d, (W / 2, 410), "EL BUGATTI?", 100, AMARILLO, stroke=9)
    # rayo animado
    k = eo(cl(p / 0.3))
    pts = [(540, 560), (470, 760), (560, 760), (500, 960)]
    vis = pts[:2 + int(k * 2)]
    d.line(vis, fill=AMARILLO, width=30, joint="curve")
    if p > 0.3:
        pildora(d, W / 2, 1080, "tracción a las 4 ruedas", 42, BLANCO, (10, 20, 50))
    if p > 0.6:
        k2 = eb(cl((p - 0.6) / 0.2))
        texto(d, (W / 2, 1250), "1.500 CV", int(150 * max(k2, .05)), AMARILLO, stroke=12)
        texto(d, (W / 2, 1380), "Bugatti Chiron", 50, BLANCO, fuente=XBOLD, stroke=5)


def esc_cta(frame, p, e, ctx):
    frame.alpha_composite(gc.degradado((10, 20, 50), (30, 80, 170)))
    d = ImageDraw.Draw(frame, "RGBA")
    k = eb(cl(p / 0.2))
    texto(d, (W / 2, 500), "¿ACERTASTE?", int(120 * max(k, .05)), BLANCO, stroke=9)
    for i, c in enumerate(COCHES):
        kk = eb(cl((p - 0.1 - i * 0.06) / 0.2))
        cx = 210 + i * 220
        r = 80 * kk
        d.ellipse([cx - r, 720 - r, cx + r, 720 + r], fill=AMARILLO if i == 0 else BLANCO)
        texto(d, (cx, 720), c["l"], int(90 * max(kk, .05)), (20, 20, 40))
    texto(d, (W / 2, 880), "Comenta tu letra", 56, BLANCO, fuente=XBOLD, stroke=5)
    pulsado = p > 0.7
    bw, bh, by = 560, 130, 1100
    d.rounded_rectangle([W / 2 - bw / 2, by, W / 2 + bw / 2, by + bh], 65, fill=(60, 60, 80) if pulsado else (255, 40, 60))
    texto(d, (W / 2, by + bh / 2), "SIGUIENDO" if pulsado else "SEGUIR", 58, BLANCO)
    if 0.5 < p < 0.85:
        q = eo(cl((p - 0.5) / 0.2))
        fx, fy = W / 2 + 300 - 220 * q, by + 420 - 340 * q
        tap = cl((p - 0.68) / 0.06)
        r = 46 - 12 * math.sin(math.pi * tap)
        d.ellipse([fx - r, fy - r, fx + r, fy + r], fill=(255, 255, 255, 210), outline=AMARILLO, width=6)


ESC = {"gancho": esc_gancho, "parrilla": esc_parrilla, "semaforo": esc_semaforo, "carrera": esc_carrera,
       "podio": esc_podio, "porque": esc_porque, "cta": esc_cta}


# ------------------------------------------------------------------ sonido
def motor(dur, f_ini, f_fin, ruido=0.15, semilla=0):
    n = int(dur * SR)
    t = np.arange(n) / SR
    f = f_ini + (f_fin - f_ini) * np.clip(t / dur, 0, 1) ** 0.7
    fase = 2 * np.pi * np.cumsum(f) / SR
    saw = 2 * ((fase / (2 * np.pi)) % 1) - 1
    son = 0.6 * saw + 0.4 * np.sign(np.sin(fase * 0.5))
    rng = np.random.default_rng(semilla)
    son += rng.standard_normal(n) * ruido
    son = np.convolve(son, np.ones(8) / 8, mode="same")
    return son * 0.18


def pitido(f, dur=0.25):
    n = int(dur * SR)
    t = np.arange(n) / SR
    return np.sin(2 * np.pi * f * t) * np.exp(-t * 6) * 0.35


def main():
    gc.ETIQUETA[0], gc.ETIQUETA[1] = "MOTOR", (255, 140, 0)
    segs, pcms, t = [], [], 0.0
    for e in ESCENAS:
        mp3, pal = asyncio.run(gs._tts(e["voz"], "es-ES-AlvaroNeural", "+12%", "+0Hz"))
        pcm = gs.mp3_a_pcm(mp3)
        nz = np.nonzero(np.abs(pcm) > 0.01)[0]
        pcm = pcm[: nz[-1] + int(0.05 * SR)] if len(nz) else pcm
        dur = len(pcm) / SR + 0.25 + e.get("pausa", 0)
        if e["tipo"] == "carrera":
            dur = max(dur, 3.0 * CAMARA_LENTA + 0.5)
        if e["tipo"] == "semaforo":
            dur = max(dur, 3.2)
        segs.append({**e, "ini": t, "fin": t + dur, "pal": [(t + a, t + b, w) for a, b, w in pal]})
        pcms.append(np.concatenate([pcm, np.zeros(int(dur * SR) - len(pcm), np.float32)]))
        t += dur
        print(f"  {e['tipo']}: {dur:.1f}s")
    total = t + 0.4
    voz = np.concatenate(pcms + [np.zeros(int(0.4 * SR), np.float32)])
    voz = voz / (np.abs(voz).max() + 1e-6) * 0.95
    sfx = np.zeros_like(voz)

    def poner(snd, seg, gain=1.0):
        i0 = max(0, int(seg * SR))
        x = snd[: max(0, len(sfx) - i0)]
        sfx[i0:i0 + len(x)] += x * gain

    S = {s["tipo"]: s for s in segs}
    # ralentí durante gancho, parrilla y semáforo
    poner(motor(S["semaforo"]["fin"] - S["gancho"]["ini"], 45, 60, 0.1, 1), S["gancho"]["ini"], 0.6)
    sem = S["semaforo"]
    dsem = sem["fin"] - sem["ini"]
    for i in range(5):
        poner(pitido(440), sem["ini"] + i * 0.15 * dsem, 1.0)
    poner(pitido(880, 0.5), sem["ini"] + 0.85 * dsem, 1.2)
    car = S["carrera"]
    poner(motor(car["fin"] - car["ini"], 60, 260, 0.2, 2), car["ini"], 1.0)
    poner(motor(car["fin"] - car["ini"], 50, 200, 0.2, 3), car["ini"], 0.6)
    for s in segs[1:]:
        if s["tipo"] in ("podio", "porque", "cta"):
            poner(gs.whoosh(), s["ini"] - 0.15, 0.6)
    poner(gs.pop(), S["podio"]["ini"] + 0.1, 1.2)
    mus = gs.musica(len(voz) / SR + 0.1)[: len(voz)] * 0.6
    mezcla = np.clip(voz + sfx + mus, -1, 1)
    wav = SALIDA / "carrera_super.wav"
    with wave.open(str(wav), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes((mezcla * 32767).astype(np.int16).tobytes())

    mp4 = SALIDA / "carrera_super.mp4"
    ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                           "-r", str(FPS), "-i", "pipe:0", "-i", str(wav), "-c:v", "libx264", "-preset", "medium",
                           "-crf", "19", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-shortest",
                           "-movflags", "+faststart", str(mp4)], stdin=subprocess.PIPE)
    ctx = {}
    for fi in range(int(total * FPS)):
        tt = fi / FPS
        s = next((x for x in segs if x["ini"] <= tt < x["fin"]), segs[-1])
        p = min(1.0, (tt - s["ini"]) / (s["fin"] - s["ini"]))
        ctx["t"] = tt
        frame = Image.new("RGBA", (W, H), (0, 0, 0, 255))
        ESC[s["tipo"]](frame, p, s, ctx)
        if s["tipo"] == "carrera" and p < 0.06:
            dx = int(math.sin(tt * 80) * 22 * (1 - p / 0.06))
            frame = frame.transform(frame.size, Image.AFFINE, (1, 0, dx, 0, 1, 0))
        cabecera(frame, tt / total)
        subtitulo(frame, s["pal"], tt)
        ff.stdin.write(frame.convert("RGB").tobytes())
    ff.stdin.close()
    ff.wait()
    wav.unlink()
    print("Listo:", mp4)


if __name__ == "__main__":
    os.environ.setdefault("SSL_CERT_FILE", "/root/.ccr/ca-bundle.crt")
    main()
