#!/usr/bin/env python3
"""Short animado con historia y personajes: "La ciudad dentro de tu cuerpo".
Glóbulos rojos (repartidores), plaquetas (albañiles), glóbulos blancos (policía) y bacterias (villanas).

Uso:
    python3 shorts/generar_historia.py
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
ROJO = (215, 40, 55)
ROJO_OSC = (150, 20, 35)
VERDE = (120, 200, 60)

ESCENAS = [
    {"tipo": "intro", "voz": "Dentro de tu cuerpo hay una ciudad donde viven billones de bichitos. Y hoy… la van a atacar."},
    {"tipo": "rojos", "voz": "Estos son los glóbulos rojos, los repartidores. Se pasan el día llevando oxígeno a cada rincón del cuerpo. Y hay unos veinticinco billones."},
    {"tipo": "corte", "voz": "Pero un día… ¡zas! Te cortas con un papel. Se abre una grieta en la pared, y por ella se cuelan unas bacterias con muy malas intenciones."},
    {"tipo": "plaquetas", "voz": "¡Alarma! Llegan corriendo las plaquetas, las albañiles de la ciudad. Se pegan unas a otras, y tapan el agujero para que no entre nadie más."},
    {"tipo": "blancos", "voz": "Y entonces aparecen los glóbulos blancos, la policía. Persiguen a las bacterias por toda la ciudad… y se las comen. Literalmente."},
    {"tipo": "final", "voz": "En unos días la herida se cierra, y aquí no ha pasado nada. Todo esto ocurre cada vez que te haces un corte. ¿Quieres la parte dos? Comenta parte dos, y sígueme."},
]


# ------------------------------------------------------------------ fondo: vaso sanguíneo
def tunel(t, alarma=0.0):
    img = Image.new("RGBA", (W, H), (60, 8, 18, 255))
    d = ImageDraw.Draw(img, "RGBA")
    cx, cy = W / 2, 820
    for i in range(14):
        k = ((i + (t * 0.6) % 1) / 14)
        r = 40 + (k ** 2) * 1500
        a = int(40 + 120 * k)
        col = (180 + int(60 * alarma), 40, 60, a)
        d.ellipse([cx - r, cy - r * 0.8, cx + r, cy + r * 0.8], outline=col, width=int(4 + 18 * k))
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(glow).ellipse([cx - 160, cy - 130, cx + 160, cy + 130], fill=(255, 150, 160, 120))
    img.alpha_composite(glow.filter(ImageFilter.GaussianBlur(60)))
    if alarma > 0:
        img.alpha_composite(Image.new("RGBA", (W, H), (255, 0, 30, int(70 * alarma))))
    return img


def pared(d, y0, grieta=0.0):
    d.rectangle([0, y0, W, H], fill=(120, 25, 40))
    for row in range(0, H - y0, 70):
        off = 0 if (row // 70) % 2 == 0 else 70
        for x in range(-140 + off, W, 140):
            d.rounded_rectangle([x + 4, y0 + row + 4, x + 136, y0 + row + 66], 10, fill=(150, 35, 50))
    if grieta > 0:
        pts = [(W / 2 - 160 * grieta, y0 + 10), (W / 2 - 60, y0 + 90), (W / 2 + 20, y0 + 40), (W / 2 + 90, y0 + 130), (W / 2 + 170 * grieta, y0 + 60)]
        d.line(pts, fill=(20, 0, 5), width=int(10 + 30 * grieta), joint="curve")


# ------------------------------------------------------------------ personajes
def ojos(d, cx, cy, s, t, enfado=False, semilla=0, mira=0.0):
    parp = 1 - max(0, math.sin(t * 2.3 + semilla)) ** 40
    for sx in (-1, 1):
        x = cx + sx * 26 * s
        d.ellipse([x - 17 * s, cy - 20 * s * parp, x + 17 * s, cy + 20 * s * parp], fill=BLANCO)
        if parp > 0.3:
            d.ellipse([x - 8 * s + mira * 6 * s, cy - 8 * s, x + 8 * s + mira * 6 * s, cy + 8 * s], fill=(20, 15, 25))
        if enfado:
            d.line([(x - 22 * s, cy - 32 * s + (sx * 8 * s)), (x + 22 * s, cy - 32 * s - (sx * 8 * s))], fill=(20, 10, 15), width=int(7 * s))


def boca(d, cx, cy, s, tipo="sonrisa"):
    if tipo == "sonrisa":
        d.arc([cx - 22 * s, cy - 14 * s, cx + 22 * s, cy + 16 * s], 15, 165, fill=(40, 10, 20), width=int(6 * s))
    elif tipo == "susto":
        d.ellipse([cx - 13 * s, cy - 6 * s, cx + 13 * s, cy + 22 * s], fill=(40, 10, 20))
    elif tipo == "malvada":
        d.chord([cx - 30 * s, cy - 18 * s, cx + 30 * s, cy + 22 * s], 0, 180, fill=(40, 10, 20))
        for i in range(-2, 3):
            d.polygon([(cx + i * 10 * s - 5 * s, cy + 2 * s), (cx + i * 10 * s + 5 * s, cy + 2 * s), (cx + i * 10 * s, cy + 12 * s)], fill=BLANCO)


def globulo_rojo(d, cx, cy, s, t, sem=0, cara="sonrisa", paquete=False):
    bob = math.sin(t * 6 + sem) * 8 * s
    cy += bob
    d.ellipse([cx - 95 * s, cy - 75 * s, cx + 95 * s, cy + 75 * s], fill=ROJO)
    d.ellipse([cx - 55 * s, cy - 40 * s, cx + 55 * s, cy + 40 * s], fill=(190, 30, 45))
    d.ellipse([cx - 70 * s, cy - 62 * s, cx - 30 * s, cy - 40 * s], fill=(255, 140, 150, 160))
    ojos(d, cx, cy - 12 * s, s, t, semilla=sem)
    boca(d, cx, cy + 22 * s, s, cara)
    for sx in (-1, 1):
        lx = cx + sx * 40 * s
        pie = math.sin(t * 12 + sem + sx) * 10 * s
        d.line([(lx, cy + 70 * s), (lx + pie, cy + 110 * s)], fill=ROJO_OSC, width=int(10 * s))
        d.ellipse([lx + pie - 16 * s, cy + 102 * s, lx + pie + 16 * s, cy + 118 * s], fill=ROJO_OSC)
    if paquete:
        bx, by = cx + 70 * s, cy - 110 * s
        d.ellipse([bx - 42 * s, by - 42 * s, bx + 42 * s, by + 42 * s], fill=(140, 210, 255), outline=BLANCO, width=int(4 * s))
        d.text((bx, by), "O₂", font=F(BLACK, int(34 * s)), fill=(10, 40, 90), anchor="mm")


def globulo_blanco(d, cx, cy, s, t, sem=0, cara="sonrisa"):
    bob = math.sin(t * 5 + sem) * 6 * s
    cy += bob
    for a in range(8):
        ang = a * math.pi / 4 + t * 0.8
        rx, ry = cx + math.cos(ang) * 70 * s, cy + math.sin(ang) * 65 * s
        d.ellipse([rx - 55 * s, ry - 55 * s, rx + 55 * s, ry + 55 * s], fill=(240, 240, 250))
    d.ellipse([cx - 100 * s, cy - 95 * s, cx + 100 * s, cy + 95 * s], fill=(245, 245, 255))
    # gorra de policía
    d.rounded_rectangle([cx - 85 * s, cy - 150 * s, cx + 85 * s, cy - 95 * s], 20 * s, fill=(30, 50, 140))
    d.rectangle([cx - 100 * s, cy - 100 * s, cx + 100 * s, cy - 85 * s], fill=(20, 30, 90))
    d.ellipse([cx - 16 * s, cy - 140 * s, cx + 16 * s, cy - 108 * s], fill=AMARILLO)
    ojos(d, cx, cy - 20 * s, s * 1.2, t, enfado=(cara != "sonrisa"), semilla=sem)
    boca(d, cx, cy + 35 * s, s * 1.2, "sonrisa" if cara == "sonrisa" else "malvada" if cara == "come" else "susto")


def plaqueta(d, cx, cy, s, t, sem=0):
    rnd = random.Random(sem)
    pts = []
    for i in range(7):
        ang = i * 2 * math.pi / 7
        r = (38 + rnd.uniform(-8, 8)) * s
        pts.append((cx + math.cos(ang) * r * 1.2, cy + math.sin(ang) * r))
    d.polygon(pts, fill=(250, 210, 70))
    ojos(d, cx, cy - 4 * s, s * 0.55, t, semilla=sem)
    d.arc([cx - 10 * s, cy + 4 * s, cx + 10 * s, cy + 16 * s], 15, 165, fill=(60, 40, 10), width=int(4 * s))


def bacteria(d, cx, cy, s, t, sem=0):
    bob = math.sin(t * 7 + sem) * 6 * s
    cy += bob
    for i in range(10):
        ang = i * 2 * math.pi / 10 + t
        x1, y1 = cx + math.cos(ang) * 70 * s, cy + math.sin(ang) * 45 * s
        x2, y2 = cx + math.cos(ang) * 100 * s, cy + math.sin(ang) * 70 * s
        d.line([(x1, y1), (x2, y2)], fill=(70, 140, 30), width=int(8 * s))
    d.rounded_rectangle([cx - 85 * s, cy - 50 * s, cx + 85 * s, cy + 50 * s], 50 * s, fill=VERDE)
    d.ellipse([cx - 60 * s, cy - 38 * s, cx - 20 * s, cy - 18 * s], fill=(180, 240, 120, 160))
    for sx in (-1, 1):
        x = cx + sx * 26 * s
        d.ellipse([x - 14 * s, cy - 24 * s, x + 14 * s, cy + 4 * s], fill=(255, 230, 0))
        d.ellipse([x - 6 * s, cy - 16 * s, x + 6 * s, cy - 4 * s], fill=(180, 0, 0))
        d.line([(x - 20 * s, cy - 34 * s - sx * 8 * s), (x + 20 * s, cy - 34 * s + sx * 8 * s)], fill=(30, 60, 10), width=int(7 * s))
    boca(d, cx, cy + 18 * s, s * 0.9, "malvada")


def cartel(d, y, titulo, sub, color, k):
    if k <= 0:
        return
    f1 = F(BLACK, int(62 * max(k, .05)))
    tw = d.textlength(titulo, font=f1)
    if sub:
        tw = max(tw, d.textlength(sub, font=F(XBOLD, int(38 * max(k, .05)))))
    d.rounded_rectangle([W / 2 - tw / 2 - 40, y - 50, W / 2 + tw / 2 + 40, y + 50 + (54 if sub else 0)], 34, fill=(10, 10, 25, 220), outline=color, width=5)
    d.text((W / 2, y), titulo, font=f1, fill=color, anchor="mm")
    if sub:
        d.text((W / 2, y + 62), sub, font=F(XBOLD, int(38 * max(k, .05))), fill=BLANCO, anchor="mm")


# ------------------------------------------------------------------ escenas
def esc_intro(frame, p, e, ctx):
    t = ctx["t"]
    frame.alpha_composite(tunel(t, alarma=max(0, (p - 0.7) / 0.3) * (0.5 + 0.5 * math.sin(t * 12))))
    d = ImageDraw.Draw(frame, "RGBA")
    rnd = random.Random(1)
    for i in range(12):
        prof = ((i / 12) + t * 0.15) % 1
        s = 0.15 + prof * 0.9
        ang = rnd.uniform(0, 6.28)
        rad = prof * 520
        globulo_rojo(d, W / 2 + math.cos(ang) * rad, 820 + math.sin(ang) * rad * 0.7, s, t, sem=i)
    k = eb(cl(p / 0.2))
    texto(d, (W / 2, 300), "EN TU CUERPO HAY", int(84 * max(k, .05)), BLANCO, stroke=8)
    texto(d, (W / 2, 420), "UNA CIUDAD", int(140 * max(k, .05)), AMARILLO, stroke=11)
    if p > 0.65:
        k2 = eb(cl((p - 0.65) / 0.15))
        pildora(d, W / 2, 1420, "y hoy la van a atacar", int(52 * max(k2, .05)), (230, 30, 50), BLANCO)


def esc_rojos(frame, p, e, ctx):
    t = ctx["t"]
    frame.alpha_composite(tunel(t))
    d = ImageDraw.Draw(frame, "RGBA")
    for i in range(3):
        x = -250 + ((p * 1.3 + i * 0.33) % 1.2) * (W + 400)
        globulo_rojo(d, x, 1000 + (i % 2) * 140, 1.15, t, sem=i * 3, paquete=True)
    cartel(d, 380, "GLÓBULOS ROJOS", "los repartidores de oxígeno", (255, 120, 130), eb(cl(p / 0.2)))
    if p > 0.55:
        k = eb(cl((p - 0.55) / 0.2))
        texto(d, (W / 2, 1420), "≈ 25 BILLONES", int(100 * max(k, .05)), AMARILLO, stroke=9)


def esc_corte(frame, p, e, ctx):
    t = ctx["t"]
    alarma = 0.0 if p < 0.2 else (0.5 + 0.5 * math.sin(t * 14))
    frame.alpha_composite(tunel(t, alarma * 0.8))
    d = ImageDraw.Draw(frame, "RGBA")
    g = eo(cl((p - 0.12) / 0.15))
    pared(d, 1150, g)
    globulo_rojo(d, 260, 900, 1.0, t, sem=1, cara="susto" if p > 0.2 else "sonrisa")
    globulo_rojo(d, 820, 880, 0.9, t, sem=4, cara="susto" if p > 0.2 else "sonrisa")
    if p < 0.22:
        texto(d, (W / 2, 420), "¡ZAS!", int(150 * eb(cl((p - 0.1) / 0.1)) + 1), AMARILLO, stroke=12)
    for i in range(3):
        ti = 0.35 + i * 0.12
        if p < ti:
            continue
        k = eo(cl((p - ti) / 0.25))
        x = W / 2 + (i - 1) * 260 * k
        y = 1180 - 330 * k
        bacteria(d, x, y, 0.4 + 0.6 * k, t, sem=i)
    if p > 0.3:
        cartel(d, 380, "¡ALERTA! BACTERIAS", None, (140, 230, 80), eb(cl((p - 0.3) / 0.2)))


def esc_plaquetas(frame, p, e, ctx):
    t = ctx["t"]
    frame.alpha_composite(tunel(t, 0.2))
    d = ImageDraw.Draw(frame, "RGBA")
    pared(d, 1150, 1.0)
    destinos = [(W / 2 - 140 + (i % 5) * 70, 1170 + (i // 5) * 45) for i in range(10)]
    for i, (dx, dy) in enumerate(destinos):
        ti = i * 0.05
        k = eo(cl((p - ti) / 0.4))
        sx = -100 if i % 2 == 0 else W + 100
        x = sx + (dx - sx) * k
        y = 500 + (dy - 500) * k - math.sin(k * math.pi) * 150
        plaqueta(d, x, y, 1.0, t, sem=i)
    for i in range(2):
        bacteria(d, W / 2 + (i * 2 - 1) * 280, 820, 0.85, t, sem=i + 5)
    cartel(d, 380, "PLAQUETAS", "las albañiles: tapan el agujero", (250, 210, 70), eb(cl(p / 0.2)))


def esc_blancos(frame, p, e, ctx):
    t = ctx["t"]
    frame.alpha_composite(tunel(t))
    d = ImageDraw.Draw(frame, "RGBA")
    # persecución y "comida"
    bx = W / 2 + 260 - 300 * eo(cl(p / 0.5))
    comido = cl((p - 0.5) / 0.25)
    wx = -150 + (W / 2 + 120) * eo(cl(p / 0.55))
    if comido < 1:
        bacteria(d, bx + math.sin(t * 20) * 10, 900, 0.9 * (1 - comido), t, sem=7)
    globulo_blanco(d, wx, 930, 1.25, t, sem=2, cara="come" if 0.4 < p < 0.8 else "sonrisa" if p >= 0.8 else "enfado")
    if p > 0.8:
        texto(d, (W / 2, 1300), "¡ÑAM!", 130, AMARILLO, stroke=10)
    cartel(d, 380, "GLÓBULOS BLANCOS", "la policía del cuerpo", (200, 210, 255), eb(cl(p / 0.2)))


def esc_final(frame, p, e, ctx):
    t = ctx["t"]
    frame.alpha_composite(tunel(t))
    d = ImageDraw.Draw(frame, "RGBA")
    globulo_rojo(d, 230, 1000, 1.0, t, sem=1, paquete=True)
    globulo_blanco(d, W / 2, 980, 0.95, t, sem=3)
    globulo_rojo(d, 850, 1000, 1.0, t, sem=6, paquete=True)
    for i in range(4):
        plaqueta(d, 330 + i * 140, 1230, 0.8, t, sem=i)
    k = eb(cl(p / 0.2))
    texto(d, (W / 2, 330), "ESTO PASA CADA VEZ", int(78 * max(k, .05)), BLANCO, stroke=7)
    texto(d, (W / 2, 430), "QUE TE CORTAS", int(110 * max(k, .05)), AMARILLO, stroke=9)
    if p > 0.5:
        k2 = eb(cl((p - 0.5) / 0.2))
        img = Image.new("RGBA", (W, 240), (0, 0, 0, 0))
        di = ImageDraw.Draw(img)
        di.rounded_rectangle([150, 20, W - 150, 220], 50, fill=(230, 30, 50, 240), outline=BLANCO, width=6)
        di.text((W / 2, 85), "¿QUIERES LA PARTE 2?", font=F(BLACK, 54), fill=BLANCO, anchor="mm")
        di.text((W / 2, 160), "comenta «PARTE 2»", font=F(XBOLD, 46), fill=AMARILLO, anchor="mm")
        img = img.rotate(-3 * k2, resample=3).resize((W, max(1, int(240 * max(k2, .05)))))
        frame.alpha_composite(img, (0, 1340))


ESC = {"intro": esc_intro, "rojos": esc_rojos, "corte": esc_corte, "plaquetas": esc_plaquetas,
       "blancos": esc_blancos, "final": esc_final}


def main():
    gc.ETIQUETA[0], gc.ETIQUETA[1] = "CIENCIA", (0, 200, 170)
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

    def poner(snd, seg, gain=1.0):
        i0 = max(0, int(seg * SR))
        x = snd[: max(0, len(sfx) - i0)]
        sfx[i0:i0 + len(x)] += x * gain

    S = {s["tipo"]: s for s in segs}
    n = int(0.25 * SR)
    tt = np.arange(n) / SR
    zas = np.random.default_rng(1).standard_normal(n) * np.exp(-tt * 18) * 0.7
    sirena = np.concatenate([np.sin(2 * np.pi * (700 + 250 * np.sin(2 * np.pi * 2 * np.arange(int(2.0 * SR)) / SR)) * np.arange(int(2.0 * SR)) / SR) * 0.12])
    nam = np.sin(2 * np.pi * (300 - 200 * tt) * tt) * np.exp(-tt * 10) * 0.5
    for s in segs[1:]:
        poner(gs.whoosh(), s["ini"] - 0.15, 0.6)
    dc = S["corte"]["fin"] - S["corte"]["ini"]
    poner(zas, S["corte"]["ini"] + 0.1 * dc, 1.2)
    poner(sirena, S["corte"]["ini"] + 0.25 * dc, 1.0)
    dp = S["plaquetas"]["fin"] - S["plaquetas"]["ini"]
    for i in range(10):
        poner(gs.pop(), S["plaquetas"]["ini"] + (i * 0.05 + 0.4) * dp, 0.7)
    db = S["blancos"]["fin"] - S["blancos"]["ini"]
    poner(nam, S["blancos"]["ini"] + 0.75 * db, 1.3)
    mus = gs.musica(len(voz) / SR + 0.1)[: len(voz)] * 0.8
    mezcla = np.clip(voz + sfx + mus, -1, 1)
    wav = SALIDA / "historia_cuerpo.wav"
    with wave.open(str(wav), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes((mezcla * 32767).astype(np.int16).tobytes())

    mp4 = SALIDA / "historia_cuerpo.mp4"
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
        if s["tipo"] == "corte" and 0.1 < p < 0.2:
            dx = int(math.sin(tt_ * 90) * 25)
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
