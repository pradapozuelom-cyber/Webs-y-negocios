#!/usr/bin/env python3
"""Parte 2 de "La ciudad dentro de tu cuerpo": llega un virus de la gripe.
Reutiliza personajes y fondo de generar_historia.py.

Uso:
    python3 shorts/generar_historia2.py
"""
import asyncio
import math
import os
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
from generar_historia import (W, H, FPS, SR, SALIDA, boca, cartel, globulo_blanco, globulo_rojo,  # noqa: E402
                              ojos, tunel)

MORADO = (150, 70, 220)
MORADO_OSC = (90, 30, 150)
AZUL_ANT = (90, 200, 255)

ESCENAS = [
    {"tipo": "intro", "voz": "Parte dos. La ciudad de tu cuerpo está tranquila… hasta que llega un enemigo mucho más listo que las bacterias: el virus de la gripe."},
    {"tipo": "fabrica", "voz": "El virus no ataca de frente. Se cuela dentro de una de tus células, y la convierte en una fábrica de copias. En pocas horas, de una sola salen miles de virus."},
    {"tipo": "fiebre", "voz": "Tu cuerpo activa la alarma, y sube la calefacción. Eso es la fiebre. Con el calor, los virus se copian peor, y tu policía trabaja más rápido."},
    {"tipo": "misiles", "voz": "Entonces los linfocitos sacan su arma secreta: los anticuerpos. Son como misiles hechos a medida, que se pegan al virus y lo dejan inútil."},
    {"tipo": "sebusca", "voz": "Y lo mejor: tu cuerpo se guarda una foto del virus. Si algún día vuelve, lo reconoce al instante. Así es como funcionan las vacunas."},
    {"tipo": "final", "voz": "Por eso a los pocos días te curas. ¿Quieres la parte tres? Comenta parte tres, y sígueme para no perdértela."},
]


# ------------------------------------------------------------------ personajes nuevos
def virus(d, cx, cy, s, t, sem=0, cara="malvada", sudor=False, atado=0.0):
    bob = math.sin(t * 6 + sem) * 7 * s
    cy += bob
    gir = t * 0.6 + sem
    for i in range(12):
        ang = gir + i * math.pi / 6
        x1, y1 = cx + math.cos(ang) * 70 * s, cy + math.sin(ang) * 70 * s
        x2, y2 = cx + math.cos(ang) * 108 * s, cy + math.sin(ang) * 108 * s
        d.line([(x1, y1), (x2, y2)], fill=MORADO_OSC, width=int(9 * s))
        d.ellipse([x2 - 13 * s, y2 - 13 * s, x2 + 13 * s, y2 + 13 * s], fill=(255, 90, 160))
    d.ellipse([cx - 78 * s, cy - 78 * s, cx + 78 * s, cy + 78 * s], fill=MORADO)
    d.ellipse([cx - 55 * s, cy - 60 * s, cx - 15 * s, cy - 35 * s], fill=(200, 160, 255, 170))
    if cara == "ko":
        for sx in (-1, 1):
            x = cx + sx * 26 * s
            d.line([(x - 12 * s, cy - 22 * s), (x + 12 * s, cy - 2 * s)], fill=(30, 10, 40), width=int(6 * s))
            d.line([(x - 12 * s, cy - 2 * s), (x + 12 * s, cy - 22 * s)], fill=(30, 10, 40), width=int(6 * s))
        boca(d, cx, cy + 26 * s, s, "susto")
    else:
        ojos(d, cx, cy - 12 * s, s * 0.9, t, enfado=True, semilla=sem)
        boca(d, cx, cy + 26 * s, s * 0.9, "malvada" if cara == "malvada" else "susto")
    if sudor:
        for k in range(2):
            fase = ((t * 1.5 + k * 0.5 + sem * 0.1) % 1)
            x = cx + (60 if k == 0 else -64) * s
            y = cy - 40 * s + fase * 70 * s
            d.ellipse([x - 9 * s, y - 13 * s, x + 9 * s, y + 13 * s], fill=(150, 220, 255, int(255 * (1 - fase))))


def anticuerpo(d, x, y, s, ang, color=AZUL_ANT):
    """Forma de Y. ang = dirección de vuelo (rad); los brazos van delante."""
    ux, uy = math.cos(ang), math.sin(ang)
    px, py = -uy, ux
    cola = (x - ux * 60 * s, y - uy * 60 * s)
    centro = (x, y)
    b1 = (x + ux * 40 * s + px * 34 * s, y + uy * 40 * s + py * 34 * s)
    b2 = (x + ux * 40 * s - px * 34 * s, y + uy * 40 * s - py * 34 * s)
    for a, b in ((cola, centro), (centro, b1), (centro, b2)):
        d.line([a, b], fill=(10, 30, 60), width=int(20 * s))
        d.line([a, b], fill=color, width=int(12 * s))
    # estela
    for k in range(1, 5):
        r = (8 - k) * s
        ex, ey = cola[0] - ux * k * 22 * s, cola[1] - uy * k * 22 * s
        d.ellipse([ex - r, ey - r, ex + r, ey + r], fill=(255, 220, 120, 200 - k * 40))


def celula_casa(d, cx, cy, s, t, infect=0.0):
    col = (int(240 - 60 * infect), int(170 - 90 * infect), int(160 + 40 * infect))
    d.rounded_rectangle([cx - 170 * s, cy - 110 * s, cx + 170 * s, cy + 150 * s], 30 * s, fill=col, outline=(80, 20, 40), width=int(6 * s))
    d.polygon([(cx - 200 * s, cy - 100 * s), (cx, cy - 250 * s), (cx + 200 * s, cy - 100 * s)], fill=(170, 40, 60), outline=(80, 20, 40))
    # chimenea humeante
    d.rectangle([cx + 90 * s, cy - 230 * s, cx + 130 * s, cy - 150 * s], fill=(110, 30, 45))
    if infect > 0.3:
        for k in range(3):
            f = (t * 0.8 + k / 3) % 1
            r = (18 + 30 * f) * s
            d.ellipse([cx + 110 * s - r, cy - 250 * s - f * 160 * s - r, cx + 110 * s + r, cy - 250 * s - f * 160 * s + r], fill=(160, 90, 220, int(160 * (1 - f))))
    # cartel FÁBRICA
    if infect > 0.4:
        d.rounded_rectangle([cx - 140 * s, cy - 175 * s, cx + 140 * s, cy - 120 * s], 12, fill=(30, 10, 50))
        d.text((cx, cy - 148 * s), "FÁBRICA DE VIRUS", font=F(BLACK, int(30 * s)), fill=(255, 90, 160), anchor="mm")
    # ventanas con ojos
    ojos(d, cx, cy + 10 * s, s * 1.3, t, enfado=infect > 0.5, semilla=3)
    boca(d, cx, cy + 75 * s, s * 1.3, "susto" if infect > 0.1 else "sonrisa")


def termometro(d, cx, cy, temp):
    d.rounded_rectangle([cx - 40, cy - 330, cx + 40, cy + 200], 40, fill=BLANCO, outline=(30, 30, 40), width=6)
    d.ellipse([cx - 75, cy + 150, cx + 75, cy + 300], fill=(230, 30, 40), outline=(30, 30, 40), width=6)
    k = cl((temp - 35) / 5)
    top = cy + 180 - k * 480
    d.rounded_rectangle([cx - 20, top, cx + 20, cy + 200], 20, fill=(230, 30, 40))
    for i, v in enumerate(range(36, 41)):
        y = cy + 180 - ((v - 35) / 5) * 480
        d.line([(cx + 40, y), (cx + 70, y)], fill=BLANCO, width=5)
        d.text((cx + 80, y), f"{v}°", font=F(XBOLD, 38), fill=BLANCO, anchor="lm")


# ------------------------------------------------------------------ escenas
def esc_intro(frame, p, e, ctx):
    t = ctx["t"]
    frame.alpha_composite(tunel(t, alarma=cl((p - 0.55) / 0.2) * (0.5 + 0.5 * math.sin(t * 12))))
    d = ImageDraw.Draw(frame, "RGBA")
    k = eb(cl(p / 0.18))
    pildora(d, W / 2, 300, "PARTE 2", int(64 * max(k, .05)), (230, 30, 50), BLANCO)
    texto(d, (W / 2, 430), "LLEGA LA GRIPE", int(120 * max(k, .05)), AMARILLO, stroke=10)
    if p < 0.5:
        globulo_rojo(d, 300, 1000, 1.0, t, sem=1, paquete=True)
        globulo_rojo(d, 780, 1050, 0.9, t, sem=4, paquete=True)
    else:
        kv = eb(cl((p - 0.5) / 0.25))
        virus(d, W / 2, 980, 0.3 + 1.6 * kv, t, sem=0)
        globulo_rojo(d, 160, 1260, 0.7, t, sem=1, cara="susto")
        globulo_rojo(d, 920, 1260, 0.7, t, sem=4, cara="susto")


def esc_fabrica(frame, p, e, ctx):
    t = ctx["t"]
    frame.alpha_composite(tunel(t))
    d = ImageDraw.Draw(frame, "RGBA")
    infect = eo(cl((p - 0.15) / 0.25))
    celula_casa(d, W / 2, 1050, 1.25, t, infect)
    if p < 0.3:  # el virus se cuela por la puerta
        k = eo(cl(p / 0.3))
        virus(d, W / 2 + 420 * (1 - k), 900 + 100 * k, 0.8 * (1 - 0.7 * k), t, sem=1)
    # copias saliendo
    n = int(cl((p - 0.35) / 0.55) * 18)
    for i in range(n):
        f = ((t * 0.5 + i * 0.137) % 1)
        ang = -math.pi / 2 + (i % 2 * 2 - 1) * (0.5 + (i * 0.31) % 1.2)
        rad = 250 + f * 520
        virus(d, W / 2 + math.cos(ang) * rad, 1000 + math.sin(ang) * rad * 0.9, 0.35 + 0.1 * (i % 3), t, sem=i + 2)
    cartel(d, 380, "SECUESTRO", "convierte tu célula en una fábrica", (255, 90, 160), eb(cl(p / 0.2)))
    if p > 0.6:
        kk = eb(cl((p - 0.6) / 0.15))
        cnt = int(1 + 9999 * eo(cl((p - 0.6) / 0.35)))
        texto(d, (W / 2, 1480), f"×{cnt:,}".replace(",", "."), int(110 * max(kk, .05)), AMARILLO, stroke=9)


def esc_fiebre(frame, p, e, ctx):
    t = ctx["t"]
    calor = eo(cl((p - 0.1) / 0.6))
    frame.alpha_composite(tunel(t))
    frame.alpha_composite(Image.new("RGBA", (W, H), (255, 110, 0, int(110 * calor))))
    d = ImageDraw.Draw(frame, "RGBA")
    # ondas de calor
    for i in range(6):
        y = 1700 - ((t * 200 + i * 300) % 1500)
        d.arc([80 + i * 150, y, 200 + i * 150, y + 80], 200, 340, fill=(255, 200, 80, int(150 * calor)), width=6)
    termometro(d, 230, 1000, 36.5 + 2.8 * calor)
    texto(d, (230, 1380), f"{36.5 + 2.8 * calor:.1f}°".replace(".", ","), 84, AMARILLO, stroke=8)
    for i, (x, y) in enumerate([(640, 820), (870, 1000), (640, 1180)]):
        virus(d, x + math.sin(t * 9 + i) * 8 * calor, y, 0.75 - 0.15 * calor, t, sem=i, cara="malvada" if calor < 0.5 else "susto", sudor=calor > 0.4)
    cartel(d, 380, "FIEBRE", "tu cuerpo sube la calefacción", (255, 160, 60), eb(cl(p / 0.2)))


def esc_misiles(frame, p, e, ctx):
    t = ctx["t"]
    frame.alpha_composite(tunel(t))
    d = ImageDraw.Draw(frame, "RGBA")
    objetivos = [(700, 760), (860, 1020), (650, 1250)]
    globulo_blanco(d, 200, 1020, 0.9, t, sem=2, cara="enfado")
    for i, (vx, vy) in enumerate(objetivos):
        ti = 0.25 + i * 0.12
        k = eo(cl((p - ti) / 0.2))
        pegado = p >= ti + 0.2
        virus(d, vx, vy, 0.75, t, sem=i, cara="ko" if pegado else ("susto" if k > 0.3 else "malvada"))
        if k > 0:
            sx, sy = 260, 1000
            # 3 anticuerpos por virus, desde ángulos distintos
            for j in range(3):
                off = (j - 1) * 0.9
                tx = vx + math.cos(math.pi + off) * 95
                ty = vy + math.sin(math.pi + off) * 95
                x = sx + (tx - sx) * k
                y = sy + (ty - sy) * k - math.sin(k * math.pi) * 120 * (j - 1)
                ang = math.atan2(vy - y, vx - x)
                anticuerpo(d, x, y, 0.8, ang)
    cartel(d, 380, "ANTICUERPOS", "misiles hechos a medida", AZUL_ANT, eb(cl(p / 0.2)))


def esc_sebusca(frame, p, e, ctx):
    t = ctx["t"]
    frame.alpha_composite(tunel(t))
    d = ImageDraw.Draw(frame, "RGBA")
    k = eb(cl(p / 0.25))
    img = Image.new("RGBA", (700, 900), (0, 0, 0, 0))
    di = ImageDraw.Draw(img, "RGBA")
    di.rectangle([0, 0, 700, 900], fill=(235, 210, 160), outline=(110, 70, 30), width=14)
    di.text((350, 110), "SE BUSCA", font=F(BLACK, 110), fill=(110, 40, 20), anchor="mm")
    di.rectangle([110, 200, 590, 620], fill=(250, 235, 200), outline=(110, 70, 30), width=8)
    virus(di, 350, 410, 1.45, t, sem=0)
    di.text((350, 690), "VIRUS DE LA GRIPE", font=F(BLACK, 52), fill=(60, 30, 10), anchor="mm")
    di.text((350, 780), "si lo ves: ¡ATACAR!", font=F(XBOLD, 46), fill=(180, 20, 20), anchor="mm")
    s = max(k, .05)
    img = img.resize((int(700 * s), int(900 * s))).rotate(-4 + 4 * math.sin(t * 2), resample=3, expand=True)
    frame.alpha_composite(img, (int(W / 2 - img.width / 2), int(1000 - img.height / 2)))
    d = ImageDraw.Draw(frame, "RGBA")
    cartel(d, 380, "MEMORIA", "tu cuerpo guarda su foto", (120, 230, 150), eb(cl(p / 0.2)))
    if p > 0.62:
        k2 = eb(cl((p - 0.62) / 0.15))
        pildora(d, W / 2, 1520, "💉 = así funcionan las vacunas".replace("💉 = ", ""), int(54 * max(k2, .05)), (0, 170, 140), BLANCO)


def esc_final(frame, p, e, ctx):
    t = ctx["t"]
    frame.alpha_composite(tunel(t))
    d = ImageDraw.Draw(frame, "RGBA")
    globulo_rojo(d, 230, 1000, 1.0, t, sem=1, paquete=True)
    globulo_blanco(d, W / 2, 980, 0.95, t, sem=3)
    globulo_rojo(d, 850, 1000, 1.0, t, sem=6, paquete=True)
    anticuerpo(d, 330, 1250, 0.8, -math.pi / 2 + math.sin(t * 3) * 0.3)
    anticuerpo(d, 750, 1250, 0.8, -math.pi / 2 - math.sin(t * 3) * 0.3)
    k = eb(cl(p / 0.2))
    texto(d, (W / 2, 330), "VIRUS DERROTADO", int(96 * max(k, .05)), AMARILLO, stroke=9)
    texto(d, (W / 2, 440), "y tú, curado", int(70 * max(k, .05)), BLANCO, stroke=7)
    if p > 0.35:
        k2 = eb(cl((p - 0.35) / 0.2))
        img = Image.new("RGBA", (W, 240), (0, 0, 0, 0))
        di = ImageDraw.Draw(img)
        di.rounded_rectangle([150, 20, W - 150, 220], 50, fill=(230, 30, 50, 240), outline=BLANCO, width=6)
        di.text((W / 2, 85), "¿QUIERES LA PARTE 3?", font=F(BLACK, 54), fill=BLANCO, anchor="mm")
        di.text((W / 2, 160), "comenta «PARTE 3»", font=F(XBOLD, 46), fill=AMARILLO, anchor="mm")
        img = img.rotate(-3 * k2, resample=3).resize((W, max(1, int(240 * max(k2, .05)))))
        frame.alpha_composite(img, (0, 1340))


ESC = {"intro": esc_intro, "fabrica": esc_fabrica, "fiebre": esc_fiebre, "misiles": esc_misiles,
       "sebusca": esc_sebusca, "final": esc_final}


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

    def at(tipo, frac):
        s = S[tipo]
        return s["ini"] + frac * (s["fin"] - s["ini"])

    n2 = int(2.0 * SR)
    a2 = np.arange(n2) / SR
    sirena = np.sin(2 * np.pi * (700 + 250 * np.sin(2 * np.pi * 2 * a2)) * a2) * 0.12
    nt = int(0.35 * SR)
    tt = np.arange(nt) / SR
    boom = np.random.default_rng(3).standard_normal(nt) * np.exp(-tt * 12) * 0.5 + np.sin(2 * np.pi * 60 * tt) * np.exp(-tt * 8) * 0.6
    misil = np.sin(2 * np.pi * (1400 - 1000 * tt / tt[-1]) * tt) * np.exp(-tt * 3) * 0.15
    sello = np.sin(2 * np.pi * 120 * tt) * np.exp(-tt * 20) * 0.9
    for s in segs[1:]:
        poner(gs.whoosh(), s["ini"] - 0.15, 0.6)
    poner(sirena, at("intro", 0.55), 1.0)
    for i in range(18):
        poner(gs.pop(), at("fabrica", 0.35 + i * 0.03), 0.45)
    for i in range(3):
        ti = 0.25 + i * 0.12
        poner(misil, at("misiles", ti), 1.0)
        poner(boom, at("misiles", ti + 0.2), 0.8)
    poner(sello, at("sebusca", 0.12), 1.2)
    poner(gs.pop(), at("final", 0.35), 1.0)
    mus = gs.musica(len(voz) / SR + 0.1)[: len(voz)] * 0.8
    mezcla = np.clip(voz + sfx + mus, -1, 1)
    wav = SALIDA / "historia_cuerpo2.wav"
    with wave.open(str(wav), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes((mezcla * 32767).astype(np.int16).tobytes())

    mp4 = SALIDA / "historia_cuerpo2.mp4"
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
        if s["tipo"] == "misiles":
            for i in range(3):
                q = p - (0.45 + i * 0.12)
                if 0 < q < 0.03:
                    dx = int(math.sin(tt_ * 90) * 20)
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
