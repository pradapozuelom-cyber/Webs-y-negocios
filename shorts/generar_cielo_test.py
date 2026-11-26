#!/usr/bin/env python3
"""Short tipo concurso: "¿Por qué el cielo es azul? TEST de 3 preguntas".
Gancho fuerte, preguntas A/B con cuenta atrás, revelación con confeti/destello/✗ roja,
animaciones explicativas (prisma, dispersión, Marte) y pantalla final de nota.

Uso:
    python3 shorts/generar_cielo_test.py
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
from generar_cielo import (AMARILLO, BLANCO, BLACK, XBOLD, F, cabecera, cl, degradado, eb, eo,  # noqa: E402
                           esc_dispersion, esc_marte, esc_prisma, mezcla, pildora, sol, subtitulo, texto)

W, H, FPS, SR = 1080, 1920, 30, gs.SR
SALIDA = Path(__file__).parent / "salida"
VERDE = (40, 200, 110)
ROJO = (235, 60, 70)
VIOLETA = (170, 110, 255)

PREGUNTAS = {
    1: {"q": ["¿De qué color es", "la luz del sol?"], "ops": ["Amarilla", "Blanca: lleva todos los colores"], "ok": 1},
    2: {"q": ["Entonces, ¿por qué", "NO lo vemos violeta?"], "ops": ["El sol da menos violeta y lo vemos peor", "El violeta se escapa al espacio"], "ok": 0},
    3: {"q": ["¿De qué color son los", "atardeceres en Marte?"], "ops": ["Rojos, como el planeta", "Azules"], "ok": 1},
}

ESCENAS = [
    {"tipo": "gancho", "voz": "El cielo debería ser violeta. Pero lo ves azul. ¿Por qué? Test de tres preguntas: cuenta tus aciertos."},
    {"tipo": "quiz", "n": 1, "pausa": 3.0, "voz": "Pregunta uno: ¿de qué color es la luz del sol? ¿Amarilla, o blanca? Tres segundos."},
    {"tipo": "reveal", "n": 1, "voz": "¡Blanca! Parece amarilla, pero lleva todos los colores mezclados."},
    {"tipo": "prisma", "voz": "Si la pasas por un prisma, se abre en un arcoíris."},
    {"tipo": "dispersion", "voz": "Al chocar con el aire, los azules y los violetas rebotan muchísimo más que el rojo, y llenan todo el cielo."},
    {"tipo": "quiz", "n": 2, "pausa": 3.0, "voz": "Pregunta dos: si el violeta rebota todavía más, ¿por qué no vemos el cielo violeta?"},
    {"tipo": "reveal", "n": 2, "extra": "Tus ojos ven mucho mejor el azul",
     "voz": "¡La A! El sol da menos violeta, parte se queda arriba en la atmósfera, y nuestros ojos son mucho más sensibles al azul."},
    {"tipo": "quiz", "n": 3, "pausa": 3.0, "voz": "Pregunta tres, la difícil: ¿de qué color son los atardeceres en Marte?"},
    {"tipo": "reveal", "n": 3, "voz": "¡Azules! El polvo de Marte tiñe el cielo de rojizo de día,"},
    {"tipo": "marte", "voz": "pero al atardecer, alrededor del sol, el cielo se vuelve azul."},
    {"tipo": "nota", "voz": "¿Cuántas acertaste? Comenta tu nota de cero a tres, y sígueme para el próximo test."},
]


# ------------------------------------------------------------------ piezas
def hud(frame, n, total=3):
    d = ImageDraw.Draw(frame, "RGBA")
    pildora(d, W / 2, 262, f"PREGUNTA {n}/{total}", 40, (10, 14, 40, 220), AMARILLO)
    for i in range(total):
        x = W / 2 - 50 + i * 50
        d.ellipse([x - 12, 318, x + 12, 342], fill=AMARILLO if i < n else (255, 255, 255, 90))


def confeti(frame, q, semilla):
    if q <= 0 or q >= 1:
        return
    rnd = random.Random(semilla)
    d = ImageDraw.Draw(frame, "RGBA")
    cols = [AMARILLO, VERDE, (60, 160, 255), (255, 90, 160), BLANCO, (255, 140, 0)]
    for _ in range(110):
        x0 = rnd.uniform(200, W - 200)
        vx, vy = rnd.uniform(-900, 900), rnd.uniform(-1500, -600)
        t = q * 1.6
        x, y = x0 + vx * t, 700 + vy * t + 1600 * t * t
        if y > H:
            continue
        a = int(255 * (1 - q))
        s = rnd.uniform(10, 20)
        ang = rnd.uniform(0, 6.28) + t * 8
        pts = [(x + s * math.cos(ang + k * 1.57), y + s * 0.6 * math.sin(ang + k * 1.57)) for k in range(4)]
        d.polygon(pts, fill=rnd.choice(cols) + (a,))


def opciones(d, n, estado, p):
    """estado: 'pregunta' o 'revelado'."""
    P = PREGUNTAS[n]
    for i, txt in enumerate(P["ops"]):
        y = 880 + i * 250
        ok = i == P["ok"]
        dx = 0
        if estado == "pregunta":
            k = eb(cl((p - 0.08 - i * 0.06) / 0.2))
            dx = (1 - k) * (W if i % 2 == 0 else -W)
            bg, fg, borde, circ = (255, 255, 255, 240), (20, 20, 40), AMARILLO, AMARILLO
        elif ok:
            bg, fg, borde, circ = VERDE + (255,), (8, 30, 14), BLANCO, BLANCO
        else:
            if p < 0.25:
                dx = math.sin(p * 120) * 18 * (1 - p / 0.25)
            bg, fg, borde, circ = ROJO + (200,), (255, 235, 235), (120, 20, 30), (255, 200, 200)
        x0, x1 = 70 + dx, W - 70 + dx
        d.rounded_rectangle([x0, y, x1, y + 210], 44, fill=bg, outline=borde, width=7)
        d.ellipse([x0 + 30, y + 50, x0 + 140, y + 160], fill=circ)
        d.text((x0 + 85, y + 105), "AB"[i], font=F(BLACK, 66), fill=(20, 20, 40), anchor="mm")
        f = F(XBOLD, 46)
        lineas, cur = [], ""
        for w in txt.split():
            if d.textlength((cur + " " + w).strip(), font=f) < W - 520:
                cur = (cur + " " + w).strip()
            else:
                lineas.append(cur)
                cur = w
        lineas.append(cur)
        if len(lineas) > 2:
            f = F(XBOLD, 38)
        for j, ln in enumerate(lineas):
            d.text((x0 + 170, y + 105 + (j - (len(lineas) - 1) / 2) * (f.size + 10)), ln, font=f, fill=fg, anchor="lm")
        if estado == "revelado":
            k = eb(cl(p / 0.18))
            r = 52 * k
            cx, cy = x1 - 85, y + 105
            d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=BLANCO)
            if k > 0.4:
                if ok:
                    d.line([(cx - 24, cy + 2), (cx - 6, cy + 22), (cx + 28, cy - 20)], fill=VERDE, width=13)
                else:
                    d.line([(cx - 20, cy - 20), (cx + 20, cy + 20)], fill=ROJO, width=13)
                    d.line([(cx - 20, cy + 20), (cx + 20, cy - 20)], fill=ROJO, width=13)


def fondo_quiz(frame, n):
    tonos = {1: ((40, 10, 80), (120, 40, 170)), 2: ((20, 10, 70), (90, 40, 190)), 3: ((70, 20, 30), (170, 70, 60))}
    frame.alpha_composite(degradado(*tonos[n]))


# ------------------------------------------------------------------ escenas
def esc_gancho(frame, p, s, ctx):
    k = eo(cl((p - 0.3) / 0.15))
    top = mezcla((70, 20, 140), (30, 110, 230), k)
    bot = mezcla((170, 110, 255), (160, 215, 255), k)
    frame.alpha_composite(degradado(top, bot))
    sol(frame, 830, 430)
    d = ImageDraw.Draw(frame, "RGBA")
    k1 = eb(cl(p / 0.12))
    texto(d, (W / 2, 640), "EL CIELO", int(110 * max(k1, 0.05)), BLANCO, stroke=8)
    texto(d, (W / 2, 760), "DEBERÍA SER", int(90 * max(k1, 0.05)), BLANCO, stroke=7)
    k2 = eb(cl((p - 0.08) / 0.15))
    texto(d, (W / 2, 930), "VIOLETA", int(200 * max(k2, 0.05)), VIOLETA, stroke=12)
    if p > 0.3:
        q = eo(cl((p - 0.3) / 0.08))
        d.line([(110, 950), (110 + (W - 220) * q, 900)], fill=ROJO, width=22)
    if p > 0.4:
        k3 = eb(cl((p - 0.4) / 0.15))
        texto(d, (W / 2, 1120), "…pero es AZUL", int(96 * max(k3, 0.05)), AMARILLO, stroke=9)
    if p > 0.6:
        k4 = eb(cl((p - 0.6) / 0.15))
        img = Image.new("RGBA", (W, 220), (0, 0, 0, 0))
        di = ImageDraw.Draw(img)
        di.rounded_rectangle([170, 20, W - 170, 200], 50, fill=(10, 14, 40, 235), outline=AMARILLO, width=6)
        di.text((W / 2, 80), "TEST · 3 PREGUNTAS", font=F(BLACK, 52), fill=AMARILLO, anchor="mm")
        di.text((W / 2, 148), "cuenta tus aciertos", font=F(XBOLD, 40), fill=BLANCO, anchor="mm")
        img = img.rotate(-3 * k4, resample=3).resize((W, max(1, int(220 * max(k4, 0.05)))))
        frame.alpha_composite(img, (0, 1300))


def esc_quiz(frame, p, s, ctx):
    n = s["n"]
    fondo_quiz(frame, n)
    hud(frame, n)
    d = ImageDraw.Draw(frame, "RGBA")
    for i, ln in enumerate(PREGUNTAS[n]["q"]):
        k = eb(cl((p - i * 0.05) / 0.15))
        base = 80
        while d.textlength(ln, font=F(BLACK, base)) > W - 100:
            base -= 4
        texto(d, (W / 2, 520 + i * 110), ln, int(base * max(k, 0.05)), BLANCO, stroke=7)
    opciones(d, n, "pregunta", p)
    pausa = s["pausa"] / (s["fin"] - s["ini"])
    ini = 1 - pausa
    if p > ini:
        q = (p - ini) / pausa
        num = 3 - int(q * 3)
        sub = (q * 3) % 1
        cx, cy = W / 2, 1460
        pulso = 1 + 0.12 * (1 - eo(sub * 2))
        r = 110 * pulso
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(10, 10, 30, 235))
        d.arc([cx - r, cy - r, cx + r, cy + r], -90, -90 + 360 * (1 - sub), fill=AMARILLO, width=14)
        texto(d, (cx, cy), str(max(num, 1)), int(130 * pulso), BLANCO)
        # borde de pantalla que late en rojo en el último segundo
        if num == 1:
            a = int(120 * (1 - sub))
            d.rectangle([0, 0, W, H], outline=ROJO + (a,), width=30)


def esc_reveal(frame, p, s, ctx):
    n = s["n"]
    fondo_quiz(frame, n)
    hud(frame, n)
    d = ImageDraw.Draw(frame, "RGBA")
    if p < 0.1:
        d.rectangle([0, 0, W, H], fill=VERDE + (int(140 * (1 - p / 0.1)),))
    texto(d, (W / 2, 560), "¡CORRECTO!" if p > 0.02 else "", int(110 * max(eb(cl(p / 0.15)), 0.05)), AMARILLO, stroke=8)
    opciones(d, n, "revelado", p)
    if s.get("extra") and p > 0.3:
        k = eo(cl((p - 0.3) / 0.2))
        texto(d, (W / 2, 1450 + 30 * (1 - k)), s["extra"], 50, (255, 255, 255, int(255 * k)), fuente=XBOLD, stroke=5)
    confeti(frame, cl(p / 0.55), n * 17)


def esc_prisma2(frame, p, s, ctx):
    esc_prisma(frame, p, ctx)


def esc_dispersion2(frame, p, s, ctx):
    esc_dispersion(frame, p, ctx)


def esc_marte2(frame, p, s, ctx):
    esc_marte(frame, p, ctx)


def esc_nota(frame, p, s, ctx):
    frame.alpha_composite(degradado((10, 20, 50), (30, 80, 170)))
    d = ImageDraw.Draw(frame, "RGBA")
    k = eb(cl(p / 0.15))
    texto(d, (W / 2, 440), "¿CUÁNTAS", int(110 * max(k, 0.05)), BLANCO, stroke=8)
    texto(d, (W / 2, 560), "ACERTASTE?", int(110 * max(k, 0.05)), AMARILLO, stroke=8)
    notas = [("0/3", "¡a repasar!", (120, 120, 140)), ("1/3", "bien", (60, 160, 255)),
             ("2/3", "¡muy bien!", (255, 140, 0)), ("3/3", "¡GENIO!", VERDE)]
    for i, (nota, lab, col) in enumerate(notas):
        kk = eb(cl((p - 0.08 - i * 0.06) / 0.18))
        cx = 175 + i * 243
        cy = 820
        w = 105 * kk
        d.rounded_rectangle([cx - w, cy - 120 * kk, cx + w, cy + 120 * kk], 30, fill=col)
        texto(d, (cx, cy - 20), nota, int(64 * max(kk, 0.05)), BLANCO, stroke=4)
        texto(d, (cx, cy + 60), lab, int(30 * max(kk, 0.05)), BLANCO, fuente=XBOLD)
    texto(d, (W / 2, 1030), "Coméntalo abajo", 58, BLANCO, fuente=XBOLD, stroke=5)
    # corazón que late + botón seguir que se pulsa
    pulsado = p > 0.72
    bw, bh, by = 560, 130, 1200
    d.rounded_rectangle([W / 2 - bw / 2, by, W / 2 + bw / 2, by + bh], 65, fill=(60, 60, 80) if pulsado else (255, 40, 60))
    texto(d, (W / 2, by + bh / 2), "SIGUIENDO" if pulsado else "SEGUIR", 58, BLANCO)
    if 0.5 < p < 0.88:
        q = eo(cl((p - 0.5) / 0.2))
        fx, fy = W / 2 + 300 - 220 * q, by + 420 - 340 * q
        tap = cl((p - 0.7) / 0.06)
        r = 46 - 12 * math.sin(math.pi * tap)
        d.ellipse([fx - r, fy - r, fx + r, fy + r], fill=(255, 255, 255, 210), outline=AMARILLO, width=6)
    if pulsado:
        confeti(frame, cl((p - 0.72) / 0.28), 99)


ESC = {"gancho": esc_gancho, "quiz": esc_quiz, "reveal": esc_reveal, "prisma": esc_prisma2,
       "dispersion": esc_dispersion2, "marte": esc_marte2, "nota": esc_nota}


def campana():
    n = int(0.7 * SR)
    t = np.arange(n) / SR
    env = np.exp(-t * 5)
    s = (np.sin(2 * np.pi * 988 * t) + np.sin(2 * np.pi * 1319 * t) * np.clip((t - 0.09) * 50, 0, 1))
    return s * env * 0.3


def main():
    segs, pcms, t = [], [], 0.0
    for e in ESCENAS:
        mp3, pal = asyncio.run(gs._tts(e["voz"], "es-ES-AlvaroNeural", "+14%", "+0Hz"))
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

    def poner(snd, seg, g=1.0):
        i0 = max(0, int(seg * SR))
        x = snd[: max(0, len(sfx) - i0)]
        sfx[i0:i0 + len(x)] += x * g

    tic, ding = gs.pop(), campana()
    for s in segs[1:]:
        poner(gs.whoosh(), s["ini"] - 0.15, 0.6)
    for s in segs:
        if s.get("pausa"):
            for i in range(3):
                poner(tic, s["fin"] - s["pausa"] + i * s["pausa"] / 3, 1.7)
        if s["tipo"] == "reveal":
            poner(ding, s["ini"], 1.0)
        if s["tipo"] == "nota":
            poner(ding, s["ini"] + 0.72 * (s["fin"] - s["ini"]), 0.8)
    mezclado = np.clip(voz + sfx + gs.musica(len(voz) / SR + 0.1)[: len(voz)], -1, 1)
    wav = SALIDA / "cielo_test.wav"
    with wave.open(str(wav), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes((mezclado * 32767).astype(np.int16).tobytes())

    mp4 = SALIDA / "cielo_test.mp4"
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
        # golpe de zoom al revelar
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
    main()
