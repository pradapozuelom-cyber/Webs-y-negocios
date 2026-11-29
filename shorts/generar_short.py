#!/usr/bin/env python3
"""Generador de Shorts verticales (1080x1920) con voz, subtítulos karaoke y animación.

Uso:
    python3 shorts/generar_short.py shorts/guiones/bostezo.json

Crea en shorts/salida/:
    <id>.mp4             vídeo final con voz + música suave
    <id>_sin_musica.mp4  solo voz (para añadir un sonido viral en TikTok)
    <id>_portada.jpg     miniatura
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

import edge_tts

W, H, FPS = 1080, 1920, 30
SR = 24000
FONT_BLACK = "/usr/share/fonts/opentype/inter/Inter-Black.otf"
FONT_BOLD = "/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf"

TEMAS = {
    "actualidad": {"bg1": (8, 20, 55), "bg2": (25, 60, 130), "acento": (255, 214, 10),
                   "tag": (90, 200, 255), "etiqueta": "29-N"},
    "negocio": {"bg1": (12, 28, 66), "bg2": (31, 78, 156), "acento": (240, 183, 57),
                "tag": (240, 183, 57), "etiqueta": "SEVILLA", "marca": "WEBS Y NEGOCIOS"},
    "ciencia": {"bg1": (8, 20, 52), "bg2": (18, 70, 110), "acento": (255, 214, 10),
                "tag": (0, 200, 170), "etiqueta": "CIENCIA"},
    "gta": {"bg1": (24, 8, 48), "bg2": (120, 20, 90), "acento": (255, 214, 10),
            "tag": (255, 60, 150), "etiqueta": "GTA 6", "estilo": "atardecer"},
}

_fonts = {}


def font(path, size):
    key = (path, size)
    if key not in _fonts:
        _fonts[key] = ImageFont.truetype(path, size)
    return _fonts[key]


# ---------------------------------------------------------------- voz
async def _tts(texto, voz, rate, pitch):
    proxy = os.environ.get("HTTPS_PROXY")
    c = edge_tts.Communicate(texto, voz, rate=rate, pitch=pitch,
                             boundary="WordBoundary", proxy=proxy)
    audio, palabras = bytearray(), []
    async for ch in c.stream():
        if ch["type"] == "audio":
            audio += ch["data"]
        elif ch["type"] == "WordBoundary":
            palabras.append((ch["offset"] / 1e7, (ch["offset"] + ch["duration"]) / 1e7, ch["text"]))
    return bytes(audio), palabras


def mp3_a_pcm(mp3_bytes):
    p = subprocess.run(["ffmpeg", "-v", "error", "-i", "pipe:0", "-f", "s16le", "-ac", "1",
                        "-ar", str(SR), "pipe:1"], input=mp3_bytes, capture_output=True, check=True)
    return np.frombuffer(p.stdout, dtype=np.int16).astype(np.float32) / 32768


# ---------------------------------------------------------------- música y efectos (sintetizados, sin copyright)
def musica(dur):
    t = np.arange(int(dur * SR)) / SR
    bpm = 100
    beat = 60 / bpm
    acordes = [(220.0, 261.6, 329.6), (174.6, 220.0, 261.6), (196.0, 246.9, 293.7), (164.8, 207.7, 246.9)]
    pad = np.zeros_like(t)
    for i, ac in enumerate(acordes * int(dur // (beat * 16) + 2)):
        a, b = i * beat * 4, (i + 1) * beat * 4
        m = (t >= a) & (t < b)
        if not m.any():
            continue
        tt = t[m] - a
        env = np.minimum(1, tt / 0.4) * np.minimum(1, (beat * 4 - tt) / 0.4)
        for f in ac:
            pad[m] += env * (np.sin(2 * np.pi * f * tt) + 0.3 * np.sin(2 * np.pi * f * 2.003 * tt))
    pad /= 6
    kick = np.zeros_like(t)
    for k in np.arange(0, dur, beat):
        i0 = int(k * SR)
        n = min(int(0.25 * SR), len(t) - i0)
        if n <= 0:
            continue
        tt = np.arange(n) / SR
        kick[i0:i0 + n] += np.sin(2 * np.pi * (50 + 90 * np.exp(-tt * 30)) * tt) * np.exp(-tt * 14)
    hat = np.zeros_like(t)
    rng = np.random.default_rng(1)
    for k in np.arange(beat / 2, dur, beat):
        i0 = int(k * SR)
        n = min(int(0.05 * SR), len(t) - i0)
        if n > 0:
            hat[i0:i0 + n] += rng.standard_normal(n) * np.exp(-np.arange(n) / SR * 80) * 0.15
    return (pad * 0.5 + kick * 0.6 + hat) * 0.12


def whoosh():
    n = int(0.35 * SR)
    rng = np.random.default_rng(7)
    ruido = rng.standard_normal(n)
    # filtro paso-bajo móvil simple
    out = np.zeros(n)
    y = 0
    for i in range(n):
        a = 0.02 + 0.5 * (i / n)
        y += a * (ruido[i] - y)
        out[i] = y
    env = np.sin(np.pi * np.arange(n) / n) ** 2
    return out * env * 0.35


def pop():
    n = int(0.12 * SR)
    tt = np.arange(n) / SR
    return np.sin(2 * np.pi * (900 - 4000 * tt) * tt) * np.exp(-tt * 40) * 0.25


# ---------------------------------------------------------------- dibujo
def ease_out_back(x):
    x = max(0.0, min(1.0, x))
    c1, c3 = 1.70158, 2.70158
    return 1 + c3 * (x - 1) ** 3 + c1 * (x - 1) ** 2


def ease_out(x):
    x = max(0.0, min(1.0, x))
    return 1 - (1 - x) ** 3


def fondo_base(tema):
    y = np.linspace(0, 1, H)[:, None]
    x = np.linspace(0, 1, W)[None, :]
    g = np.clip(y * 0.85 + x * 0.15, 0, 1)[..., None]
    c1, c2 = np.array(tema["bg1"]), np.array(tema["bg2"])
    img = (c1 * (1 - g) + c2 * g).astype(np.uint8)
    return Image.fromarray(img, "RGB")


class Particulas:
    def __init__(self, n=14, seed=3):
        r = random.Random(seed)
        self.p = [(r.uniform(0, W), r.uniform(0, H), r.uniform(60, 220), r.uniform(-25, 25),
                   r.uniform(-40, -10), r.uniform(0.04, 0.12)) for _ in range(n)]

    def capa(self, t, color):
        capa = Image.new("RGBA", (W // 4, H // 4), (0, 0, 0, 0))
        d = ImageDraw.Draw(capa)
        for x, y, r, vx, vy, a in self.p:
            cx = ((x + vx * t) % (W + 400) - 200) / 4
            cy = ((y + vy * t) % (H + 400) - 200) / 4
            rr = r / 4
            d.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], fill=color + (int(255 * a),))
        return capa.filter(ImageFilter.GaussianBlur(6)).resize((W, H), Image.BILINEAR)


def palmera(d, x, base_y, alto, lado, color):
    """Silueta de palmera: tronco curvo + hojas."""
    pts = []
    for i in range(21):
        k = i / 20
        pts.append((x + lado * 90 * k ** 2, base_y - alto * k))
    for i in range(len(pts) - 1):
        grosor = int(34 - 18 * i / 20)
        d.line([pts[i], pts[i + 1]], fill=color, width=grosor)
    cx, cy = pts[-1]
    for ang in (-170, -140, -110, -70, -40, -10, 20, 200):
        a = math.radians(ang)
        hoja = []
        for j in range(13):
            k = j / 12
            hoja.append((cx + math.cos(a) * 230 * k, cy + math.sin(a) * 230 * k + 140 * k ** 2))
        for j in range(len(hoja) - 1):
            d.line([hoja[j], hoja[j + 1]], fill=color, width=int(26 * (1 - j / 13)) + 4)
    d.ellipse([cx - 22, cy - 22, cx + 22, cy + 22], fill=color)


def fondo_atardecer():
    """Atardecer retro de Miami: degradado, sol a rayas, rejilla y palmeras."""
    y = np.linspace(0, 1, H)[:, None, None]
    paradas = [(0.0, (14, 6, 40)), (0.35, (70, 16, 100)), (0.62, (230, 60, 120)), (0.76, (255, 150, 80)),
               (0.761, (30, 8, 50)), (1.0, (8, 4, 24))]
    img = np.zeros((H, W, 3))
    for (p0, c0), (p1, c1) in zip(paradas, paradas[1:]):
        m = ((y >= p0) & (y <= p1))[..., 0]
        k = ((y - p0) / max(p1 - p0, 1e-6))
        col = np.array(c0) * (1 - k) + np.array(c1) * k
        img[m[:, 0]] = np.broadcast_to(col, (H, W, 3))[m[:, 0]]
    im = Image.fromarray(img.astype(np.uint8), "RGB").convert("RGBA")
    horizonte = int(H * 0.76)
    # sol
    sol = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ds = ImageDraw.Draw(sol)
    r, scx, scy = 330, W // 2, horizonte - 40
    for i in range(r * 2):
        yy = scy - r + i
        if yy > horizonte:
            break
        k = i / (2 * r)
        col = (int(255), int(230 - 150 * k), int(90 - 20 * k), 255)
        dx = math.sqrt(max(0, r * r - (yy - scy) ** 2))
        franja = k > 0.5 and int((yy - scy) / 22) % 2 == 1
        if not franja:
            ds.line([(scx - dx, yy), (scx + dx, yy)], fill=col)
    resplandor = sol.filter(ImageFilter.GaussianBlur(60))
    im.alpha_composite(resplandor)
    im.alpha_composite(sol)
    d = ImageDraw.Draw(im)
    # rejilla
    neon = (255, 60, 170, 170)
    for i in range(-14, 15):
        d.line([(W / 2 + i * 40, horizonte), (W / 2 + i * 260, H)], fill=neon, width=3)
    yy, paso = horizonte, 10
    while yy < H:
        d.line([(0, yy), (W, yy)], fill=neon, width=3)
        paso *= 1.32
        yy += paso
    # palmeras
    sombra = (12, 4, 26, 255)
    palmera(d, 60, horizonte + 30, 760, 1, sombra)
    palmera(d, 175, horizonte + 30, 560, 1, sombra)
    palmera(d, W - 70, horizonte + 30, 700, -1, sombra)
    # oscurecer arriba para que se lea la cabecera
    sup = Image.new("RGBA", (W, 320), (0, 0, 0, 0))
    a = np.linspace(150, 0, 320).astype(np.uint8)
    sup.putalpha(Image.fromarray(np.repeat(a[:, None], W, 1), "L"))
    im.alpha_composite(sup)
    return im.convert("RGB")


def rayo(d, x, y, s, color):
    pts = [(0.55, 0), (0.1, 0.58), (0.45, 0.58), (0.3, 1), (0.9, 0.38), (0.52, 0.38), (0.75, 0)]
    d.polygon([(x + px * s, y + py * s) for px, py in pts], fill=color)


def texto_centrado(d, cx, y, txt, f, fill, stroke=0, stroke_fill=(0, 0, 0)):
    w = d.textlength(txt, font=f)
    d.text((cx - w / 2, y), txt, font=f, fill=fill, stroke_width=stroke, stroke_fill=stroke_fill)


def partir(txt, f, ancho, d):
    lineas, actual = [], ""
    for p in txt.replace("GTA 6", "GTA\u00a06").split(" "):
        prueba = (actual + " " + p).strip()
        if d.textlength(prueba, font=f) <= ancho:
            actual = prueba
        else:
            if actual:
                lineas.append(actual)
            actual = p
    if actual:
        lineas.append(actual)
    return lineas


def dibujar_cabecera(img, d, tema, progreso):
    # barra de progreso
    d.rounded_rectangle([60, 70, W - 60, 82], 6, fill=(255, 255, 255, 50))
    d.rounded_rectangle([60, 70, 60 + max(12, (W - 120) * progreso), 82], 6, fill=tema["acento"])
    # marca
    marca_txt = tema.get("marca", "LO ÚLTIMO Y YA")
    fm = font(FONT_BLACK, 38)
    d.rounded_rectangle([60, 115, 170 + d.textlength(marca_txt, font=fm), 195], 40, fill=(10, 14, 40, 220), outline=tema["acento"], width=3)
    rayo(d, 82, 127, 56, tema["acento"])
    d.text((150, 133), marca_txt, font=fm, fill=(255, 255, 255))
    # etiqueta de tema
    f = font(FONT_BLACK, 36)
    tw = d.textlength(tema["etiqueta"], font=f)
    d.rounded_rectangle([W - 60 - tw - 60, 115, W - 60, 195], 40, fill=tema["tag"])
    d.text((W - 60 - tw - 30, 135), tema["etiqueta"], font=f, fill=(10, 10, 30))


def dibujar_tarjeta(base, seg, t_local, tema):
    """Bloque central: número/emoji grande + titular con animación pop."""
    capa = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(capa)
    k = ease_out_back(t_local / 0.45)
    cy = 700
    if seg.get("grande"):
        g = seg["grande"]
        tam = 260 if len(g) == 1 else (190 if len(g) == 2 else 140)
        f = font(FONT_BLACK, int(tam * max(0.05, k)))
        r = int(190 * max(0.05, k))
        d.ellipse([W / 2 - r, cy - r, W / 2 + r, cy + r], fill=tema["acento"] if seg.get("tipo") != "cta" else tema["tag"])
        bb = d.textbbox((0, 0), g, font=f)
        d.text((W / 2 - (bb[2] - bb[0]) / 2 - bb[0], cy - (bb[3] - bb[1]) / 2 - bb[1]), g, font=f, fill=(12, 14, 40))
    titulo = seg.get("titulo", "")
    if titulo:
        k2 = ease_out(max(0, t_local - 0.12) / 0.4)
        f = font(FONT_BLACK, 92)
        lineas = partir(titulo.upper(), f, W - 140, d)
        y0 = 960 + (1 - k2) * 60
        alpha = int(255 * k2)
        for i, ln in enumerate(lineas):
            col = (255, 255, 255, alpha) if i < len(lineas) - 1 or len(lineas) == 1 else tema["acento"] + (alpha,)
            if seg.get("titulo_color") == "acento":
                col = tema["acento"] + (alpha,)
            texto_centrado(d, W / 2, y0 + i * 108, ln, f, col, stroke=6, stroke_fill=(5, 5, 25, alpha))
    base.alpha_composite(capa)


def dibujar_subtitulos(base, palabras, t, tema):
    """Karaoke: grupos de hasta 3 palabras, la actual en amarillo y más grande."""
    actual = None
    for i, (a, b, _) in enumerate(palabras):
        if a <= t:
            actual = i
    if actual is None:
        return
    if t > palabras[-1][1] + 0.6:
        return
    ini = (actual // 3) * 3
    grupo = palabras[ini:ini + 3]
    d = ImageDraw.Draw(base)
    f = font(FONT_BLACK, 84)
    fa = font(FONT_BLACK, 96)
    esp = 26
    anchos = [d.textlength(p[2].upper(), font=fa if ini + j == actual else f) for j, p in enumerate(grupo)]
    total = sum(anchos) + esp * (len(grupo) - 1)
    escala = min(1.0, (W - 100) / total)
    if escala < 1:
        f = font(FONT_BLACK, int(84 * escala))
        fa = font(FONT_BLACK, int(96 * escala))
        anchos = [d.textlength(p[2].upper(), font=fa if ini + j == actual else f) for j, p in enumerate(grupo)]
        total = sum(anchos) + esp * (len(grupo) - 1)
    x = W / 2 - total / 2
    y = 1400
    for j, p in enumerate(grupo):
        es = ini + j == actual
        ff = fa if es else f
        col = tema["acento"] if es else (255, 255, 255)
        d.text((x, y - (8 if es else 0)), p[2].upper(), font=ff, fill=col, stroke_width=9, stroke_fill=(0, 0, 0))
        x += anchos[j] + esp


# ---------------------------------------------------------------- principal
def main(ruta):
    guion = json.loads(Path(ruta).read_text(encoding="utf-8"))
    tema = dict(TEMAS[guion.get("tema", "ciencia")])
    if guion.get("marca"):
        tema["marca"] = guion["marca"]
    voz = guion.get("voz", "es-ES-AlvaroNeural")
    rate = guion.get("velocidad", "+12%")
    pitch = guion.get("tono", "+0Hz")
    out_dir = Path(__file__).parent / "salida"
    out_dir.mkdir(exist_ok=True)
    sid = guion["id"]

    # 1) voz por segmento
    segs, voz_pcm, t = [], [], 0.0
    pausa = guion.get("pausa", 0.18)
    for s in guion["segmentos"]:
        mp3, pal = asyncio.run(_tts(s["voz"], voz, rate, pitch))
        pcm = mp3_a_pcm(mp3)
        # recorta silencio final
        nz = np.nonzero(np.abs(pcm) > 0.01)[0]
        if len(nz):
            pcm = pcm[: nz[-1] + int(0.05 * SR)]
        dur = len(pcm) / SR + pausa
        segs.append({**s, "ini": t, "fin": t + dur,
                     "palabras": [(t + a, t + b, w) for a, b, w in pal]})
        voz_pcm.append(np.concatenate([pcm, np.zeros(int(pausa * SR), np.float32)]))
        t += dur
        print(f"  segmento {len(segs)}: {dur:.1f}s")
    total = t + 0.4
    print(f"Duración total: {total:.1f}s")

    vozfull = np.concatenate(voz_pcm + [np.zeros(int(0.4 * SR), np.float32)])
    sfx = np.zeros_like(vozfull)
    for s in segs[1:]:
        i0 = max(0, int((s["ini"] - 0.15) * SR))
        w = whoosh()[: len(sfx) - i0]
        sfx[i0:i0 + len(w)] += w
    for s in segs:
        if s.get("grande"):
            i0 = int((s["ini"] + 0.05) * SR)
            p = pop()[: len(sfx) - i0]
            sfx[i0:i0 + len(p)] += p
    voz_norm = vozfull / (np.abs(vozfull).max() + 1e-6) * 0.92
    mezcla_sin = np.clip(voz_norm + sfx * 0.6, -1, 1)
    mus = musica(len(vozfull) / SR + 0.1)[: len(vozfull)]
    mezcla_con = np.clip(voz_norm + sfx * 0.6 + mus, -1, 1)

    def guardar_wav(nombre, datos):
        p = out_dir / nombre
        with wave.open(str(p), "wb") as wf:
            wf.setnchannels(1)
            wf.setsampwidth(2)
            wf.setframerate(SR)
            wf.writeframes((datos * 32767).astype(np.int16).tobytes())
        return p

    wav_con = guardar_wav(f"{sid}_con.wav", mezcla_con)
    wav_sin = guardar_wav(f"{sid}_sin.wav", mezcla_sin)

    # 2) vídeo
    base = (fondo_atardecer() if tema.get("estilo") == "atardecer" else fondo_base(tema)).convert("RGBA")
    parts = Particulas()
    todas = [p for s in segs for p in s["palabras"]]
    nfr = int(total * FPS)
    tmp_video = out_dir / f"{sid}_video.mp4"
    ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24",
                           "-s", f"{W}x{H}", "-r", str(FPS), "-i", "pipe:0",
                           "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p",
                           str(tmp_video)], stdin=subprocess.PIPE)
    portada = None
    for fi in range(nfr):
        tt = fi / FPS
        seg = next((s for s in segs if s["ini"] <= tt < s["fin"]), segs[-1])
        # zoom lento del fondo
        z = 1.05 + 0.04 * math.sin(tt * 0.6)
        frame = base.copy()
        if z != 1.0:
            bw, bh = int(W * z), int(H * z)
            frame = base.resize((bw, bh), Image.BILINEAR).crop(((bw - W) // 2, (bh - H) // 2, (bw - W) // 2 + W, (bh - H) // 2 + H))
        frame.alpha_composite(parts.capa(tt, (255, 255, 255)))
        d = ImageDraw.Draw(frame)
        dibujar_cabecera(frame, d, tema, tt / total)
        dibujar_tarjeta(frame, seg, tt - seg["ini"], tema)
        dibujar_subtitulos(frame, todas, tt, tema)
        # sacudida en el gancho
        if tt < 0.35:
            dx = int(math.sin(tt * 90) * 10 * (1 - tt / 0.35))
            frame = frame.transform(frame.size, Image.AFFINE, (1, 0, dx, 0, 1, 0))
        rgb = frame.convert("RGB")
        if portada is None and tt >= segs[0]["ini"] + 0.6:
            portada = rgb.copy()
        ff.stdin.write(rgb.tobytes())
    ff.stdin.close()
    ff.wait()
    if portada:
        portada.save(out_dir / f"{sid}_portada.jpg", quality=92)

    for wav, nombre in ((wav_con, f"{sid}.mp4"), (wav_sin, f"{sid}_sin_musica.mp4")):
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(tmp_video), "-i", str(wav),
                        "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart",
                        str(out_dir / nombre)], check=True)
    for p in (tmp_video, wav_con, wav_sin):
        p.unlink()
    print("Listo:", out_dir / f"{sid}.mp4")


if __name__ == "__main__":
    os.environ.setdefault("SSL_CERT_FILE", "/root/.ccr/ca-bundle.crt")
    main(sys.argv[1])
