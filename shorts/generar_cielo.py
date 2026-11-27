#!/usr/bin/env python3
"""Short de ciencia interactivo: ¿Por qué el cielo es azul?
Animaciones dibujadas (prisma, dispersión, atardecer, Marte) + pregunta con cuenta atrás.

Uso:
    python3 shorts/generar_cielo.py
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
from PIL import Image, ImageDraw, ImageFilter, ImageFont

sys.path.insert(0, str(Path(__file__).parent))
import generar_short as gs  # noqa: E402

W, H, FPS, SR = 1080, 1920, 30, gs.SR
SALIDA = Path(__file__).parent / "salida"
BLACK = "/usr/share/fonts/opentype/inter/Inter-Black.otf"
XBOLD = "/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf"
SEMI = "/usr/share/fonts/opentype/inter/Inter-SemiBold.otf"
AMARILLO = (255, 214, 10)
BLANCO = (255, 255, 255)
VERDE = (40, 200, 110)
_f = {}


def F(p, s):
    s = max(8, int(s))
    if (p, s) not in _f:
        _f[(p, s)] = ImageFont.truetype(p, s)
    return _f[(p, s)]


def cl(x):
    return max(0.0, min(1.0, x))


eo, eb = gs.ease_out, gs.ease_out_back


def mezcla(c1, c2, a):
    return tuple(int(c1[i] * (1 - a) + c2[i] * a) for i in range(3))


_y = np.linspace(0, 1, H)[:, None, None]


def degradado(top, bot):
    a = np.array(top, float)
    b = np.array(bot, float)
    img = (a * (1 - _y) + b * _y).astype(np.uint8)
    return Image.fromarray(np.broadcast_to(img, (H, W, 3)).copy(), "RGB").convert("RGBA")


def brillo(r, color):
    s = r * 4
    im = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    ImageDraw.Draw(im).ellipse([s / 2 - r, s / 2 - r, s / 2 + r, s / 2 + r], fill=color + (255,))
    return im.filter(ImageFilter.GaussianBlur(r * 0.6))


GLOW_SOL = brillo(110, (255, 230, 150))
GLOW_AZUL = brillo(150, (90, 160, 255))


def sol(frame, x, y, r=70, glow=GLOW_SOL):
    frame.alpha_composite(glow, (int(x - glow.width / 2), int(y - glow.height / 2)))
    ImageDraw.Draw(frame).ellipse([x - r, y - r, x + r, y + r], fill=(255, 244, 200))


def texto(d, xy, txt, size, fill, fuente=BLACK, anchor="mm", stroke=0):
    d.text(xy, txt, font=F(fuente, size), fill=fill, anchor=anchor, stroke_width=stroke, stroke_fill=(0, 0, 0))


def pildora(d, cx, cy, txt, size, bg, fg, pad=34):
    f = F(BLACK, size)
    tw = d.textlength(txt, font=f)
    d.rounded_rectangle([cx - tw / 2 - pad, cy - size * 0.75, cx + tw / 2 + pad, cy + size * 0.75], size, fill=bg)
    d.text((cx, cy), txt, font=f, fill=fg, anchor="mm")


ETIQUETA = ["CIENCIA", (0, 200, 170)]


def cabecera(frame, progreso):
    d = ImageDraw.Draw(frame, "RGBA")
    d.rounded_rectangle([60, 70, W - 60, 80], 5, fill=(255, 255, 255, 70))
    d.rounded_rectangle([60, 70, 60 + max(10, (W - 120) * progreso), 80], 5, fill=AMARILLO)
    d.rounded_rectangle([60, 110, 440, 186], 38, fill=(10, 14, 40, 200), outline=AMARILLO, width=3)
    gs.rayo(d, 80, 120, 54, AMARILLO)
    d.text((145, 128), "LO ÚLTIMO Y YA", font=F(BLACK, 36), fill=BLANCO)
    pildora(d, W - 200, 148, ETIQUETA[0], 34, ETIQUETA[1], (10, 10, 30))


def subtitulo(frame, palabras, t):
    if not palabras:
        return
    act = None
    for i, (a, b, _) in enumerate(palabras):
        if a <= t:
            act = i
    if act is None or t > palabras[-1][1] + 0.4:
        return
    ini = (act // 4) * 4
    if len(palabras) - ini == 1 and ini >= 4:
        ini -= 4
    grupo = palabras[ini:ini + 4]
    d = ImageDraw.Draw(frame, "RGBA")
    f = F(BLACK, 62)
    txts = [g[2].upper() for g in grupo]
    anchos = [d.textlength(x, font=f) for x in txts]
    total = sum(anchos) + 22 * (len(txts) - 1)
    if total > W - 120:
        f = F(BLACK, 62 * (W - 120) / total)
        anchos = [d.textlength(x, font=f) for x in txts]
        total = sum(anchos) + 22 * (len(txts) - 1)
    x = W / 2 - total / 2
    y = 1690
    for j, txt in enumerate(txts):
        col = AMARILLO if ini + j == act else BLANCO
        d.text((x, y), txt, font=f, fill=col, anchor="lm", stroke_width=8, stroke_fill=(0, 0, 0))
        x += anchos[j] + 22


# ------------------------------------------------------------------ escenas
ESCENAS = [
    {"tipo": "gancho", "voz": "¿Por qué el cielo es azul? Y quédate al final, porque en Marte pasa justo al revés."},
    {"tipo": "prisma", "voz": "La luz del sol parece blanca, pero en realidad lleva todos los colores mezclados.", "pops": [0.35]},
    {"tipo": "dispersion", "voz": "Al chocar con el aire, el azul rebota mucho más que el rojo, y se reparte por todo el cielo. Mires donde mires, te llega azul.",
     "pops": [0.25, 0.4, 0.55, 0.7]},
    {"tipo": "quiz", "voz": "Pregunta: si el violeta rebota todavía más, ¿por qué el cielo no es violeta? Tienes tres segundos.",
     "pausa": 3.2},
    {"tipo": "respuesta", "voz": "Respuesta A: el sol da menos violeta, y nuestros ojos son mucho más sensibles al azul.", "pops": [0.02]},
    {"tipo": "atardecer", "voz": "Al atardecer, la luz cruza mucha más atmósfera. El azul se pierde por el camino, y nos llegan los naranjas y los rojos."},
    {"tipo": "marte", "voz": "Y en Marte, el polvo lo cambia todo: el cielo es rojizo de día, y los atardeceres son azules."},
    {"tipo": "cta", "voz": "¿Acertaste? Comenta A o B, y sígueme para un por qué nuevo cada día.", "pops": [0.7]},
]

random.seed(4)
MOLECULAS = [(random.uniform(80, W - 80), random.uniform(330, 1500), random.uniform(5, 9)) for _ in range(70)]
RUTA_AZUL = [(60, 300), (300, 520), (180, 760), (520, 690), (430, 980), (800, 860), (640, 1180), (980, 1100), (860, 1420)]


def esc_gancho(frame, p, ctx):
    k = eo(cl(p / 0.25))
    frame.alpha_composite(degradado(mezcla((10, 20, 50), (30, 110, 230), k), mezcla((10, 20, 50), (160, 215, 255), k)))
    sol(frame, 820, 470 - 60 * k)
    d = ImageDraw.Draw(frame, "RGBA")
    texto(d, (W / 2, 820), "¿POR QUÉ EL", 100, BLANCO, stroke=7)
    texto(d, (W / 2, 930), "CIELO ES", 100, BLANCO, stroke=7)
    kk = eb(cl((p - 0.12) / 0.25))
    texto(d, (W / 2, 1090), "AZUL?", int(230 * max(kk, 0.05)), AMARILLO, stroke=12)
    if p > 0.5:
        k3 = eb(cl((p - 0.5) / 0.2))
        img = Image.new("RGBA", (W, 200), (0, 0, 0, 0))
        pildora(ImageDraw.Draw(img), W / 2, 100, "…y en Marte, NO", 54, (200, 70, 40), BLANCO)
        img = img.rotate(-4 * k3, resample=Image.BICUBIC)
        frame.alpha_composite(img, (0, 1240))


COLORES = [(230, 40, 40), (255, 140, 0), (255, 220, 0), (40, 200, 80), (30, 140, 255), (70, 60, 220), (150, 60, 220)]


def esc_prisma(frame, p, ctx):
    frame.alpha_composite(degradado((8, 10, 28), (20, 24, 60)))
    d = ImageDraw.Draw(frame, "RGBA")
    sx, sy = 140, 560
    sol(frame, sx, sy, 60)
    px, py = 520, 940
    tri = [(px, py - 170), (px - 150, py + 110), (px + 150, py + 110)]
    q = eo(cl(p / 0.35))
    ex, ey = sx + (px - 40 - sx) * q, sy + (py - sy) * q
    d.line([(sx, sy), (ex, ey)], fill=(255, 255, 255, 230), width=22)
    d.polygon(tri, fill=(200, 230, 255, 70), outline=(220, 240, 255, 255))
    d.line(tri + [tri[0]], fill=(230, 245, 255, 255), width=5)
    if p > 0.35:
        r = eo(cl((p - 0.35) / 0.35))
        ox, oy = px + 60, py
        for i, c in enumerate(COLORES):
            a0 = math.radians(-14 + i * 6.5)
            a1 = math.radians(-14 + (i + 1) * 6.5)
            L = 700 * r
            d.polygon([(ox, oy), (ox + L * math.cos(a0), oy + L * math.sin(a0)),
                       (ox + L * math.cos(a1), oy + L * math.sin(a1))], fill=c + (230,))
    texto(d, (W / 2, 420), "LUZ BLANCA", 84, BLANCO, stroke=6)
    if p > 0.5:
        k = eb(cl((p - 0.5) / 0.2))
        texto(d, (W / 2, 1360), "= TODOS LOS COLORES", int(70 * max(k, 0.05)), AMARILLO, stroke=6)


def esc_dispersion(frame, p, ctx):
    azul = eo(cl((p - 0.2) / 0.7))
    frame.alpha_composite(degradado(mezcla((8, 10, 28), (30, 100, 220), azul), mezcla((20, 24, 60), (140, 200, 255), azul)))
    d = ImageDraw.Draw(frame, "RGBA")
    for x, y, r in MOLECULAS:
        d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 255, 255, 150))
    # rayo rojo: recto
    q = eo(cl(p / 0.35))
    d.line([(W - 60, 300), (W - 60 - 700 * q, 300 + 1200 * q)], fill=(255, 70, 60, 255), width=14)
    # rayo azul: rebotes
    n = len(RUTA_AZUL) - 1
    prog = cl((p - 0.12) / 0.6) * n
    for i in range(n):
        if prog <= i:
            break
        a, b = RUTA_AZUL[i], RUTA_AZUL[i + 1]
        f = min(1.0, prog - i)
        d.line([a, (a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f)], fill=(60, 150, 255, 255), width=14)
        if f >= 1:
            d.ellipse([b[0] - 26, b[1] - 26, b[0] + 26, b[1] + 26], outline=(150, 200, 255, 220), width=6)
    pildora(d, 300, 290, "AZUL: rebota", 44, (30, 120, 255), BLANCO)
    pildora(d, W - 270, 230, "ROJO: pasa", 44, (230, 60, 50), BLANCO)
    if p > 0.55:
        k = eb(cl((p - 0.55) / 0.2))
        img = Image.new("RGBA", (W, 260), (0, 0, 0, 0))
        di = ImageDraw.Draw(img)
        di.rounded_rectangle([90, 20, W - 90, 240], 40, fill=(10, 14, 40, 230), outline=AMARILLO, width=5)
        di.text((W / 2, 95), "El azul se dispersa", font=F(XBOLD, 50), fill=BLANCO, anchor="mm")
        di.text((W / 2, 170), "¡unas 6 veces más!", font=F(BLACK, 66), fill=AMARILLO, anchor="mm")
        img = img.resize((W, int(260 * max(k, 0.05))))
        frame.alpha_composite(img, (0, 1320 + int(130 * (1 - k))))


def opciones(d, p_reveal, revelar):
    ops = [("A", "Hay menos violeta y lo vemos peor"), ("B", "El violeta se escapa al espacio")]
    for i, (l, txt) in enumerate(ops):
        y = 900 + i * 230
        correcta = i == 0
        if revelar and correcta:
            bg, fg, borde = (40, 200, 110, 255), (10, 30, 15), (255, 255, 255)
        elif revelar:
            bg, fg, borde = (60, 60, 80, 160), (200, 200, 210), (80, 80, 100)
        else:
            bg, fg, borde = (255, 255, 255, 240), (20, 20, 40), AMARILLO
        d.rounded_rectangle([80, y, W - 80, y + 190], 40, fill=bg, outline=borde, width=6)
        d.ellipse([110, y + 40, 220, y + 150], fill=AMARILLO if not (revelar and not correcta) else (90, 90, 110))
        d.text((165, y + 95), l, font=F(BLACK, 66), fill=(20, 20, 40), anchor="mm")
        f = F(XBOLD, 44)
        palabras, lineas, cur = txt.split(), [], ""
        for w in palabras:
            if d.textlength((cur + " " + w).strip(), font=f) < W - 500:
                cur = (cur + " " + w).strip()
            else:
                lineas.append(cur)
                cur = w
        lineas.append(cur)
        for j, ln in enumerate(lineas):
            d.text((250, y + 95 + (j - (len(lineas) - 1) / 2) * 54), ln, font=f, fill=fg, anchor="lm")
        if revelar and correcta:
            k = eb(cl(p_reveal / 0.2))
            r = 50 * k
            cx, cy = W - 150, y + 95
            d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=BLANCO)
            if k > 0.4:
                d.line([(cx - 22, cy + 2), (cx - 6, cy + 20), (cx + 26, cy - 18)], fill=(40, 200, 110), width=12)


def esc_quiz(frame, p, ctx):
    frame.alpha_composite(degradado((40, 10, 80), (110, 40, 170)))
    d = ImageDraw.Draw(frame, "RGBA")
    k = eb(cl(p / 0.15))
    texto(d, (W / 2, 470), "PREGUNTA", int(56 * max(k, 0.1)), AMARILLO, stroke=5)
    texto(d, (W / 2, 590), "¿Y por qué NO", 86, BLANCO, stroke=6)
    texto(d, (W / 2, 700), "es VIOLETA?", 86, (200, 150, 255), stroke=6)
    opciones(d, 0, False)
    # cuenta atrás durante la pausa final
    pausa = ctx["seg"]["pausa"] / (ctx["seg"]["fin"] - ctx["seg"]["ini"])
    ini = 1 - pausa
    if p > ini:
        q = (p - ini) / pausa
        n = 3 - int(q * 3)
        sub = (q * 3) % 1
        cx, cy = W / 2, 1450
        d.ellipse([cx - 110, cy - 110, cx + 110, cy + 110], fill=(10, 10, 30, 230))
        d.arc([cx - 110, cy - 110, cx + 110, cy + 110], -90, -90 + 360 * (1 - sub), fill=AMARILLO, width=14)
        texto(d, (cx, cy), str(max(n, 1)), int(130 * (1.3 - 0.3 * eo(sub * 3))), BLANCO)


def esc_respuesta(frame, p, ctx):
    frame.alpha_composite(degradado((40, 10, 80), (110, 40, 170)))
    d = ImageDraw.Draw(frame, "RGBA")
    texto(d, (W / 2, 520), "RESPUESTA", 70, AMARILLO, stroke=6)
    opciones(d, p, True)
    if p > 0.35:
        k = eo(cl((p - 0.35) / 0.3))
        # barra del espectro con la sensibilidad del ojo
        x0, x1, y = 120, W - 120, 1440
        for i in range(x1 - x0):
            t = i / (x1 - x0)
            c = COLORES[::-1][min(6, int(t * 7))]
            h = 90 * math.exp(-((t - 0.55) / 0.22) ** 2) * k
            d.line([(x0 + i, y), (x0 + i, y - 20 - h)], fill=c + (255,))
        texto(d, (W / 2, y + 50), "lo que mejor ven tus ojos", 38, BLANCO, fuente=XBOLD)


def esc_atardecer(frame, p, ctx):
    a = eo(cl(p / 0.8))
    top = mezcla((30, 110, 230), (60, 20, 90), a)
    bot = mezcla((160, 215, 255), (255, 120, 40), a)
    frame.alpha_composite(degradado(top, bot))
    sy = 500 + 820 * a
    sol(frame, W / 2, sy, 80)
    d = ImageDraw.Draw(frame, "RGBA")
    d.rectangle([0, 1330, W, H], fill=(25, 12, 30, 255))
    for i in range(14):
        x = i * 90 + 20
        d.polygon([(x, 1330), (x + 45, 1330 - 40 - (i * 37) % 60), (x + 90, 1330)], fill=(25, 12, 30, 255))
    if p > 0.2:
        k = eo(cl((p - 0.2) / 0.3))
        # camino corto (mediodía) vs largo (atardecer)
        d.line([(300, 1320), (300, 1320 - 260 * k)], fill=(255, 255, 255, 230), width=10)
        texto(d, (300, 1320 - 300 * k), "mediodía", 46, BLANCO, fuente=XBOLD, stroke=4)
        d.line([(500, 1320), (500 + 520 * k, 1320 - 200 * k)], fill=(255, 190, 90, 255), width=10)
        texto(d, (780, 1320 - 250 * k), "atardecer: más aire", 46, AMARILLO, fuente=XBOLD, stroke=4)
    texto(d, (W / 2, 360), "ATARDECER", 96, BLANCO, stroke=7)


def esc_marte(frame, p, ctx):
    k = eo(cl(p / 0.25))
    frame.alpha_composite(degradado(mezcla((60, 20, 90), (150, 95, 70), k), mezcla((255, 120, 40), (215, 165, 120), k)))
    d = ImageDraw.Draw(frame, "RGBA")
    sy = 1080 + 120 * eo(cl((p - 0.35) / 0.6))
    if p > 0.3:
        frame.alpha_composite(GLOW_AZUL, (int(W / 2 - GLOW_AZUL.width / 2), int(sy - GLOW_AZUL.height / 2)))
        g2 = GLOW_AZUL.resize((GLOW_AZUL.width * 2, GLOW_AZUL.height * 2))
        a = cl((p - 0.3) / 0.3)
        g2.putalpha(g2.getchannel("A").point(lambda v: int(v * 0.6 * a)))
        frame.alpha_composite(g2, (int(W / 2 - g2.width / 2), int(sy - g2.height / 2)))
    d.ellipse([W / 2 - 40, sy - 40, W / 2 + 40, sy + 40], fill=(235, 245, 255))
    d.rectangle([0, 1300, W, H], fill=(110, 45, 25, 255))
    for i in range(8):
        x = i * 150
        d.ellipse([x - 120, 1250 + (i % 3) * 20, x + 180, 1380], fill=(95, 38, 22, 255))
    texto(d, (W / 2, 420), "EN MARTE", 110, BLANCO, stroke=8)
    if p > 0.45:
        kk = eb(cl((p - 0.45) / 0.2))
        img = Image.new("RGBA", (W, 200), (0, 0, 0, 0))
        pildora(ImageDraw.Draw(img), W / 2, 100, "atardeceres AZULES", 64, (40, 110, 255), BLANCO)
        img = img.resize((W, int(200 * max(kk, 0.05))))
        frame.alpha_composite(img, (0, 560))


def esc_cta(frame, p, ctx):
    frame.alpha_composite(degradado((10, 20, 50), (30, 80, 170)))
    d = ImageDraw.Draw(frame, "RGBA")
    k = eb(cl(p / 0.2))
    texto(d, (W / 2, 560), "¿ACERTASTE?", int(110 * max(k, 0.05)), BLANCO, stroke=8)
    for i, l in enumerate("AB"):
        kk = eb(cl((p - 0.1 - i * 0.08) / 0.2))
        cx = W / 2 - 170 + i * 340
        r = 120 * kk
        d.ellipse([cx - r, 820 - r, cx + r, 820 + r], fill=AMARILLO if i == 0 else BLANCO)
        texto(d, (cx, 820), l, int(140 * max(kk, 0.05)), (20, 20, 40))
    texto(d, (W / 2, 1010), "Coméntalo abajo", 54, BLANCO, fuente=XBOLD, stroke=5)
    # botón seguir que se pulsa
    pulsado = p > 0.7
    bw, bh, by = 560, 130, 1230
    col = (60, 60, 80) if pulsado else (255, 40, 60)
    d.rounded_rectangle([W / 2 - bw / 2, by, W / 2 + bw / 2, by + bh], 65, fill=col)
    texto(d, (W / 2, by + bh / 2), "SIGUIENDO" if pulsado else "SEGUIR", 58, BLANCO)
    if 0.5 < p < 0.85:
        q = eo(cl((p - 0.5) / 0.2))
        fx, fy = W / 2 + 300 - 220 * q, by + 420 - 340 * q
        tap = cl((p - 0.68) / 0.06)
        r = 46 - 12 * math.sin(math.pi * tap)
        d.ellipse([fx - r, fy - r, fx + r, fy + r], fill=(255, 255, 255, 210), outline=AMARILLO, width=6)


FUNC = {"gancho": esc_gancho, "prisma": esc_prisma, "dispersion": esc_dispersion, "quiz": esc_quiz,
        "respuesta": esc_respuesta, "atardecer": esc_atardecer, "marte": esc_marte, "cta": esc_cta}


def main():
    segs, pcms, t = [], [], 0.0
    for e in ESCENAS:
        mp3, pal = asyncio.run(gs._tts(e["voz"], "es-ES-AlvaroNeural", "+10%", "+0Hz"))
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

    def poner(snd, seg, g=1.0):
        i0 = max(0, int(seg * SR))
        s = snd[: max(0, len(sfx) - i0)]
        sfx[i0:i0 + len(s)] += s * g

    tic = gs.pop()
    for s in segs[1:]:
        poner(gs.whoosh(), s["ini"] - 0.15, 0.6)
    for s in segs:
        for q in s.get("pops", []):
            poner(tic, s["ini"] + q * (s["fin"] - s["ini"]), 1.2)
        if s.get("pausa"):
            for i in range(3):
                poner(tic, s["fin"] - s["pausa"] + i * s["pausa"] / 3, 1.6)
    mus = gs.musica(len(voz) / SR + 0.1)[: len(voz)]
    mezclado = np.clip(voz + sfx + mus, -1, 1)
    wav = SALIDA / "cielo.wav"
    with wave.open(str(wav), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes((mezclado * 32767).astype(np.int16).tobytes())

    mp4 = SALIDA / "cielo_azul.mp4"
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
        FUNC[s["tipo"]](frame, p, ctx)
        cabecera(frame, tt / total)
        subtitulo(frame, s["pal"], tt)
        ff.stdin.write(frame.convert("RGB").tobytes())
    ff.stdin.close()
    ff.wait()
    wav.unlink()
    print("Listo:", mp4)


if __name__ == "__main__":
    os.environ.setdefault("SSL_CERT_FILE", "/root/.ccr/ca-bundle.crt")
    main()
