#!/usr/bin/env python3
"""Vídeo largo horizontal (1920x1080) para YouTube: portada, capítulos, datos grandes,
listas y cierre, con voz, subtítulos, música y fondo retro de Vice City.

Uso:
    python3 shorts/generar_largo.py shorts/guiones/largo_gta6.json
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
from PIL import Image, ImageDraw, ImageFilter, ImageFont

sys.path.insert(0, str(Path(__file__).parent))
import generar_short as gs  # noqa: E402

W, H, FPS, SR = 1920, 1080, 30, gs.SR
SALIDA = Path(__file__).parent / "salida"
BLACK = "/usr/share/fonts/opentype/inter/Inter-Black.otf"
XBOLD = "/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf"
SEMI = "/usr/share/fonts/opentype/inter/Inter-SemiBold.otf"
ROSA = (255, 90, 170)
AMARILLO = (255, 214, 10)
BLANCO = (255, 255, 255)
CIAN = (90, 220, 255)
_f = {}


def F(p, s):
    s = max(8, int(s))
    if (p, s) not in _f:
        _f[(p, s)] = ImageFont.truetype(p, s)
    return _f[(p, s)]


def cl(x):
    return max(0.0, min(1.0, x))


eo, eb = gs.ease_out, gs.ease_out_back


def fondo():
    y = np.linspace(0, 1, H)[:, None, None]
    paradas = [(0.0, (12, 6, 36)), (0.4, (70, 16, 100)), (0.62, (230, 60, 120)), (0.70, (255, 150, 80)),
               (0.701, (26, 8, 46)), (1.0, (8, 4, 22))]
    img = np.zeros((H, W, 3))
    for (p0, c0), (p1, c1) in zip(paradas, paradas[1:]):
        m = ((y >= p0) & (y <= p1))[:, 0, 0]
        k = (y - p0) / max(p1 - p0, 1e-6)
        col = np.array(c0) * (1 - k) + np.array(c1) * k
        img[m] = np.broadcast_to(col, (H, W, 3))[m]
    im = Image.fromarray(img.astype(np.uint8), "RGB").convert("RGBA")
    hz = int(H * 0.70)
    sol = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ds = ImageDraw.Draw(sol)
    r, scx, scy = 300, W // 2, hz - 30
    for i in range(2 * r):
        yy = scy - r + i
        if yy > hz:
            break
        k = i / (2 * r)
        dx = math.sqrt(max(0, r * r - (yy - scy) ** 2))
        if not (k > 0.5 and int((yy - scy) / 20) % 2 == 1):
            ds.line([(scx - dx, yy), (scx + dx, yy)], fill=(255, int(230 - 150 * k), int(90 - 20 * k), 255))
    im.alpha_composite(sol.filter(ImageFilter.GaussianBlur(60)))
    im.alpha_composite(sol)
    d = ImageDraw.Draw(im)
    for i in range(-20, 21):
        d.line([(W / 2 + i * 50, hz), (W / 2 + i * 300, H)], fill=(255, 60, 170, 150), width=3)
    yy, paso = hz, 8
    while yy < H:
        d.line([(0, yy), (W, yy)], fill=(255, 60, 170, 150), width=3)
        paso *= 1.35
        yy += paso
    sombra = (10, 4, 24, 255)
    gs.palmera(d, 90, hz + 20, 620, 1, sombra)
    gs.palmera(d, 230, hz + 20, 460, 1, sombra)
    gs.palmera(d, W - 100, hz + 20, 580, -1, sombra)
    gs.palmera(d, W - 250, hz + 20, 420, -1, sombra)
    velo = Image.new("RGBA", (W, H), (8, 4, 24, 140))
    im.alpha_composite(velo)
    return im


def texto(d, xy, t, size, fill, fuente=BLACK, anchor="mm", stroke=0):
    d.text(xy, t, font=F(fuente, size), fill=fill, anchor=anchor, stroke_width=stroke, stroke_fill=(0, 0, 0))


def pildora(d, cx, cy, t, size, bg, fg, pad=30):
    f = F(BLACK, size)
    tw = d.textlength(t, font=f)
    d.rounded_rectangle([cx - tw / 2 - pad, cy - size * .75, cx + tw / 2 + pad, cy + size * .75], size, fill=bg)
    d.text((cx, cy), t, font=f, fill=fg, anchor="mm")


def ajusta(d, t, size, ancho, fuente=BLACK):
    while d.textlength(t, font=F(fuente, size)) > ancho and size > 20:
        size -= 4
    return size


def cabecera(frame, prog, capitulo):
    d = ImageDraw.Draw(frame, "RGBA")
    d.rounded_rectangle([50, 40, 470, 110], 35, fill=(10, 14, 40, 210), outline=AMARILLO, width=3)
    gs.rayo(d, 68, 50, 50, AMARILLO)
    d.text((128, 56), "LO ÚLTIMO Y YA", font=F(BLACK, 34), fill=BLANCO)
    pildora(d, W - 140, 75, "GTA 6", 32, ROSA, (20, 10, 30))
    if capitulo:
        d.text((W - 260, 75), capitulo, font=F(XBOLD, 26), fill=(255, 255, 255, 200), anchor="rm")
    d.rectangle([0, H - 8, W, H], fill=(255, 255, 255, 40))
    d.rectangle([0, H - 8, W * prog, H], fill=ROSA)


def subtitulo(frame, palabras, t):
    if not palabras:
        return
    act = None
    for i, (a, b, _) in enumerate(palabras):
        if a <= t:
            act = i
    if act is None or t > palabras[-1][1] + 0.4:
        return
    ini = (act // 6) * 6
    if len(palabras) - ini <= 2 and ini >= 6:
        ini -= 6
    grupo = palabras[ini:ini + 6]
    d = ImageDraw.Draw(frame, "RGBA")
    f = F(XBOLD, 44)
    txts = [g[2] for g in grupo]
    anchos = [d.textlength(x, font=f) for x in txts]
    total = sum(anchos) + 14 * (len(txts) - 1)
    x = W / 2 - total / 2
    y = H - 92
    d.rounded_rectangle([x - 28, y - 36, x + total + 28, y + 36], 36, fill=(0, 0, 0, 170))
    for j, tx in enumerate(txts):
        d.text((x, y), tx, font=f, fill=AMARILLO if ini + j == act else BLANCO, anchor="lm")
        x += anchos[j] + 14


# ------------------------------------------------------------------ escenas
def esc_portada(frame, p, e, ctx):
    d = ImageDraw.Draw(frame, "RGBA")
    for i, ln in enumerate(e["lineas"]):
        k = eb(cl((p - i * 0.06) / 0.2))
        grande = i == e.get("destacada", 1)
        size = ajusta(d, ln, 190 if grande else 110, W - 200)
        texto(d, (W / 2, 330 + i * 170), ln, int(size * max(k, 0.05)), ROSA if grande else BLANCO, stroke=10)
    if e.get("sub") and p > 0.35:
        k = eo(cl((p - 0.35) / 0.2))
        pildora(d, W / 2, 330 + len(e["lineas"]) * 170 + 30 + (1 - k) * 30, e["sub"], 44, AMARILLO, (20, 10, 30))


def esc_capitulo(frame, p, e, ctx):
    d = ImageDraw.Draw(frame, "RGBA")
    k = eo(cl(p / 0.25))
    x = -800 + (W / 2 + 800) * k
    texto(d, (x, 420), f"CAPÍTULO {e['n']}", 70, ROSA, stroke=6)
    size = ajusta(d, e["titulo"], 140, W - 200)
    texto(d, (W - x, 560), e["titulo"], size, BLANCO, stroke=10)
    if e.get("sub"):
        texto(d, (W / 2, 700), e["sub"], 46, (255, 255, 255, int(255 * eo(cl((p - 0.3) / 0.2)))), fuente=XBOLD, stroke=4)


def esc_dato(frame, p, e, ctx):
    d = ImageDraw.Draw(frame, "RGBA")
    texto(d, (W / 2, 260), e["antes"], ajusta(d, e["antes"], 64, W - 200, XBOLD), BLANCO, fuente=XBOLD, stroke=5)
    k = eo(cl(p / 0.45))
    num = e["numero"]
    if isinstance(num, (int, float)):
        dec = e.get("decimales", 0)
        v = num * k
        s = f"{v:,.{dec}f}".replace(",", "X").replace(".", ",").replace("X", ".")
    else:
        s = num
    s = e.get("prefijo", "") + s + e.get("unidad", "")
    kk = eb(cl(p / 0.3))
    size = ajusta(d, s, 260, W - 160)
    texto(d, (W / 2, 500), s, int(size * max(kk, 0.05)), AMARILLO, stroke=14)
    if e.get("despues") and p > 0.3:
        k2 = eo(cl((p - 0.3) / 0.2))
        texto(d, (W / 2, 720 + 30 * (1 - k2)), e["despues"], ajusta(d, e["despues"], 60, W - 200, XBOLD), (255, 255, 255, int(255 * k2)), fuente=XBOLD, stroke=5)
    if e.get("fuente") and p > 0.4:
        texto(d, (W / 2, 830), "Fuente: " + e["fuente"], 32, (255, 255, 255, 190), fuente=SEMI, stroke=3)


def esc_lista(frame, p, e, ctx):
    d = ImageDraw.Draw(frame, "RGBA")
    texto(d, (W / 2, 220), e["titulo"], ajusta(d, e["titulo"], 90, W - 200), BLANCO, stroke=8)
    items = e["items"]
    n = len(items)
    alto = min(130, 620 / max(n, 1))
    for i, it in enumerate(items):
        ti = 0.05 + i * (0.75 / n)
        if p < ti:
            continue
        k = eo(cl((p - ti) / 0.12))
        y = 340 + i * alto
        x0 = 260 - 120 * (1 - k)
        a = int(255 * k)
        d.rounded_rectangle([x0, y - alto * 0.38, W - 260, y + alto * 0.38], 28, fill=(10, 14, 40, int(200 * k)), outline=ROSA + (a,), width=3)
        d.ellipse([x0 + 24, y - 26, x0 + 76, y + 26], fill=AMARILLO + (a,))
        d.text((x0 + 50, y), str(i + 1), font=F(BLACK, 30), fill=(20, 10, 30, a), anchor="mm")
        fs = ajusta(d, it, 44, W - 260 - x0 - 140, XBOLD)
        d.text((x0 + 110, y), it, font=F(XBOLD, fs), fill=(255, 255, 255, a), anchor="lm")


def esc_cierre(frame, p, e, ctx):
    d = ImageDraw.Draw(frame, "RGBA")
    k = eb(cl(p / 0.2))
    texto(d, (W / 2, 330), e.get("titulo", "¿Y TÚ QUÉ NOTA LE DAS?"), int(ajusta(d, e.get("titulo", "¿Y TÚ QUÉ NOTA LE DAS?"), 110, W - 200) * max(k, .05)), BLANCO, stroke=9)
    texto(d, (W / 2, 470), "Coméntalo abajo 👇".replace("👇", ""), 56, AMARILLO, fuente=XBOLD, stroke=5)
    pulsado = p > 0.65
    bw, bh, by = 620, 140, 600
    d.rounded_rectangle([W / 2 - bw / 2, by, W / 2 + bw / 2, by + bh], 70, fill=(70, 70, 90) if pulsado else (230, 30, 40))
    texto(d, (W / 2, by + bh / 2), "SUSCRITO" if pulsado else "SUSCRIBIRSE", 60, BLANCO)
    if 0.45 < p < 0.8:
        q = eo(cl((p - 0.45) / 0.2))
        fx, fy = W / 2 + 420 - 300 * q, by + 380 - 310 * q
        tap = cl((p - 0.63) / 0.06)
        r = 50 - 12 * math.sin(math.pi * tap)
        d.ellipse([fx - r, fy - r, fx + r, fy + r], fill=(255, 255, 255, 210), outline=AMARILLO, width=6)


ESC = {"portada": esc_portada, "capitulo": esc_capitulo, "dato": esc_dato, "lista": esc_lista, "cierre": esc_cierre}


class Particulas:
    def __init__(self, n=18):
        r = random.Random(9)
        self.p = [(r.uniform(0, W), r.uniform(0, H * .7), r.uniform(2, 5), r.uniform(5, 20)) for _ in range(n)]

    def dibuja(self, frame, t):
        d = ImageDraw.Draw(frame, "RGBA")
        for x, y, s, v in self.p:
            yy = (y - t * v) % (H * .7)
            a = int(120 + 100 * math.sin(t * 2 + x))
            d.ellipse([x - s, yy - s, x + s, yy + s], fill=(255, 200, 240, max(0, a)))


def main(ruta):
    g = json.loads(Path(ruta).read_text(encoding="utf-8"))
    segs, pcms, t = [], [], 0.0
    cap = ""
    for e in g["escenas"]:
        if e["tipo"] == "capitulo":
            cap = f"Cap. {e['n']} · {e['titulo']}"
        mp3, pal = asyncio.run(gs._tts(e["voz"], g.get("voz", "es-ES-AlvaroNeural"), g.get("velocidad", "+8%"), "+0Hz"))
        pcm = gs.mp3_a_pcm(mp3)
        nz = np.nonzero(np.abs(pcm) > 0.01)[0]
        pcm = pcm[: nz[-1] + int(0.05 * SR)] if len(nz) else pcm
        dur = len(pcm) / SR + 0.45
        segs.append({**e, "cap": cap if e["tipo"] != "portada" else "", "ini": t, "fin": t + dur, "pal": [(t + a, t + b, w) for a, b, w in pal]})
        pcms.append(np.concatenate([pcm, np.zeros(int(dur * SR) - len(pcm), np.float32)]))
        t += dur
    total = t + 0.6
    print(f"Duración total: {total / 60:.1f} min")
    voz = np.concatenate(pcms + [np.zeros(int(0.6 * SR), np.float32)])
    voz = voz / (np.abs(voz).max() + 1e-6) * 0.92
    sfx = np.zeros_like(voz)
    for s in segs[1:]:
        if s["tipo"] in ("capitulo", "dato"):
            i0 = max(0, int((s["ini"] - 0.15) * SR))
            w = gs.whoosh()[: len(sfx) - i0]
            sfx[i0:i0 + len(w)] += w * 0.6
    mus = gs.musica(len(voz) / SR + 0.1)[: len(voz)] * 0.8
    mezcla = np.clip(voz + sfx + mus, -1, 1)
    wav = SALIDA / f"{g['id']}.wav"
    with wave.open(str(wav), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes((mezcla * 32767).astype(np.int16).tobytes())

    base = fondo()
    parts = Particulas()
    mp4 = SALIDA / f"{g['id']}.mp4"
    ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                           "-r", str(FPS), "-i", "pipe:0", "-i", str(wav), "-c:v", "libx264", "-preset", "veryfast",
                           "-crf", "21", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-shortest",
                           "-movflags", "+faststart", str(mp4)], stdin=subprocess.PIPE)
    ctx = {}
    portada = None
    for fi in range(int(total * FPS)):
        tt = fi / FPS
        s = next((x for x in segs if x["ini"] <= tt < x["fin"]), segs[-1])
        p = min(1.0, (tt - s["ini"]) / (s["fin"] - s["ini"]))
        ctx["t"] = tt
        frame = base.copy()
        parts.dibuja(frame, tt)
        ESC[s["tipo"]](frame, p, s, ctx)
        cabecera(frame, tt / total, s["cap"])
        subtitulo(frame, s["pal"], tt)
        rgb = frame.convert("RGB")
        if portada is None and s["tipo"] == "portada" and p > 0.6:
            portada = rgb.copy()
        ff.stdin.write(rgb.tobytes())
        if fi % 900 == 0:
            print(f"  {tt / 60:.1f} min renderizados", flush=True)
    ff.stdin.close()
    ff.wait()
    wav.unlink()
    if portada:
        portada.save(SALIDA / f"{g['id']}_miniatura.jpg", quality=92)
    print("Listo:", mp4)


if __name__ == "__main__":
    os.environ.setdefault("SSL_CERT_FILE", "/root/.ccr/ca-bundle.crt")
    main(sys.argv[1])
