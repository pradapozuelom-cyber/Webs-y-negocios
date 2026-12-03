#!/usr/bin/env python3
"""Short vertical "¿Qué pasaría si...?" con línea de tiempo: contador gigante de horas,
batería que se vacía, fondo que se oscurece y efecto glitch en las fases extremas.

Uso:
    python3 shorts/generar_timeline.py shorts/guiones/timeline_sueno.json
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
from PIL import Image, ImageChops, ImageDraw

sys.path.insert(0, str(Path(__file__).parent))
import generar_short as gs  # noqa: E402
import generar_cielo as gc  # noqa: E402
from generar_cielo import AMARILLO, BLANCO, BLACK, XBOLD, F, cabecera, cl, degradado, eb, eo, mezcla, pildora, subtitulo, texto  # noqa: E402

W, H, FPS, SR = 1080, 1920, 30, gs.SR
SALIDA = Path(__file__).parent / "salida"
ROJO = (235, 60, 70)
VERDE = (60, 210, 120)


def bateria(d, cx, cy, nivel):
    w, h = 360, 150
    d.rounded_rectangle([cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2], 26, outline=BLANCO, width=8)
    d.rounded_rectangle([cx + w / 2 + 4, cy - 30, cx + w / 2 + 26, cy + 30], 8, fill=BLANCO)
    col = VERDE if nivel > 0.5 else (AMARILLO if nivel > 0.2 else ROJO)
    if nivel > 0.01:
        d.rounded_rectangle([cx - w / 2 + 16, cy - h / 2 + 16, cx - w / 2 + 16 + (w - 32) * nivel, cy + h / 2 - 16], 14, fill=col)
    texto(d, (cx, cy), f"{int(nivel * 100)} %", 56, BLANCO, stroke=6)


def ojo(d, cx, cy, abierto, s=1.0):
    w = 150 * s
    h = 80 * s * max(abierto, 0.04)
    d.ellipse([cx - w, cy - h, cx + w, cy + h], fill=BLANCO)
    if abierto > 0.15:
        r = min(h, 60 * s)
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(40, 30, 60))
        d.ellipse([cx - r * .35 + r * .3, cy - r * .35 - r * .3, cx + r * .35 + r * .3, cy + r * .35 - r * .3], fill=BLANCO)


def glitch(frame, fuerza, t):
    if fuerza <= 0:
        return frame
    r, g, b, a = frame.split()
    dx = int(14 * fuerza * math.sin(t * 37))
    r = ImageChops.offset(r, dx, 0)
    b = ImageChops.offset(b, -dx, 0)
    out = Image.merge("RGBA", (r, g, b, a))
    d = ImageDraw.Draw(out, "RGBA")
    rnd = random.Random(int(t * 12))
    for _ in range(int(3 * fuerza)):
        y = rnd.uniform(200, H - 300)
        d.rectangle([0, y, W, y + rnd.uniform(2, 6)], fill=(255, 255, 255, int(25 * fuerza)))
    return out


def esc_gancho(frame, p, e, ctx):
    frame.alpha_composite(degradado((15, 10, 40), (60, 30, 100)))
    d = ImageDraw.Draw(frame, "RGBA")
    parpadeo = 1 - max(0, math.sin(ctx["t"] * 3)) ** 30
    cierre = 1 - 0.85 * eo(cl((p - 0.4) / 0.5))
    if e.get("gota"):
        k = 1 - 0.7 * eo(cl((p - 0.3) / 0.6))
        r = 150 * k
        cx, cy = W / 2, 600
        d.polygon([(cx, cy - r * 1.9), (cx - r * 0.9, cy - r * 0.2), (cx + r * 0.9, cy - r * 0.2)], fill=(80, 180, 255))
        d.ellipse([cx - r, cy - r * 0.9, cx + r, cy + r * 1.1], fill=(80, 180, 255))
        d.ellipse([cx - r * 0.5, cy - r * 0.5, cx - r * 0.15, cy - r * 0.05], fill=(220, 240, 255))
    else:
        for s in (-1, 1):
            ojo(d, W / 2 + s * 200, 560, parpadeo * cierre)
    for i, ln in enumerate(e["lineas"]):
        k = eb(cl((p - i * 0.07) / 0.18))
        grande = i == e.get("destacada", 1)
        base = 150 if grande else 96
        while d.textlength(ln, font=F(BLACK, base)) > W - 90:
            base -= 6
        texto(d, (W / 2, 860 + i * 140), ln, int(base * max(k, 0.05)), AMARILLO if grande else BLANCO, stroke=10)
    if p > 0.55:
        k = eb(cl((p - 0.55) / 0.15))
        pildora(d, W / 2, 860 + len(e["lineas"]) * 140 + 30, e.get("sub", "mira hasta el final"), int(48 * max(k, 0.05)), ROJO, BLANCO)


def esc_fase(frame, p, e, ctx):
    osc = e.get("oscuridad", 0)
    top = mezcla((25, 40, 90), (10, 5, 15), osc)
    bot = mezcla((60, 90, 170), (40, 10, 25), osc)
    frame.alpha_composite(degradado(top, bot))
    d = ImageDraw.Draw(frame, "RGBA")
    prev, cur = e["_prev_horas"], e["horas"]
    k = eo(cl(p / 0.35))
    h = prev + (cur - prev) * k
    etiqueta = e.get("etiqueta_contador")
    num = f"{h / 24:.0f}" if (etiqueta and "DÍAS" in etiqueta) else f"{h:.0f}"
    texto(d, (W / 2, 300), etiqueta or e.get("_def_contador", "HORAS SIN DORMIR"), 52, (255, 255, 255, 200), fuente=XBOLD, stroke=4)
    pulso = 1 + 0.04 * math.sin(ctx["t"] * 6) * osc
    texto(d, (W / 2, 470), num, int(260 * pulso), AMARILLO if osc < 0.6 else ROJO, stroke=14)
    nivel_prev, nivel = e["_prev_bat"], e["bateria"]
    bateria(d, W / 2, 700, nivel_prev + (nivel - nivel_prev) * k)
    if p > 0.2:
        kk = eb(cl((p - 0.2) / 0.2))
        base = 84
        while d.textlength(e["titulo"].upper(), font=F(BLACK, base)) > W - 90:
            base -= 4
        texto(d, (W / 2, 900), e["titulo"].upper(), int(base * max(kk, 0.05)), BLANCO, stroke=8)
    for i, it in enumerate(e.get("puntos", [])):
        ti = 0.3 + i * 0.15
        if p < ti:
            continue
        kp = eo(cl((p - ti) / 0.12))
        y = 1050 + i * 120
        x0 = 110 + (1 - kp) * 120
        a = int(255 * kp)
        d.rounded_rectangle([x0, y - 46, W - 110, y + 46], 30, fill=(0, 0, 0, int(130 * kp)), outline=(255, 255, 255, int(80 * kp)), width=3)
        fs = 42
        while d.textlength(it, font=F(XBOLD, fs)) > W - x0 - 200:
            fs -= 2
        d.text((x0 + 36, y), "•  " + it, font=F(XBOLD, fs), fill=(255, 255, 255, a), anchor="lm")


def esc_record(frame, p, e, ctx):
    frame.alpha_composite(degradado((30, 5, 15), (80, 10, 30)))
    d = ImageDraw.Draw(frame, "RGBA")
    r = e.get("rec", {"num": 264, "unidad": "HORAS", "sub": "11 días sin dormir", "quien": "Randy Gardner · 17 años · 1964",
                      "nota": "Guinness ya no acepta este récord", "nota2": "por lo peligroso que es"})
    texto(d, (W / 2, 320), "EL RÉCORD", 90, BLANCO, stroke=8)
    k = eo(cl(p / 0.4))
    texto(d, (W / 2, 540), f"{int(r['num'] * k)} {r['unidad']}", 140, ROJO, stroke=12)
    texto(d, (W / 2, 690), r["sub"], 70, BLANCO, fuente=XBOLD, stroke=6)
    if p > 0.35:
        kk = eb(cl((p - 0.35) / 0.2))
        pildora(d, W / 2, 860, r["quien"], int(50 * max(kk, .05)), BLANCO, (30, 5, 15))
    if p > 0.6:
        pildora(d, W / 2, 1000, r["nota"], 46, AMARILLO, (30, 5, 15))
        texto(d, (W / 2, 1120), r["nota2"], 46, BLANCO, fuente=XBOLD, stroke=5)


def esc_cta(frame, p, e, ctx):
    frame.alpha_composite(degradado((10, 20, 50), (30, 80, 170)))
    d = ImageDraw.Draw(frame, "RGBA")
    k = eb(cl(p / 0.2))
    for i, ln in enumerate(e["lineas"]):
        base = 96
        while d.textlength(ln, font=F(BLACK, base)) > W - 90:
            base -= 6
        texto(d, (W / 2, 520 + i * 120), ln, int(base * max(k, 0.05)), AMARILLO if i == len(e["lineas"]) - 1 else BLANCO, stroke=8)
    if e.get("consejo"):
        pildora(d, W / 2, 860, e["consejo"], 50, VERDE, (10, 30, 15))
    pulsado = p > 0.72
    bw, bh, by = 560, 130, 1180
    d.rounded_rectangle([W / 2 - bw / 2, by, W / 2 + bw / 2, by + bh], 65, fill=(60, 60, 80) if pulsado else (255, 40, 60))
    texto(d, (W / 2, by + bh / 2), "SIGUIENDO" if pulsado else "SEGUIR", 58, BLANCO)
    if 0.5 < p < 0.88:
        q = eo(cl((p - 0.5) / 0.2))
        fx, fy = W / 2 + 300 - 220 * q, by + 420 - 340 * q
        tap = cl((p - 0.7) / 0.06)
        r = 46 - 12 * math.sin(math.pi * tap)
        d.ellipse([fx - r, fy - r, fx + r, fy + r], fill=(255, 255, 255, 210), outline=AMARILLO, width=6)


ESC = {"gancho": esc_gancho, "fase": esc_fase, "record": esc_record, "cta": esc_cta}


def main(ruta):
    g = json.loads(Path(ruta).read_text(encoding="utf-8"))
    if g.get("etiqueta"):
        gc.ETIQUETA[0], gc.ETIQUETA[1] = g["etiqueta"][0], tuple(g["etiqueta"][1])
    segs, pcms, t = [], [], 0.0
    ph, pb = 0, 1.0
    for e in g["escenas"]:
        if e["tipo"] == "fase":
            e["_prev_horas"], e["_prev_bat"] = ph, pb
            ph, pb = e["horas"], e["bateria"]
        mp3, pal = asyncio.run(gs._tts(e["voz"], g.get("voz", "es-ES-AlvaroNeural"), g.get("velocidad", "+12%"), "+0Hz"))
        pcm = gs.mp3_a_pcm(mp3)
        nz = np.nonzero(np.abs(pcm) > 0.01)[0]
        pcm = pcm[: nz[-1] + int(0.05 * SR)] if len(nz) else pcm
        dur = len(pcm) / SR + 0.3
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
        x = snd[: max(0, len(sfx) - i0)]
        sfx[i0:i0 + len(x)] += x * gain

    n = int(0.12 * SR)
    tt_ = np.arange(n) / SR
    latido = np.sin(2 * np.pi * 55 * tt_) * np.exp(-tt_ * 25) * 0.8
    for s in segs[1:]:
        poner(gs.whoosh(), s["ini"] - 0.15, 0.6)
    for s in segs:
        if s["tipo"] in ("fase", "record"):
            osc = s.get("oscuridad", 1)
            per = max(0.45, 1.0 - 0.5 * osc)
            k = s["ini"]
            while k < s["fin"]:
                poner(latido, k, 0.6 + 0.6 * osc)
                poner(latido, k + 0.18, 0.4 + 0.4 * osc)
                k += per
    mus = gs.musica(len(voz) / SR + 0.1)[: len(voz)] * 0.7
    mezcla_ = np.clip(voz + sfx + mus, -1, 1)
    wav = SALIDA / f"{g['id']}.wav"
    with wave.open(str(wav), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes((mezcla_ * 32767).astype(np.int16).tobytes())

    mp4 = SALIDA / f"{g['id']}.mp4"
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
        frame = glitch(frame, s.get("glitch", 0) * (0.5 + 0.5 * math.sin(tt * 3)) if s.get("glitch") else 0, tt)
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
