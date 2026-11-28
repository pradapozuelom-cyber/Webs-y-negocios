#!/usr/bin/env python3
"""Short tipo TEST (3 preguntas) genérico: reutiliza las escenas de generar_cielo_test
(quiz, revelación con confeti, nota final) y añade ganchos/animaciones por tema.

Uso:
    python3 shorts/generar_test.py shorts/guiones/test_nudillos.json
"""
import asyncio
import json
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
import generar_cielo_test as ct  # noqa: E402
import generar_cielo as gc  # noqa: E402
from generar_cielo import (AMARILLO, BLANCO, BLACK, XBOLD, F, cabecera, cl, degradado, eb, eo,  # noqa: E402
                           pildora, subtitulo, texto)

W, H, FPS, SR = 1080, 1920, 30, gs.SR
SALIDA = Path(__file__).parent / "salida"
PIEL = (240, 190, 160)
HUESO = (245, 238, 220)


def mano(d, cx, cy, s, col):
    d.rounded_rectangle([cx - 90 * s, cy - 40 * s, cx + 90 * s, cy + 140 * s], 50 * s, fill=col)
    for i, h in enumerate([150, 175, 165, 130]):
        x = cx - 75 * s + i * 50 * s
        d.rounded_rectangle([x - 20 * s, cy - h * s, x + 20 * s, cy], 20 * s, fill=col)
    d.rounded_rectangle([cx + 70 * s, cy + 10 * s, cx + 160 * s, cy + 55 * s], 22 * s, fill=col)


def gancho(frame, p, e, ctx):
    frame.alpha_composite(degradado((25, 15, 45), (90, 40, 110)))
    d = ImageDraw.Draw(frame, "RGBA")
    vib = math.sin(ctx["t"] * 40) * 6 if 0.15 < p < 0.3 else 0
    mano(d, W / 2 + vib, 600, 1.4, PIEL)
    if 0.15 < p < 0.4:
        k = cl((p - 0.15) / 0.25)
        texto(d, (W / 2 + 230, 380 - 40 * k), "¡CRAC!", int(90 + 40 * eb(k)), AMARILLO, stroke=8)
    k1 = eb(cl((p - 0.05) / 0.15))
    texto(d, (W / 2, 900), "¿CRUJIRTE LOS", int(96 * max(k1, 0.05)), BLANCO, stroke=8)
    texto(d, (W / 2, 1020), "DEDOS", int(150 * max(k1, 0.05)), AMARILLO, stroke=10)
    texto(d, (W / 2, 1150), "ES MALO?", int(110 * max(k1, 0.05)), BLANCO, stroke=8)
    if p > 0.5:
        k4 = eb(cl((p - 0.5) / 0.15))
        img = Image.new("RGBA", (W, 220), (0, 0, 0, 0))
        di = ImageDraw.Draw(img)
        di.rounded_rectangle([170, 20, W - 170, 200], 50, fill=(10, 14, 40, 235), outline=AMARILLO, width=6)
        di.text((W / 2, 80), "TEST · 3 PREGUNTAS", font=F(BLACK, 52), fill=AMARILLO, anchor="mm")
        di.text((W / 2, 148), "cuenta tus aciertos", font=F(XBOLD, 40), fill=BLANCO, anchor="mm")
        img = img.rotate(-3 * k4, resample=3).resize((W, max(1, int(220 * max(k4, 0.05)))))
        frame.alpha_composite(img, (0, 1290))


def nudillo(frame, p, e, ctx):
    frame.alpha_composite(degradado((10, 20, 45), (25, 50, 95)))
    d = ImageDraw.Draw(frame, "RGBA")
    texto(d, (W / 2, 330), "DENTRO DE TU DEDO", 70, BLANCO, stroke=6)
    sep = 40 * eo(cl((p - 0.15) / 0.3))
    cy = 860
    # cápsula y líquido
    d.ellipse([W / 2 - 260, cy - 190, W / 2 + 260, cy + 190], fill=(120, 190, 255, 70), outline=(170, 215, 255), width=6)
    # huesos
    d.rounded_rectangle([60, cy - 90, W / 2 - 20 - sep, cy + 90], 90, fill=HUESO)
    d.rounded_rectangle([W / 2 + 20 + sep, cy - 90, W - 60, cy + 90], 90, fill=HUESO)
    texto(d, (250, cy), "hueso", 40, (90, 80, 70), fuente=XBOLD)
    texto(d, (W - 250, cy), "hueso", 40, (90, 80, 70), fuente=XBOLD)
    # burbuja
    if p > 0.3:
        kb = eb(cl((p - 0.3) / 0.2))
        r = 55 * kb
        d.ellipse([W / 2 - r, cy - r, W / 2 + r, cy + r], fill=(255, 255, 255, 200), outline=BLANCO, width=4)
        d.ellipse([W / 2 - r * .4, cy - r * .6, W / 2 - r * .05, cy - r * .25], fill=(255, 255, 255, 255))
    if 0.5 < p < 0.8:
        q = (p - 0.5) / 0.3
        for i in range(3):
            rr = 80 + q * 300 + i * 50
            d.ellipse([W / 2 - rr, cy - rr, W / 2 + rr, cy + rr], outline=AMARILLO + (int(220 * (1 - q)),), width=8)
        texto(d, (W / 2, cy - 280), "¡CRAC!", int(110 + 30 * math.sin(q * 3)), AMARILLO, stroke=9)
    pildora(d, W / 2, 1150, "líquido que lubrica", 46, (120, 190, 255), (10, 20, 45))
    if p > 0.35:
        pildora(d, W / 2, 1270, "burbuja de gas", 50, BLANCO, (10, 20, 45))


def unger(frame, p, e, ctx):
    frame.alpha_composite(degradado((15, 35, 30), (30, 90, 70)))
    d = ImageDraw.Draw(frame, "RGBA")
    texto(d, (W / 2, 330), "EL EXPERIMENTO", 76, BLANCO, stroke=6)
    años = int(60 * eo(cl((p - 0.1) / 0.5)))
    texto(d, (W / 2, 480), f"{años} AÑOS", 130, AMARILLO, stroke=10)
    vib = math.sin(ctx["t"] * 40) * 5
    mano(d, 300 + vib, 900, 1.0, PIEL)
    mano(d, 780, 900, 1.0, PIEL)
    pildora(d, 300, 1110, "la crujía", 44, AMARILLO, (20, 20, 40))
    pildora(d, 780, 1110, "no la crujía", 44, BLANCO, (20, 20, 40))
    if p > 0.6:
        k = eb(cl((p - 0.6) / 0.2))
        for cx in (300, 780):
            r = 46 * k
            d.ellipse([cx - r, 700 - r, cx + r, 700 + r], fill=ct.VERDE)
            if k > .4:
                d.line([(cx - 20, 702), (cx - 5, 718), (cx + 24, 684)], fill=BLANCO, width=10)
        texto(d, (W / 2, 1260), "Ninguna tenía artrosis", 60, BLANCO, fuente=XBOLD, stroke=5)
    if p > 0.78:
        pildora(d, W / 2, 1400, "Premio Ig Nobel 2009", 50, AMARILLO, (20, 20, 40))


def gancho_gta(frame, p, e, ctx):
    frame.alpha_composite(GTA_FONDO())
    d = ImageDraw.Draw(frame, "RGBA")
    k1 = eb(cl(p / 0.15))
    texto(d, (W / 2, 520), "¿ERES FAN", int(120 * max(k1, 0.05)), BLANCO, stroke=10)
    texto(d, (W / 2, 650), "DE VERDAD", int(120 * max(k1, 0.05)), BLANCO, stroke=10)
    k2 = eb(cl((p - 0.1) / 0.15))
    texto(d, (W / 2, 820), "DE GTA 6?", int(170 * max(k2, 0.05)), (255, 90, 170), stroke=12)
    if p > 0.45:
        k4 = eb(cl((p - 0.45) / 0.15))
        img = Image.new("RGBA", (W, 220), (0, 0, 0, 0))
        di = ImageDraw.Draw(img)
        di.rounded_rectangle([170, 20, W - 170, 200], 50, fill=(10, 14, 40, 235), outline=AMARILLO, width=6)
        di.text((W / 2, 80), "TEST · 3 PREGUNTAS", font=F(BLACK, 52), fill=AMARILLO, anchor="mm")
        di.text((W / 2, 148), "solo los fans aciertan 3/3", font=F(XBOLD, 38), fill=BLANCO, anchor="mm")
        img = img.rotate(-3 * k4, resample=3).resize((W, max(1, int(220 * max(k4, 0.05)))))
        frame.alpha_composite(img, (0, 980))


def gancho_texto(frame, p, e, ctx):
    a, b = e.get("fondo", [[25, 15, 45], [90, 40, 110]])
    frame.alpha_composite(degradado(tuple(a), tuple(b)))
    d = ImageDraw.Draw(frame, "RGBA")
    salto = abs(math.sin(ctx["t"] * 5)) * 40 if e.get("salta") else 0
    if e.get("icono"):
        k0 = eb(cl(p / 0.15))
        texto(d, (W / 2, 520 - salto), e["icono"], int(200 * max(k0, 0.05)), AMARILLO, stroke=12)
    y = 820
    for i, ln in enumerate(e["lineas"]):
        k = eb(cl((p - 0.05 - i * 0.06) / 0.15))
        grande = i == e.get("destacada", len(e["lineas"]) - 1)
        base = 150 if grande else 100
        while d.textlength(ln, font=F(BLACK, base)) > W - 90:
            base -= 6
        texto(d, (W / 2, y), ln, int(base * max(k, 0.05)), AMARILLO if grande else BLANCO, stroke=10)
        y += 150 if grande else 120
    if p > 0.5:
        k4 = eb(cl((p - 0.5) / 0.15))
        img = Image.new("RGBA", (W, 220), (0, 0, 0, 0))
        di = ImageDraw.Draw(img)
        di.rounded_rectangle([170, 20, W - 170, 200], 50, fill=(10, 14, 40, 235), outline=AMARILLO, width=6)
        di.text((W / 2, 80), "TEST · 3 PREGUNTAS", font=F(BLACK, 52), fill=AMARILLO, anchor="mm")
        di.text((W / 2, 148), e.get("sub", "cuenta tus aciertos"), font=F(XBOLD, 40), fill=BLANCO, anchor="mm")
        img = img.rotate(-3 * k4, resample=3).resize((W, max(1, int(220 * max(k4, 0.05)))))
        frame.alpha_composite(img, (0, int(y + 20)))


def diafragma(frame, p, e, ctx):
    frame.alpha_composite(degradado((10, 20, 45), (35, 25, 70)))
    d = ImageDraw.Draw(frame, "RGBA")
    texto(d, (W / 2, 330), "DENTRO DE TU PECHO", 70, BLANCO, stroke=6)
    t = ctx["t"]
    golpe = max(0, math.sin(t * 2.2)) ** 12
    cy = 860
    for s in (-1, 1):
        d.ellipse([W / 2 + s * 40 - (s < 0) * 300, cy - 330, W / 2 + s * 40 + (s > 0) * 300, cy + 110 + 40 * golpe], fill=(255, 140, 160, 200))
    d.rectangle([W / 2 - 18, cy - 420, W / 2 + 18, cy - 260], fill=(255, 190, 200))
    dy = 150 + 70 * golpe
    d.arc([W / 2 - 380, cy + dy - 120, W / 2 + 380, cy + dy + 160], 180, 360, fill=AMARILLO, width=22)
    pildora(d, W / 2, cy + dy + 110, "diafragma", 46, AMARILLO, (20, 20, 40))
    if golpe > 0.3:
        texto(d, (W / 2 + 320, cy - 380), "¡HIP!", int(110 + 40 * golpe), AMARILLO, stroke=9)
    pildora(d, W / 2, 1420, "se contrae de golpe, sin avisar", 44, BLANCO, (20, 20, 40))


def osborne(frame, p, e, ctx):
    frame.alpha_composite(degradado((15, 35, 30), (30, 90, 70)))
    d = ImageDraw.Draw(frame, "RGBA")
    texto(d, (W / 2, 330), "EL RÉCORD", 80, BLANCO, stroke=6)
    años = int(68 * eo(cl((p - 0.05) / 0.5)))
    texto(d, (W / 2, 560), f"{años} AÑOS", 170, AMARILLO, stroke=12)
    texto(d, (W / 2, 720), "con hipo sin parar", 64, BLANCO, fuente=XBOLD, stroke=5)
    if p > 0.45:
        k = eb(cl((p - 0.45) / 0.2))
        pildora(d, W / 2, 900, "Charles Osborne · 1922 - 1990", int(48 * max(k, .05)), BLANCO, (20, 20, 40))
    if p > 0.65:
        pildora(d, W / 2, 1040, "Récord Guinness", 52, AMARILLO, (20, 20, 40))


_gta = []


def GTA_FONDO():
    if not _gta:
        _gta.append(gs.fondo_atardecer().convert("RGBA"))
    return _gta[0]


ILUS = {"gancho": gancho, "nudillo": nudillo, "unger": unger, "gancho_gta": gancho_gta,
        "gancho_texto": gancho_texto, "diafragma": diafragma, "osborne": osborne}


def main(ruta):
    g = json.loads(Path(ruta).read_text(encoding="utf-8"))
    ct.PREGUNTAS = {int(k): v for k, v in g["preguntas"].items()}
    if g.get("etiqueta"):
        gc.ETIQUETA[0], gc.ETIQUETA[1] = g["etiqueta"][0], tuple(g["etiqueta"][1])
    ESC = {"quiz": ct.esc_quiz, "reveal": ct.esc_reveal, "nota": ct.esc_nota}
    ESC.update(ILUS)
    segs, pcms, t = [], [], 0.0
    for e in g["escenas"]:
        mp3, pal = asyncio.run(gs._tts(e["voz"], g.get("voz", "es-ES-AlvaroNeural"), g.get("velocidad", "+14%"), "+0Hz"))
        pcm = gs.mp3_a_pcm(mp3)
        nz = np.nonzero(np.abs(pcm) > 0.01)[0]
        pcm = pcm[: nz[-1] + int(0.05 * SR)] if len(nz) else pcm
        dur = len(pcm) / SR + 0.2 + e.get("pausa", 0)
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

    tic, ding = gs.pop(), ct.campana()
    crac = np.random.default_rng(5).standard_normal(int(0.08 * SR)) * np.exp(-np.arange(int(0.08 * SR)) / SR * 60) * 0.8
    for s in segs[1:]:
        poner(gs.whoosh(), s["ini"] - 0.15, 0.6)
    for s in segs:
        dur = s["fin"] - s["ini"]
        if s.get("pausa"):
            for i in range(3):
                poner(tic, s["fin"] - s["pausa"] + i * s["pausa"] / 3, 1.7)
        if s["tipo"] == "reveal":
            poner(ding, s["ini"], 1.0)
        if s["tipo"] == "nota":
            poner(ding, s["ini"] + 0.72 * dur, 0.8)
        if s["tipo"] == "gancho":
            poner(crac, s["ini"] + 0.15 * dur, 1.0)
        if s["tipo"] == "nudillo":
            poner(crac, s["ini"] + 0.5 * dur, 1.0)
    mezcla = np.clip(voz + sfx + gs.musica(len(voz) / SR + 0.1)[: len(voz)], -1, 1)
    wav = SALIDA / f"{g['id']}.wav"
    with wave.open(str(wav), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes((mezcla * 32767).astype(np.int16).tobytes())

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
        ctx["seg"], ctx["t"] = s, tt
        frame = Image.new("RGBA", (W, H), (0, 0, 0, 255))
        ESC[s["tipo"]](frame, p, s, ctx)
        cabecera(frame, tt / total)
        subtitulo(frame, s["pal"], tt)
        if s["tipo"] == "reveal" and p < 0.08:
            z = 1 + 0.06 * (1 - p / 0.08)
            bw, bh = int(W * z), int(H * z)
            frame = frame.resize((bw, bh), Image.BILINEAR).crop(((bw - W) // 2, (bh - H) // 2, (bw - W) // 2 + W, (bh - H) // 2 + H))
        ff.stdin.write(frame.convert("RGB").tobytes())
    ff.stdin.close()
    ff.wait()
    wav.unlink()
    print("Listo:", mp4)


if __name__ == "__main__":
    os.environ.setdefault("SSL_CERT_FILE", "/root/.ccr/ca-bundle.crt")
    main(sys.argv[1])
