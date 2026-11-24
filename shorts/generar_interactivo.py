#!/usr/bin/env python3
"""Shorts de ciencia interactivos a partir de un guion JSON.

Tipos de escena: gancho, anim (ilustración animada), dato (número grande), quiz (pregunta A/B
con cuenta atrás), respuesta, cta (comenta A o B + botón seguir).

Uso:
    python3 shorts/generar_interactivo.py shorts/guiones/interactivo_trueno.json
"""
import asyncio
import json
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
from generar_cielo import (AMARILLO, BLANCO, BLACK, SEMI, XBOLD, F, cabecera, cl, degradado,  # noqa: E402
                           eb, eo, mezcla, pildora, sol, subtitulo, texto)

W, H, FPS, SR = 1080, 1920, 30, gs.SR
SALIDA = Path(__file__).parent / "salida"
VERDE = (40, 200, 110)


# ------------------------------------------------------------------ escenas genéricas
def fondo(frame, e, p=0.0):
    a, b = e.get("fondo", [[10, 20, 50], [30, 80, 170]])
    frame.alpha_composite(degradado(tuple(a), tuple(b)))


def esc_gancho(frame, p, e, ctx):
    fondo(frame, e)
    if e.get("ilustracion"):
        ILUS[e["ilustracion"]](frame, min(1, p * 1.5), e, ctx)
    d = ImageDraw.Draw(frame, "RGBA")
    lineas = e["titulo"]
    y = 760
    for i, ln in enumerate(lineas):
        k = eb(cl((p - i * 0.08) / 0.25))
        grande = i == len(lineas) - 1
        base = 190 if grande else 96
        while d.textlength(ln, font=F(BLACK, base)) > W - 90:
            base -= 6
        size = base * max(k, 0.05)
        texto(d, (W / 2, y), ln, size, AMARILLO if grande else BLANCO, stroke=10 if grande else 7)
        y += 150 if grande else 115
    if e.get("teaser") and p > 0.5:
        k3 = eb(cl((p - 0.5) / 0.2))
        img = Image.new("RGBA", (W, 200), (0, 0, 0, 0))
        pildora(ImageDraw.Draw(img), W / 2, 100, e["teaser"], 52, (220, 60, 50), BLANCO)
        img = img.rotate(-4 * k3, resample=3)
        frame.alpha_composite(img, (0, int(y + 40)))


def esc_anim(frame, p, e, ctx):
    fondo(frame, e)
    ILUS[e["ilustracion"]](frame, p, e, ctx)
    d = ImageDraw.Draw(frame, "RGBA")
    if e.get("titulo"):
        texto(d, (W / 2, 330), e["titulo"], 84, BLANCO, stroke=7)
    if e.get("etiqueta") and p > 0.45:
        k = eb(cl((p - 0.45) / 0.2))
        img = Image.new("RGBA", (W, 200), (0, 0, 0, 0))
        pildora(ImageDraw.Draw(img), W / 2, 100, e["etiqueta"], 54, AMARILLO, (20, 20, 40))
        img = img.resize((W, max(1, int(200 * max(k, 0.05)))))
        frame.alpha_composite(img, (0, 1400))


def esc_dato(frame, p, e, ctx):
    fondo(frame, e)
    d = ImageDraw.Draw(frame, "RGBA")
    if e.get("antes"):
        texto(d, (W / 2, 620), e["antes"], 64, BLANCO, fuente=XBOLD, stroke=5)
    k = eo(cl(p / 0.45))
    num = e["numero"]
    if isinstance(num, (int, float)):
        val = num * k
        s = f"{val:,.0f}".replace(",", ".") if num >= 100 else f"{val:.1f}".replace(".", ",")
    else:
        s = num
    s += e.get("unidad", "")
    kk = eb(cl(p / 0.3))
    f = 200 * max(kk, 0.05)
    while d.textlength(s, font=F(BLACK, f)) > W - 100:
        f -= 6
    texto(d, (W / 2, 830), s, f, AMARILLO, stroke=12)
    if e.get("despues") and p > 0.3:
        k2 = eo(cl((p - 0.3) / 0.25))
        for i, ln in enumerate(e["despues"]):
            texto(d, (W / 2, 1040 + i * 90 + 40 * (1 - k2)), ln, 60, (255, 255, 255, int(255 * k2)), fuente=XBOLD, stroke=5)


def opciones(d, ops, correcta, revelar, p_rev):
    for i, txt in enumerate(ops):
        l = "AB"[i]
        y = 900 + i * 240
        ok = i == correcta
        if revelar and ok:
            bg, fg, borde = (40, 200, 110, 255), (10, 30, 15), (255, 255, 255)
        elif revelar:
            bg, fg, borde = (60, 60, 80, 170), (200, 200, 210), (80, 80, 100)
        else:
            bg, fg, borde = (255, 255, 255, 240), (20, 20, 40), AMARILLO
        d.rounded_rectangle([80, y, W - 80, y + 200], 40, fill=bg, outline=borde, width=6)
        d.ellipse([110, y + 45, 220, y + 155], fill=AMARILLO if not (revelar and not ok) else (90, 90, 110))
        d.text((165, y + 100), l, font=F(BLACK, 66), fill=(20, 20, 40), anchor="mm")
        f = F(XBOLD, 44)
        lineas, cur = [], ""
        for w in txt.split():
            if d.textlength((cur + " " + w).strip(), font=f) < W - 500:
                cur = (cur + " " + w).strip()
            else:
                lineas.append(cur)
                cur = w
        lineas.append(cur)
        if len(lineas) > 2:
            f = F(XBOLD, 36)
        for j, ln in enumerate(lineas):
            d.text((250, y + 100 + (j - (len(lineas) - 1) / 2) * (f.size + 10)), ln, font=f, fill=fg, anchor="lm")
        if revelar and ok:
            k = eb(cl(p_rev / 0.2))
            r = 50 * k
            cx, cy = W - 150, y + 100
            d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=BLANCO)
            if k > 0.4:
                d.line([(cx - 22, cy + 2), (cx - 6, cy + 20), (cx + 26, cy - 18)], fill=VERDE, width=12)


def pregunta(d, e, k):
    texto(d, (W / 2, 450), "PREGUNTA", int(56 * max(k, 0.1)), AMARILLO, stroke=5)
    for i, ln in enumerate(e["pregunta"]):
        texto(d, (W / 2, 570 + i * 100), ln, 76, BLANCO, stroke=6)


def esc_quiz(frame, p, e, ctx):
    frame.alpha_composite(degradado((40, 10, 80), (110, 40, 170)))
    d = ImageDraw.Draw(frame, "RGBA")
    pregunta(d, e, eb(cl(p / 0.15)))
    opciones(d, e["opciones"], e["correcta"], False, 0)
    seg = ctx["seg"]
    pausa = seg["pausa"] / (seg["fin"] - seg["ini"])
    ini = 1 - pausa
    if p > ini:
        q = (p - ini) / pausa
        n = 3 - int(q * 3)
        sub = (q * 3) % 1
        cx, cy = W / 2, 1470
        d.ellipse([cx - 110, cy - 110, cx + 110, cy + 110], fill=(10, 10, 30, 230))
        d.arc([cx - 110, cy - 110, cx + 110, cy + 110], -90, -90 + 360 * (1 - sub), fill=AMARILLO, width=14)
        texto(d, (cx, cy), str(max(n, 1)), int(130 * (1.3 - 0.3 * eo(sub * 3))), BLANCO)


def esc_respuesta(frame, p, e, ctx):
    frame.alpha_composite(degradado((40, 10, 80), (110, 40, 170)))
    d = ImageDraw.Draw(frame, "RGBA")
    q = ctx["quiz"]
    texto(d, (W / 2, 560), "RESPUESTA", 80, AMARILLO, stroke=6)
    opciones(d, q["opciones"], q["correcta"], True, p)
    if e.get("extra") and p > 0.35:
        k = eo(cl((p - 0.35) / 0.25))
        texto(d, (W / 2, 1460 + 30 * (1 - k)), e["extra"], 52, (255, 255, 255, int(255 * k)), fuente=XBOLD, stroke=5)


def esc_cta(frame, p, e, ctx):
    frame.alpha_composite(degradado((10, 20, 50), (30, 80, 170)))
    d = ImageDraw.Draw(frame, "RGBA")
    k = eb(cl(p / 0.2))
    texto(d, (W / 2, 560), e.get("titulo", "¿ACERTASTE?"), int(110 * max(k, 0.05)), BLANCO, stroke=8)
    for i, l in enumerate("AB"):
        kk = eb(cl((p - 0.1 - i * 0.08) / 0.2))
        cx = W / 2 - 170 + i * 340
        r = 120 * kk
        ok = i == ctx["quiz"]["correcta"]
        d.ellipse([cx - r, 820 - r, cx + r, 820 + r], fill=AMARILLO if ok else BLANCO)
        texto(d, (cx, 820), l, int(140 * max(kk, 0.05)), (20, 20, 40))
    texto(d, (W / 2, 1010), "Coméntalo abajo", 54, BLANCO, fuente=XBOLD, stroke=5)
    pulsado = p > 0.7
    bw, bh, by = 560, 130, 1230
    d.rounded_rectangle([W / 2 - bw / 2, by, W / 2 + bw / 2, by + bh], 65, fill=(60, 60, 80) if pulsado else (255, 40, 60))
    texto(d, (W / 2, by + bh / 2), "SIGUIENDO" if pulsado else "SEGUIR", 58, BLANCO)
    if 0.5 < p < 0.85:
        q = eo(cl((p - 0.5) / 0.2))
        fx, fy = W / 2 + 300 - 220 * q, by + 420 - 340 * q
        tap = cl((p - 0.68) / 0.06)
        r = 46 - 12 * math.sin(math.pi * tap)
        d.ellipse([fx - r, fy - r, fx + r, fy + r], fill=(255, 255, 255, 210), outline=AMARILLO, width=6)


# ------------------------------------------------------------------ ilustraciones
def il_rayo(frame, p, e, ctx):
    d = ImageDraw.Draw(frame, "RGBA")
    # nubes
    for x, y, r in [(200, 380, 150), (420, 330, 180), (680, 370, 170), (900, 400, 140)]:
        d.ellipse([x - r, y - r * 0.6, x + r, y + r * 0.6], fill=(70, 75, 95, 255))
    if p < 0.04 or 0.1 < p < 0.13:
        d.rectangle([0, 0, W, H], fill=(200, 210, 255, 50))
    if p < 0.45:
        pts = [(560, 470), (500, 640), (590, 650), (520, 830), (610, 840), (540, 1040)]
        d.line(pts, fill=(255, 250, 200, 255), width=18, joint="curve")
        d.line(pts, fill=(255, 255, 255, 255), width=8, joint="curve")
    # ondas de sonido que avanzan despacio
    if p > 0.15:
        for i in range(4):
            r = (p - 0.15) * 900 - i * 120
            if r > 0:
                a = int(200 * cl(1 - r / 900))
                d.arc([540 - r, 1040 - r, 540 + r, 1040 + r], 200, 340, fill=(150, 200, 255, a), width=10)
    # casa
    d.rectangle([150, 1280, 330, 1420], fill=(230, 200, 150))
    d.polygon([(130, 1290), (240, 1190), (350, 1290)], fill=(190, 70, 50))
    d.rectangle([0, 1420, W, H], fill=(30, 40, 30, 255))


def il_carrera(frame, p, e, ctx):
    d = ImageDraw.Draw(frame, "RGBA")
    meta = W - 120
    for i, (lab, col, vel) in enumerate([("LUZ", (255, 230, 90), 1.0), ("SONIDO", (120, 180, 255), 0.06)]):
        y = 760 + i * 330
        d.rounded_rectangle([100, y, meta, y + 120], 60, fill=(255, 255, 255, 40))
        x = 100 + (meta - 100) * (eo(cl(p / 0.15)) if vel == 1 else cl(p * 1.0) * vel * 3)
        d.rounded_rectangle([100, y, max(160, x), y + 120], 60, fill=col)
        texto(d, (140, y - 50), lab, 56, BLANCO, anchor="lm", stroke=5)
    d.line([(meta, 700), (meta, 1250)], fill=(255, 255, 255, 220), width=8)
    texto(d, (W / 2, 1380), "300.000 km/s  vs  343 m/s", 52, AMARILLO, fuente=XBOLD, stroke=5)


def il_lluvia_rio(frame, p, e, ctx):
    d = ImageDraw.Draw(frame, "RGBA")
    d.polygon([(0, 1250), (260, 700), (520, 1250)], fill=(110, 100, 120))
    d.polygon([(300, 1250), (560, 820), (820, 1250)], fill=(90, 85, 105))
    d.polygon([(230, 820), (260, 700), (295, 830)], fill=(240, 240, 255))
    random.seed(2)
    for i in range(60):
        x = random.uniform(0, 800)
        y = (random.uniform(400, 1250) + p * 1500) % 850 + 400
        d.line([(x, y), (x - 6, y + 34)], fill=(160, 200, 255, 200), width=4)
    d.rectangle([0, 1250, W, H], fill=(60, 120, 60))
    rio = [(260, 1250), (420, 1330), (560, 1300), (740, 1380), (860, 1340), (W, 1400)]
    d.line(rio, fill=(60, 140, 255), width=46, joint="curve")
    d.rectangle([880, 1300, W, H], fill=(30, 100, 220))
    for i in range(16):
        q = (p * 1.4 + i / 16) % 1
        seg = q * (len(rio) - 1)
        j = int(seg)
        f = seg - j
        a, b = rio[j], rio[min(j + 1, len(rio) - 1)]
        x, y = a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f
        d.ellipse([x - 9, y - 9, x + 9, y + 9], fill=BLANCO)
    if p > 0.3:
        pildora(d, 860, 1220, "MAR", 46, (30, 100, 220), BLANCO)


def il_evaporacion(frame, p, e, ctx):
    d = ImageDraw.Draw(frame, "RGBA")
    sol(frame, 840, 520, 80)
    d.rectangle([0, 1150, W, H], fill=(25, 95, 210))
    for i in range(7):
        x = 140 + i * 130
        y0 = 1130 - ((p * 900 + i * 130) % 650)
        pts = [(x + 16 * math.sin((y0 + k * 20) / 30), y0 + k * 20) for k in range(8)]
        d.line(pts, fill=(255, 255, 255, 170), width=8)
    random.seed(5)
    n = int(20 + 120 * p)
    for i in range(n):
        x, y = random.uniform(20, W - 20), random.uniform(1180, 1500)
        d.rectangle([x - 6, y - 6, x + 6, y + 6], fill=(255, 255, 255, 230))
    if p > 0.25:
        pildora(d, 330, 820, "el agua se va", 46, (200, 230, 255), (20, 40, 80))
    if p > 0.5:
        pildora(d, W / 2, 1560, "la sal se queda", 52, AMARILLO, (20, 20, 40))


def il_gato(frame, p, e, ctx):
    d = ImageDraw.Draw(frame, "RGBA")
    cx, cy = W / 2, 1000
    vib = math.sin(ctx["t"] * 70) * 4 if p > 0.15 else 0
    col = (240, 150, 60)
    d.ellipse([cx - 260 + vib, cy + 40, cx + 260 + vib, cy + 420], fill=col)
    d.ellipse([cx - 200, cy - 280, cx + 200, cy + 90], fill=col)
    d.polygon([(cx - 190, cy - 160), (cx - 160, cy - 380), (cx - 50, cy - 260)], fill=col)
    d.polygon([(cx + 190, cy - 160), (cx + 160, cy - 380), (cx + 50, cy - 260)], fill=col)
    d.polygon([(cx - 160, cy - 200), (cx - 145, cy - 320), (cx - 80, cy - 250)], fill=(255, 190, 190))
    d.polygon([(cx + 160, cy - 200), (cx + 145, cy - 320), (cx + 80, cy - 250)], fill=(255, 190, 190))
    for s in (-1, 1):
        d.arc([cx + s * 80 - 45, cy - 140, cx + s * 80 + 45, cy - 80], 200, 340, fill=(40, 30, 30), width=10)
    d.polygon([(cx - 18, cy - 40), (cx + 18, cy - 40), (cx, cy - 18)], fill=(255, 120, 140))
    for s in (-1, 1):
        for k in (-1, 0, 1):
            d.line([(cx + s * 60, cy - 20 + k * 18), (cx + s * 230, cy - 40 + k * 34)], fill=(60, 40, 30), width=4)
    if p > 0.15:
        for i in range(3):
            r = 60 + ((ctx["t"] * 220 + i * 70) % 210)
            a = int(220 * (1 - (r - 60) / 210))
            d.arc([cx - r, cy + 110 - r, cx + r, cy + 110 + r], 20, 160, fill=(255, 255, 255, a), width=8)
        texto(d, (W / 2 + 330, 760), "rrrr", 60, BLANCO, fuente=BLACK, stroke=5)


ILUS = {"rayo": il_rayo, "carrera": il_carrera, "lluvia_rio": il_lluvia_rio,
        "evaporacion": il_evaporacion, "gato": il_gato}
ESC = {"gancho": esc_gancho, "anim": esc_anim, "dato": esc_dato, "quiz": esc_quiz,
       "respuesta": esc_respuesta, "cta": esc_cta}


def main(ruta):
    g = json.loads(Path(ruta).read_text(encoding="utf-8"))
    segs, pcms, t = [], [], 0.0
    for e in g["escenas"]:
        mp3, pal = asyncio.run(gs._tts(e["voz"], g.get("voz", "es-ES-AlvaroNeural"), g.get("velocidad", "+10%"), "+0Hz"))
        pcm = gs.mp3_a_pcm(mp3)
        nz = np.nonzero(np.abs(pcm) > 0.01)[0]
        pcm = pcm[: nz[-1] + int(0.05 * SR)] if len(nz) else pcm
        dur = len(pcm) / SR + 0.25 + e.get("pausa", 0)
        segs.append({**e, "ini": t, "fin": t + dur, "pal": [(t + a, t + b, w) for a, b, w in pal]})
        pcms.append(np.concatenate([pcm, np.zeros(int(dur * SR) - len(pcm), np.float32)]))
        t += dur
        print(f"  {e['tipo']}: {dur:.1f}s")
    total = t + 0.4
    voz = np.concatenate(pcms + [np.zeros(int(0.4 * SR), np.float32)])
    voz = voz / (np.abs(voz).max() + 1e-6) * 0.92
    sfx = np.zeros_like(voz)

    def poner(snd, seg, gain=1.0):
        i0 = max(0, int(seg * SR))
        s = snd[: max(0, len(sfx) - i0)]
        sfx[i0:i0 + len(s)] += s * gain

    tic = gs.pop()
    for s in segs[1:]:
        poner(gs.whoosh(), s["ini"] - 0.15, 0.6)
    for s in segs:
        if s["tipo"] in ("respuesta", "dato"):
            poner(tic, s["ini"] + 0.05, 1.3)
        if s["tipo"] == "cta":
            poner(tic, s["ini"] + 0.7 * (s["fin"] - s["ini"]), 1.3)
        if s.get("pausa"):
            for i in range(3):
                poner(tic, s["fin"] - s["pausa"] + i * s["pausa"] / 3, 1.6)
        if s.get("ilustracion") == "rayo":
            n = int(1.2 * SR)
            rng = np.random.default_rng(3)
            trueno = rng.standard_normal(n) * np.exp(-np.arange(n) / SR * 2.5)
            trueno = np.convolve(trueno, np.ones(60) / 60, mode="same")
            poner(trueno * 0.9, s["ini"] + 0.45 * (s["fin"] - s["ini"]), 1.0)
    mezclado = np.clip(voz + sfx + gs.musica(len(voz) / SR + 0.1)[: len(voz)], -1, 1)
    wav = SALIDA / f"{g['id']}.wav"
    with wave.open(str(wav), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes((mezclado * 32767).astype(np.int16).tobytes())

    mp4 = SALIDA / f"{g['id']}.mp4"
    ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                           "-r", str(FPS), "-i", "pipe:0", "-i", str(wav), "-c:v", "libx264", "-preset", "medium",
                           "-crf", "19", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-shortest",
                           "-movflags", "+faststart", str(mp4)], stdin=subprocess.PIPE)
    ctx = {"quiz": next(s for s in segs if s["tipo"] == "quiz")}
    for fi in range(int(total * FPS)):
        tt = fi / FPS
        s = next((x for x in segs if x["ini"] <= tt < x["fin"]), segs[-1])
        p = min(1.0, (tt - s["ini"]) / (s["fin"] - s["ini"]))
        ctx["seg"], ctx["t"] = s, tt
        frame = Image.new("RGBA", (W, H), (0, 0, 0, 255))
        ESC[s["tipo"]](frame, p, s, ctx)
        cabecera(frame, tt / total)
        subtitulo(frame, s["pal"], tt)
        ff.stdin.write(frame.convert("RGB").tobytes())
    ff.stdin.close()
    ff.wait()
    wav.unlink()
    print("Listo:", mp4)


if __name__ == "__main__":
    os.environ.setdefault("SSL_CERT_FILE", "/root/.ccr/ca-bundle.crt")
    main(sys.argv[1])
