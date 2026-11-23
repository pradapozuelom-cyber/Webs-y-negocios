#!/usr/bin/env python3
"""Vídeo vertical de escaparate para tiendas: fotos de producto a pantalla completa,
zoom suave, nombre + precio, voz y música.

Uso:
    python3 shorts/generar_tienda.py shorts/guiones/salero_novedades.json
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
from PIL import Image, ImageDraw, ImageFilter, ImageFont

sys.path.insert(0, str(Path(__file__).parent))
from generar_short import SR, _tts, mp3_a_pcm, musica, whoosh, ease_out  # noqa: E402

W, H, FPS = 1080, 1920, 30
SERIF = "/usr/share/fonts/truetype/crosextra/Caladea-Bold.ttf"
SERIF_IT = "/usr/share/fonts/truetype/crosextra/Caladea-Italic.ttf"
SANS = "/usr/share/fonts/opentype/inter/Inter-SemiBold.otf"
SANS_B = "/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf"
_f = {}


def F(p, s):
    if (p, s) not in _f:
        _f[(p, s)] = ImageFont.truetype(p, s)
    return _f[(p, s)]


def cubrir(img, escala=1.12):
    """Escala la foto para cubrir 1080x1920 con margen para el zoom.
    Las fotos horizontales se montan como tarjeta nítida sobre su propia foto desenfocada."""
    img = img.convert("RGB")
    if img.width / img.height > 0.8:
        cw, ch = int(W * escala), int(H * escala)
        k = max(cw / img.width, ch / img.height)
        fondo = img.resize((int(img.width * k), int(img.height * k)), Image.BILINEAR)
        fondo = fondo.crop(((fondo.width - cw) // 2, (fondo.height - ch) // 2,
                            (fondo.width - cw) // 2 + cw, (fondo.height - ch) // 2 + ch))
        fondo = fondo.filter(ImageFilter.GaussianBlur(45))
        fondo = Image.blend(fondo, Image.new("RGB", fondo.size, (0, 0, 0)), 0.35).convert("RGBA")
        tw = int(cw * 0.82)
        th = int(tw * img.height / img.width)
        foto = img.resize((tw, th), Image.LANCZOS)
        x0, y0 = (cw - tw) // 2, int(ch * 0.40) - th // 2
        sombra = Image.new("RGBA", fondo.size, (0, 0, 0, 0))
        ImageDraw.Draw(sombra).rounded_rectangle([x0 + 10, y0 + 30, x0 + tw + 10, y0 + th + 40], 40, fill=(0, 0, 0, 160))
        fondo.alpha_composite(sombra.filter(ImageFilter.GaussianBlur(30)))
        mascara = Image.new("L", (tw, th), 0)
        ImageDraw.Draw(mascara).rounded_rectangle([0, 0, tw, th], 36, fill=255)
        fondo.paste(foto, (x0, y0), mascara)
        return fondo.convert("RGB")
    k = max(W * escala / img.width, H * escala / img.height)
    return img.resize((int(img.width * k), int(img.height * k)), Image.LANCZOS)


def encuadre(img, p, direccion):
    """Ken Burns: zoom de 1.0 a ~1.1 y desplazamiento lento."""
    z = 1 + 0.10 * p if direccion % 2 == 0 else 1.10 - 0.10 * p
    cw, ch = img.width / z, img.height / z
    cw, ch = min(cw, img.width), min(ch, img.height)
    # mantener proporción 9:16
    if cw / ch > W / H:
        cw = ch * W / H
    else:
        ch = cw * H / W
    maxx, maxy = img.width - cw, img.height - ch
    px = 0.5 + (0.15 if direccion % 3 == 0 else -0.15) * (p - 0.5)
    x0, y0 = maxx * px, maxy * 0.35
    return img.resize((W, H), Image.BILINEAR, box=(x0, y0, x0 + cw, y0 + ch))


def degradado(alto, desde_abajo=True, max_a=230):
    a = np.linspace(0, 1, alto) ** 1.6 * max_a
    if not desde_abajo:
        a = a[::-1]
    capa = Image.new("RGBA", (W, alto), (0, 0, 0, 0))
    capa.putalpha(Image.fromarray(np.repeat(a.astype(np.uint8)[:, None], W, 1), "L"))
    return capa


GRAD_ABAJO = None
GRAD_ARRIBA = None


def marca(frame, cfg):
    d = ImageDraw.Draw(frame)
    if cfg.get("_logo") is not None:
        lg = cfg["_logo"]
        x0 = (W - 150) // 2
        d.rounded_rectangle([x0, 60, x0 + 150, 210], 34, fill=(255, 255, 255))
        frame.alpha_composite(lg, (x0 + 10, 70))
        return
    nombre = cfg["marca"].upper()
    f = F(SERIF, 64)
    # espaciado entre letras
    esp = 18
    anchos = [d.textlength(c, font=f) for c in nombre]
    x = W / 2 - (sum(anchos) + esp * (len(nombre) - 1)) / 2
    for c, a in zip(nombre, anchos):
        d.text((x, 90), c, font=f, fill=(255, 255, 255))
        x += a + esp
    sub = cfg.get("sub_marca", "")
    if sub:
        fs = F(SERIF_IT, 36)
        d.text((W / 2 - d.textlength(sub, font=fs) / 2, 168), sub, font=fs, fill=tuple(cfg["dorado"]))


def tarjeta_producto(frame, seg, t, cfg):
    d = ImageDraw.Draw(frame, "RGBA")
    k = ease_out(t / 0.6)
    dy = (1 - k) * 80
    a = int(255 * k)
    y = 1330 + dy
    if seg.get("etiqueta"):
        fe = F(SANS_B, 30)
        tw = d.textlength(seg["etiqueta"].upper(), font=fe)
        d.rounded_rectangle([80, y - 70, 80 + tw + 44, y - 18], 26, fill=tuple(cfg["dorado"]) + (a,))
        d.text((102, y - 62), seg["etiqueta"].upper(), font=fe, fill=(30, 10, 15, a))
    titulo = seg.get("titulo", "")
    ft = F(SERIF, 96 if len(titulo) < 18 else 78)
    lineas = []
    for palabra in titulo.split():
        if lineas and d.textlength(lineas[-1] + " " + palabra, font=ft) < W - 160:
            lineas[-1] += " " + palabra
        else:
            lineas.append(palabra)
    for i, ln in enumerate(lineas):
        d.text((80, y + i * 100), ln, font=ft, fill=(255, 255, 255, a))
    y2 = y + len(lineas) * 100 + 20
    if seg.get("detalle"):
        fd = F(SANS, 38)
        d.text((82, y2), seg["detalle"], font=fd, fill=(235, 225, 215, a))
        y2 += 64
    if seg.get("precio"):
        k2 = ease_out((t - 0.35) / 0.5)
        if k2 > 0:
            fp = F(SANS_B, 58)
            txt = seg["precio"]
            tw = d.textlength(txt, font=fp)
            s = 0.6 + 0.4 * k2
            x0, y0 = 80, y2 + 10
            w, h = (tw + 70) * s, 96 * s
            d.rounded_rectangle([x0, y0, x0 + w, y0 + h], int(48 * s), fill=tuple(cfg["color"]) + (int(255 * k2),))
            fp2 = F(SANS_B, max(10, int(58 * s)))
            d.text((x0 + 35 * s, y0 + 16 * s), txt, font=fp2, fill=tuple(cfg["dorado"]) + (int(255 * k2),))


def tarjeta_final(frame, t, cfg):
    d = ImageDraw.Draw(frame, "RGBA")
    k = ease_out(t / 0.6)
    d.rectangle([0, 0, W, H], fill=tuple(cfg["color"]) + (int(185 * k),))
    a = int(255 * k)
    fy = 560
    for ln, fnt, col in cfg["cierre"]:
        f = {"titulo": F(SERIF, 120), "sub": F(SERIF_IT, 56), "dato": F(SANS, 44), "web": F(SANS_B, 50)}[fnt]
        c = tuple(cfg["dorado"]) if col == "dorado" else (255, 255, 255)
        d.text((W / 2 - d.textlength(ln, font=f) / 2, fy), ln, font=f, fill=c + (a,))
        fy += {"titulo": 150, "sub": 110, "dato": 70, "web": 90}[fnt]


def main(ruta):
    cfg = json.loads(Path(ruta).read_text(encoding="utf-8"))
    base_dir = Path(ruta).parent
    out_dir = Path(__file__).parent / "salida"
    out_dir.mkdir(exist_ok=True)
    sid = cfg["id"]
    cfg["_logo"] = None
    if cfg.get("logo"):
        cfg["_logo"] = Image.open((base_dir / cfg["logo"]).resolve()).convert("RGBA").resize((130, 130), Image.LANCZOS)

    segs, pcms, t = [], [], 0.0
    for s in cfg["segmentos"]:
        mp3, _ = asyncio.run(_tts(s["voz"], cfg["voz_tts"], cfg.get("velocidad", "+5%"), "+0Hz"))
        pcm = mp3_a_pcm(mp3)
        nz = np.nonzero(np.abs(pcm) > 0.01)[0]
        pcm = pcm[: nz[-1] + int(0.05 * SR)] if len(nz) else pcm
        dur = max(len(pcm) / SR + 0.35, s.get("min", 2.5))
        img = cubrir(Image.open((base_dir / s["foto"]).resolve())) if s.get("foto") else None
        segs.append({**s, "ini": t, "fin": t + dur, "img": img})
        pcms.append(np.concatenate([pcm, np.zeros(int(dur * SR) - len(pcm), np.float32)]))
        t += dur
        print(f"  {s.get('titulo', 'cierre')}: {dur:.1f}s")
    total = t + 0.3
    voz = np.concatenate(pcms + [np.zeros(int(0.3 * SR), np.float32)])
    voz = voz / (np.abs(voz).max() + 1e-6) * 0.9
    sfx = np.zeros_like(voz)
    for s in segs[1:]:
        i0 = max(0, int((s["ini"] - 0.2) * SR))
        w = whoosh()[: len(sfx) - i0] * 0.6
        sfx[i0:i0 + len(w)] += w
    mezcla = np.clip(voz + sfx + musica(len(voz) / SR + 0.1)[: len(voz)] * 1.1, -1, 1)
    wav = out_dir / f"{sid}.wav"
    with wave.open(str(wav), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes((mezcla * 32767).astype(np.int16).tobytes())

    g_abajo = degradado(900)
    g_arriba = degradado(380, desde_abajo=False, max_a=170)
    mp4 = out_dir / f"{sid}.mp4"
    ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                           "-r", str(FPS), "-i", "pipe:0", "-i", str(wav), "-c:v", "libx264", "-preset", "medium",
                           "-crf", "18", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-shortest",
                           "-movflags", "+faststart", str(mp4)], stdin=subprocess.PIPE)
    ultima_img = None
    portada = None
    for fi in range(int(total * FPS)):
        tt = fi / FPS
        idx = next((i for i, s in enumerate(segs) if s["ini"] <= tt < s["fin"]), len(segs) - 1)
        s = segs[idx]
        tl = tt - s["ini"]
        img = s["img"] or ultima_img
        if s["img"] is not None:
            ultima_img = s["img"]
        p = min(1, tl / (s["fin"] - s["ini"]))
        frame = encuadre(img, p, idx).convert("RGBA")
        # fundido cruzado con la foto anterior
        if idx > 0 and tl < 0.35 and segs[idx - 1]["img"] is not None and s["img"] is not None:
            prev = encuadre(segs[idx - 1]["img"], 1.0, idx - 1).convert("RGBA")
            frame = Image.blend(prev, frame, tl / 0.35)
        frame.alpha_composite(g_abajo, (0, H - 900))
        frame.alpha_composite(g_arriba, (0, 0))
        marca(frame, cfg)
        if s.get("cierre"):
            tarjeta_final(frame, tl, cfg)
            if cfg.get("_logo") is not None:
                marca(frame, cfg)
        else:
            tarjeta_producto(frame, s, tl, cfg)
        rgb = frame.convert("RGB")
        if portada is None and tt > 1.2:
            portada = rgb.copy()
        ff.stdin.write(rgb.tobytes())
    ff.stdin.close()
    ff.wait()
    wav.unlink()
    portada.save(out_dir / f"{sid}_portada.jpg", quality=92)
    print("Listo:", mp4)


if __name__ == "__main__":
    os.environ.setdefault("SSL_CERT_FILE", "/root/.ccr/ca-bundle.crt")
    main(sys.argv[1])
