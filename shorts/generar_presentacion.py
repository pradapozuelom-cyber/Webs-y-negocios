#!/usr/bin/env python3
"""Vídeo de presentación personal: texto animado + ejemplos reproduciéndose dentro de un móvil.

Uso:
    python3 shorts/generar_presentacion.py shorts/guiones/presentacion.json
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
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(Path(__file__).parent))
import generar_short as gs  # noqa: E402

W, H, FPS, SR = gs.W, gs.H, gs.FPS, gs.SR
PW, PH = 520, 924          # pantalla del móvil
PX, PY = (W - PW) // 2, 250  # posición de la pantalla


class Clip:
    """Lee fotogramas de un vídeo de ejemplo ya escalados a la pantalla del móvil."""

    def __init__(self, ruta, inicio):
        self.p = subprocess.Popen(["ffmpeg", "-v", "error", "-ss", str(inicio), "-i", str(ruta), "-an",
                                   "-vf", f"fps={FPS},scale={PW}:{PH}:force_original_aspect_ratio=increase,crop={PW}:{PH}",
                                   "-f", "rawvideo", "-pix_fmt", "rgb24", "pipe:1"], stdout=subprocess.PIPE)
        self.ultimo = Image.new("RGB", (PW, PH))

    def siguiente(self):
        b = self.p.stdout.read(PW * PH * 3)
        if len(b) == PW * PH * 3:
            self.ultimo = Image.frombytes("RGB", (PW, PH), b)
        return self.ultimo


def movil(frame, pantalla, t_local, desplaz=0.0):
    k = gs.ease_out_back(t_local / 0.5)
    escala = 0.85 + 0.15 * k
    capa = Image.new("RGBA", (PW + 40, PH + 40), (0, 0, 0, 0))
    d = ImageDraw.Draw(capa)
    d.rounded_rectangle([0, 0, PW + 40, PH + 40], 64, fill=(8, 10, 20, 255))
    d.rounded_rectangle([3, 3, PW + 37, PH + 37], 62, outline=(70, 80, 110, 255), width=3)
    mascara = Image.new("L", (PW, PH), 0)
    ImageDraw.Draw(mascara).rounded_rectangle([0, 0, PW, PH], 46, fill=255)
    capa.paste(pantalla, (20, 20), mascara)
    d.rounded_rectangle([(PW + 40) // 2 - 70, 30, (PW + 40) // 2 + 70, 58], 14, fill=(8, 10, 20, 255))
    if escala != 1:
        capa = capa.resize((int(capa.width * escala), int(capa.height * escala)), Image.BILINEAR)
    sombra = Image.new("RGBA", frame.size, (0, 0, 0, 0))
    x = (W - capa.width) // 2
    y = PY - 20 + int((PH + 40 - capa.height) / 2)
    ImageDraw.Draw(sombra).rounded_rectangle([x + 20, y + 40, x + capa.width + 20, y + capa.height + 40], 64, fill=(0, 0, 0, 120))
    frame.alpha_composite(sombra.filter(ImageFilter.GaussianBlur(30)))
    frame.alpha_composite(capa, (x, y))


def pantalla_desde_imagen(img, p):
    """Imagen larga (captura de web) que se desplaza hacia abajo dentro del móvil."""
    k = PW / img.width
    im = img.resize((PW, int(img.height * k)), Image.LANCZOS)
    if im.height <= PH:
        fondo = Image.new("RGB", (PW, PH), (246, 243, 238))
        fondo.paste(im, (0, 0))
        return fondo
    y = int((im.height - PH) * gs.ease_out(p))
    return im.crop((0, y, PW, y + PH))


def etiqueta(frame, texto, tema, t_local):
    d = ImageDraw.Draw(frame)
    f = gs.font(gs.FONT_BLACK, 44)
    tw = d.textlength(texto, font=f)
    k = gs.ease_out(t_local / 0.4)
    y = 1215 + (1 - k) * 30
    d.rounded_rectangle([W / 2 - tw / 2 - 30, y, W / 2 + tw / 2 + 30, y + 76], 38, fill=tema["acento"])
    d.text((W / 2 - tw / 2, y + 12), texto, font=f, fill=(12, 14, 40))


def main(ruta):
    guion = json.loads(Path(ruta).read_text(encoding="utf-8"))
    base_dir = Path(ruta).parent
    tema = dict(gs.TEMAS[guion.get("tema", "negocio")])
    tema.update(guion.get("tema_extra", {}))
    tema["acento"] = tuple(tema["acento"])
    tema["tag"] = tuple(tema["tag"])
    out_dir = Path(__file__).parent / "salida"
    sid = guion["id"]

    segs, pcms, t = [], [], 0.0
    for s in guion["segmentos"]:
        mp3, pal = asyncio.run(gs._tts(s["voz"], guion["voz"], guion.get("velocidad", "+8%"), "+0Hz"))
        pcm = gs.mp3_a_pcm(mp3)
        nz = np.nonzero(np.abs(pcm) > 0.01)[0]
        pcm = pcm[: nz[-1] + int(0.05 * SR)] if len(nz) else pcm
        dur = len(pcm) / SR + 0.25
        segs.append({**s, "ini": t, "fin": t + dur, "palabras": [(t + a, t + b, w) for a, b, w in pal]})
        pcms.append(np.concatenate([pcm, np.zeros(int(0.25 * SR), np.float32)]))
        t += dur
        print(f"  {s.get('titulo') or s.get('etiqueta')}: {dur:.1f}s")
    total = t + 0.5
    voz = np.concatenate(pcms + [np.zeros(int(0.5 * SR), np.float32)])
    voz = voz / (np.abs(voz).max() + 1e-6) * 0.92
    sfx = np.zeros_like(voz)
    for s in segs[1:]:
        i0 = max(0, int((s["ini"] - 0.15) * SR))
        w = gs.whoosh()[: len(sfx) - i0]
        sfx[i0:i0 + len(w)] += w * 0.6
    mezcla = np.clip(voz + sfx + gs.musica(len(voz) / SR + 0.1)[: len(voz)], -1, 1)
    wav = out_dir / f"{sid}.wav"
    with wave.open(str(wav), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes((mezcla * 32767).astype(np.int16).tobytes())

    base = gs.fondo_base(tema).convert("RGBA")
    parts = gs.Particulas()
    todas = [p for s in segs for p in s["palabras"]]
    for s in segs:
        if s.get("clip"):
            s["_clip"] = None
        if s.get("captura"):
            s["_img"] = Image.open((base_dir / s["captura"]).resolve()).convert("RGB")

    mp4 = out_dir / f"{sid}.mp4"
    ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                           "-r", str(FPS), "-i", "pipe:0", "-i", str(wav), "-c:v", "libx264", "-preset", "medium",
                           "-crf", "19", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-shortest",
                           "-movflags", "+faststart", str(mp4)], stdin=subprocess.PIPE)
    for fi in range(int(total * FPS)):
        tt = fi / FPS
        s = next((x for x in segs if x["ini"] <= tt < x["fin"]), segs[-1])
        tl = tt - s["ini"]
        frame = base.copy()
        frame.alpha_composite(parts.capa(tt, (255, 255, 255)))
        d = ImageDraw.Draw(frame)
        gs.dibujar_cabecera(frame, d, tema, tt / total)
        if s.get("clip"):
            if s["_clip"] is None:
                s["_clip"] = Clip((base_dir / s["clip"]).resolve(), s.get("desde", 0))
            movil(frame, s["_clip"].siguiente(), tl)
            if s.get("etiqueta"):
                etiqueta(frame, s["etiqueta"], tema, tl)
        elif s.get("captura"):
            movil(frame, pantalla_desde_imagen(s["_img"], tl / (s["fin"] - s["ini"])), tl)
            if s.get("etiqueta"):
                etiqueta(frame, s["etiqueta"], tema, tl)
        else:
            gs.dibujar_tarjeta(frame, s, tl, tema)
        gs.dibujar_subtitulos(frame, todas, tt, tema)
        ff.stdin.write(frame.convert("RGB").tobytes())
    ff.stdin.close()
    ff.wait()
    wav.unlink()
    print("Listo:", mp4)


if __name__ == "__main__":
    os.environ.setdefault("SSL_CERT_FILE", "/root/.ccr/ca-bundle.crt")
    main(sys.argv[1])
