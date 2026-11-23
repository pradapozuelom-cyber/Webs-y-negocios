#!/usr/bin/env python3
"""Vídeo de presentación "definitivo" de Manuel: estilo pantalla de móvil interactiva
(texto que se escribe, notificaciones, scroll tipo TikTok, toque en la web, chat de WhatsApp).

Uso:
    python3 shorts/generar_definitivo.py
"""
import asyncio
import math
import os
import subprocess
import sys
import wave
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

sys.path.insert(0, str(Path(__file__).parent))
import generar_short as gs  # noqa: E402

W, H, FPS, SR = 1080, 1920, 30, gs.SR
AQUI = Path(__file__).parent
SALIDA = AQUI / "salida"

TINTA = (14, 14, 20)
CREMA = (255, 244, 230)
CORAL = (255, 90, 78)
MENTA = (37, 211, 102)
GRIS = (150, 150, 165)
BLACK = "/usr/share/fonts/opentype/inter/Inter-Black.otf"
XBOLD = "/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf"
SEMI = "/usr/share/fonts/opentype/inter/Inter-SemiBold.otf"
_f = {}


def F(p, s):
    s = max(8, int(s))
    if (p, s) not in _f:
        _f[(p, s)] = ImageFont.truetype(p, s)
    return _f[(p, s)]


def eo(x):
    return gs.ease_out(x)


def eb(x):
    return gs.ease_out_back(x)


def cl(x):
    return max(0.0, min(1.0, x))


# ------------------------------------------------------------------ guion
ESCENAS = [
    {"tipo": "intro", "voz": "Hola, soy Manuel."},
    {"tipo": "slam", "palabras": ["Hago que", "tu negocio", "SE VEA."],
     "voz": "Y me dedico a una cosa: hacer que tu negocio se vea."},
    {"tipo": "redes", "voz": "Porque hoy, tus clientes te buscan en el móvil. Y si no te encuentran, se van a otro sitio.",
     "pops": [0.35, 0.55, 0.75]},
    {"tipo": "scroll", "voz": "Por eso te hago vídeos como estos: con voz, música y subtítulos, listos para Instagram y TikTok.",
     "pops": [0.5]},
    {"tipo": "web", "voz": "Y tu página web, para que te encuentren en Google y te pidan cita con un solo toque.",
     "pops": [0.55, 0.72]},
    {"tipo": "check", "voz": "Tú solo me mandas unas fotos. Yo me encargo de todo lo demás.", "pops": [0.15, 0.6]},
    {"tipo": "cta", "voz": "Escríbeme, y te hago un vídeo de muestra de tu negocio. Gratis.", "pops": [0.12, 0.55]},
]


# ------------------------------------------------------------------ utilidades de dibujo
def fondo(t):
    """Fondo tinta con rejilla de puntos que se desplaza."""
    img = Image.new("RGB", (W, H), TINTA)
    d = ImageDraw.Draw(img)
    off = (t * 18) % 60
    for y in range(-60, H + 60, 60):
        for x in range(0, W + 60, 60):
            d.ellipse([x - 2, y + off - 2, x + 2, y + off + 2], fill=(38, 38, 50))
    return img.convert("RGBA")


def centro(d, cx, cy, txt, f, fill):
    d.text((cx, cy), txt, font=f, fill=fill, anchor="mm")


def cabecera(frame, progreso):
    d = ImageDraw.Draw(frame, "RGBA")
    d.rounded_rectangle([60, 70, W - 60, 78], 4, fill=(45, 45, 60))
    d.rounded_rectangle([60, 70, 60 + max(8, (W - 120) * progreso), 78], 4, fill=CORAL)
    d.ellipse([60, 110, 120, 170], fill=CORAL)
    centro(d, 90, 140, "M", F(BLACK, 34), TINTA)
    d.text((138, 106), "Manuel", font=F(BLACK, 40), fill=CREMA)
    d.text((138, 152), "vídeos · webs · redes", font=F(SEMI, 28), fill=GRIS)


def subtitulo(frame, palabras, t):
    """Frase corta en una píldora abajo (no karaoke). `palabras` = palabras de la escena actual."""
    if not palabras:
        return
    act = None
    for i, (a, b, _) in enumerate(palabras):
        if a <= t:
            act = i
    if act is None or t > palabras[-1][1] + 0.5:
        return
    ini = (act // 4) * 4
    if len(palabras) - ini <= 1 and ini >= 4:
        ini -= 4
    txt = " ".join(p[2] for p in palabras[ini:ini + 5 if len(palabras) - ini == 5 else ini + 4])
    d = ImageDraw.Draw(frame, "RGBA")
    f = F(XBOLD, 46)
    tw = d.textlength(txt, font=f)
    if tw > W - 140:
        f = F(XBOLD, 46 * (W - 140) / tw)
        tw = d.textlength(txt, font=f)
    y = 1700
    d.rounded_rectangle([W / 2 - tw / 2 - 34, y - 42, W / 2 + tw / 2 + 34, y + 42], 42, fill=(255, 255, 255, 235))
    centro(d, W / 2, y, txt, f, TINTA)


PW, PH = 560, 1000
PX, PY = (W - PW) // 2, 300


def movil(frame, pantalla, k=1.0, dy=0):
    """Dibuja un móvil con la pantalla dada (RGB/RGBA de PWxPH). k = escala de entrada."""
    marco = Image.new("RGBA", (PW + 36, PH + 36), (0, 0, 0, 0))
    d = ImageDraw.Draw(marco)
    d.rounded_rectangle([0, 0, PW + 36, PH + 36], 70, fill=(5, 5, 8, 255))
    d.rounded_rectangle([2, 2, PW + 34, PH + 34], 68, outline=(70, 70, 90, 255), width=3)
    m = Image.new("L", (PW, PH), 0)
    ImageDraw.Draw(m).rounded_rectangle([0, 0, PW, PH], 54, fill=255)
    marco.paste(pantalla.convert("RGB"), (18, 18), m)
    d.rounded_rectangle([(PW + 36) // 2 - 64, 34, (PW + 36) // 2 + 64, 62], 14, fill=(5, 5, 8, 255))
    if k != 1:
        marco = marco.resize((max(1, int(marco.width * k)), max(1, int(marco.height * k))), Image.BILINEAR)
    x = (W - marco.width) // 2
    y = PY - 18 + (PH + 36 - marco.height) // 2 + int(dy)
    sombra = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(sombra).rounded_rectangle([x + 10, y + 40, x + marco.width + 10, y + marco.height + 40], 70, fill=(0, 0, 0, 150))
    frame.alpha_composite(sombra.filter(ImageFilter.GaussianBlur(28)))
    frame.alpha_composite(marco, (x, y))
    return x + 18 * k, y + 18 * k, k


class Clip:
    def __init__(self, ruta, inicio, w, h):
        self.w, self.h = w, h
        self.p = subprocess.Popen(["ffmpeg", "-v", "quiet", "-ss", str(inicio), "-i", str(ruta), "-an",
                                   "-vf", f"fps={FPS},scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h}",
                                   "-f", "rawvideo", "-pix_fmt", "rgb24", "pipe:1"], stdout=subprocess.PIPE)
        self.last = Image.new("RGB", (w, h))

    def next(self):
        b = self.p.stdout.read(self.w * self.h * 3)
        if len(b) == self.w * self.h * 3:
            self.last = Image.frombytes("RGB", (self.w, self.h), b)
        return self.last

    def close(self):
        try:
            self.p.kill()
        except Exception:
            pass


def miniatura(ruta, seg, w, h):
    p = subprocess.run(["ffmpeg", "-v", "quiet", "-ss", str(seg), "-i", str(ruta), "-frames:v", "1",
                        "-vf", f"scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h}",
                        "-f", "rawvideo", "-pix_fmt", "rgb24", "pipe:1"], capture_output=True)
    return Image.frombytes("RGB", (w, h), p.stdout)


def corazon(d, cx, cy, s, fill):
    d.ellipse([cx - s, cy - s * 0.8, cx, cy + s * 0.2], fill=fill)
    d.ellipse([cx, cy - s * 0.8, cx + s, cy + s * 0.2], fill=fill)
    d.polygon([(cx - s * 0.97, cy - 0.1 * s), (cx + s * 0.97, cy - 0.1 * s), (cx, cy + s * 1.05)], fill=fill)


def burbuja(d, x, y, w, txt, f, mia, alpha=255):
    lineas, cur = [], ""
    for p in txt.split():
        if d.textlength((cur + " " + p).strip(), font=f) < w - 48:
            cur = (cur + " " + p).strip()
        else:
            lineas.append(cur)
            cur = p
    lineas.append(cur)
    lh = f.size * 1.3
    h = len(lineas) * lh + 34
    bw = max(d.textlength(l, font=f) for l in lineas) + 48
    x0 = x + w - bw if mia else x
    col = (220, 248, 198, alpha) if mia else (255, 255, 255, alpha)
    d.rounded_rectangle([x0, y, x0 + bw, y + h], 26, fill=col)
    for i, l in enumerate(lineas):
        d.text((x0 + 24, y + 17 + i * lh), l, font=f, fill=(20, 20, 20, alpha))
    return h


# ------------------------------------------------------------------ escenas
def esc_intro(frame, p, dur, ctx):
    d = ImageDraw.Draw(frame, "RGBA")
    txt = "Hola, soy Manuel"
    n = int(len(txt) * cl(p / 0.55))
    f = F(BLACK, 120)
    if d.textlength(txt, font=f) > W - 140:
        f = F(BLACK, 120 * (W - 140) / d.textlength(txt, font=f))
    vis = txt[:n]
    tw = d.textlength(txt, font=f)
    x0 = W / 2 - tw / 2
    d.text((x0, 760), vis, font=f, fill=CREMA)
    cx = x0 + d.textlength(vis, font=f) + 8
    if int(ctx["t"] * 2.5) % 2 == 0 or p < 0.55:
        d.rectangle([cx, 770, cx + 12, 900], fill=CORAL)
    if p > 0.55:
        k = eb((p - 0.55) / 0.25)
        f2 = F(XBOLD, 48 * max(k, 0.1))
        lab = "vídeos · webs · redes"
        tw = d.textlength(lab, font=f2)
        d.rounded_rectangle([W / 2 - tw / 2 - 40, 990, W / 2 + tw / 2 + 40, 990 + 96 * k], 48, fill=CORAL)
        centro(d, W / 2, 990 + 48 * k, lab, f2, TINTA)


def esc_slam(frame, p, dur, ctx):
    pal = ctx["esc"]["palabras"]
    d = ImageDraw.Draw(frame, "RGBA")
    n = len(pal)
    ult = pal[-1]
    t_ult = (n - 1) / n
    if p > t_ult:
        k = cl((p - t_ult) / 0.08)
        d.rectangle([0, 0, W, H], fill=CORAL + (int(255 * k),))
    for i, w in enumerate(pal):
        ti = i / n
        if p < ti:
            continue
        k = eo((p - ti) / 0.12)
        es_ult = i == n - 1
        size = 150 if es_ult else 110
        s = size * (1.8 - 0.8 * k)
        col = TINTA if (p > t_ult and es_ult) else (CREMA if not (p > t_ult) else TINTA)
        y = 640 + i * 190 + (60 if es_ult else 0)
        img = Image.new("RGBA", (W, 300), (0, 0, 0, 0))
        ImageDraw.Draw(img).text((W / 2, 150), w, font=F(BLACK, s), fill=col + (int(255 * k),), anchor="mm")
        frame.alpha_composite(img, (0, int(y - 150)))


def pantalla_perfil(p, ctx):
    scr = Image.new("RGBA", (PW, PH), (250, 250, 252, 255))
    d = ImageDraw.Draw(scr)
    d.text((PW / 2, 60), "tu_negocio", font=F(XBOLD, 30), fill=(20, 20, 20), anchor="mm")
    d.ellipse([40, 110, 170, 240], fill=CORAL)
    d.text((105, 175), "TN", font=F(BLACK, 46), fill=(255, 255, 255), anchor="mm")
    seg = int(25 + 1223 * eo(cl((p - 0.25) / 0.6)))
    likes = int(80 + 4100 * eo(cl((p - 0.25) / 0.6)))
    for i, (num, lab) in enumerate([("12", "posts"), (f"{seg:,}".replace(",", "."), "seguidores"),
                                     (f"{likes:,}".replace(",", "."), "me gusta")]):
        cx = 250 + i * 110
        d.text((cx, 160), num, font=F(BLACK, 30), fill=(20, 20, 20), anchor="mm")
        d.text((cx, 198), lab, font=F(SEMI, 17), fill=(110, 110, 120), anchor="mm")
    d.rounded_rectangle([40, 270, PW - 40, 330], 14, fill=(0, 149, 246))
    d.text((PW / 2, 300), "Seguir", font=F(XBOLD, 26), fill=(255, 255, 255), anchor="mm")
    tw = (PW - 6) // 3
    for i, th in enumerate(ctx["thumbs"]):
        x = (i % 3) * (tw + 3)
        y = 360 + (i // 3) * (int(tw * 1.33) + 3)
        scr.paste(th.resize((tw, int(tw * 1.33))), (x, y))
    # notificaciones
    notis = [("Nuevo mensaje", "¿Tenéis hueco mañana por la tarde?"),
             ("+25 seguidores", "Tu vídeo está gustando"),
             ("Nueva cita", "Sábado 11:30 · confirmada")]
    for i, (tit, sub) in enumerate(notis):
        ti = 0.33 + i * 0.2
        if p < ti:
            continue
        k = eb((p - ti) / 0.12)
        y = int(-150 + (40 + i * 128) * k + 150 * k) - 150 * (1 - k)
        y = 20 + i * 128 - int((1 - k) * 160)
        n = Image.new("RGBA", (PW - 40, 112), (0, 0, 0, 0))
        dn = ImageDraw.Draw(n)
        dn.rounded_rectangle([0, 0, PW - 40, 112], 26, fill=(245, 245, 248, 245), outline=(220, 220, 228), width=2)
        dn.rounded_rectangle([18, 22, 86, 90], 16, fill=CORAL if i != 1 else MENTA)
        dn.text((52, 56), "!" if i == 0 else ("+" if i == 1 else "OK"), font=F(BLACK, 40), fill=(255, 255, 255), anchor="mm")
        dn.text((104, 24), tit, font=F(XBOLD, 24), fill=(20, 20, 20))
        dn.text((104, 60), sub, font=F(SEMI, 20), fill=(90, 90, 100))
        scr.alpha_composite(n, (20, y))
    return scr


def esc_redes(frame, p, dur, ctx):
    k = eb(cl(p / 0.15))
    movil(frame, pantalla_perfil(p, ctx), 0.75 + 0.25 * k)


def iconos_tiktok(scr, liked):
    d = ImageDraw.Draw(scr)
    x = PW - 60
    corazon(d, x, 560, 28, CORAL if liked else (255, 255, 255))
    d.text((x, 610), "2,4K" if liked else "2,3K", font=F(XBOLD, 20), fill=(255, 255, 255), anchor="mm")
    d.ellipse([x - 28, 650, x + 28, 700], fill=(255, 255, 255))
    d.text((x, 728), "187", font=F(XBOLD, 20), fill=(255, 255, 255), anchor="mm")
    d.polygon([(x - 26, 790), (x + 26, 770), (x + 26, 810)], fill=(255, 255, 255))
    d.text((x, 840), "Compartir", font=F(XBOLD, 16), fill=(255, 255, 255), anchor="mm")


def esc_scroll(frame, p, dur, ctx):
    a, b = ctx["clipA"].next(), ctx["clipB"].next()
    scr = Image.new("RGBA", (PW, PH))
    sw = eo(cl((p - 0.45) / 0.12))  # deslizamiento
    off = int(-PH * sw)
    scr.paste(a, (0, off))
    scr.paste(b, (0, off + PH))
    iconos_tiktok(scr, liked=p > 0.5 + 0.02)
    k = eb(cl(p / 0.12))
    x, y, kk = movil(frame, scr, 0.8 + 0.2 * k)
    d = ImageDraw.Draw(frame, "RGBA")
    # dedo que desliza
    if 0.36 < p < 0.6:
        q = cl((p - 0.38) / 0.16)
        fy = 1150 - 500 * eo(q)
        a_ = int(200 * (1 - abs(q - 0.5) * 2) + 55)
        d.ellipse([W / 2 + 60 - 45, fy - 45, W / 2 + 60 + 45, fy + 45], fill=(255, 255, 255, a_), outline=CORAL, width=6)
    etiqueta = "Tiendas" if p < 0.5 else "Gimnasios"
    f = F(BLACK, 40)
    tw = d.textlength(etiqueta, font=f)
    d.rounded_rectangle([W / 2 - tw / 2 - 30, 1360, W / 2 + tw / 2 + 30, 1430], 35, fill=CORAL)
    centro(d, W / 2, 1395, etiqueta, f, TINTA)


def pantalla_web(p, ctx):
    web = ctx["web"]
    scr = Image.new("RGBA", (PW, PH), (246, 243, 238, 255))
    k = PW / web.width
    im = web.resize((PW, int(web.height * k)), Image.LANCZOS)
    scr.paste(im, (0, 50))
    return scr, k


def pantalla_chat(p, ctx, mensajes, cabecera_txt):
    scr = Image.new("RGBA", (PW, PH), (236, 229, 221, 255))
    d = ImageDraw.Draw(scr)
    d.rectangle([0, 0, PW, 150], fill=(7, 94, 84))
    d.ellipse([28, 66, 92, 130], fill=CORAL)
    d.text((60, 98), cabecera_txt[0][0], font=F(BLACK, 30), fill=TINTA, anchor="mm")
    d.text((110, 72), cabecera_txt, font=F(XBOLD, 28), fill=(255, 255, 255))
    d.text((110, 108), "en línea", font=F(SEMI, 20), fill=(200, 230, 220))
    y = 190
    for (ti, txt, mia) in mensajes:
        if p < ti:
            if p > ti - 0.12 and not mia:
                # escribiendo...
                d.rounded_rectangle([24, y, 140, y + 60], 26, fill=(255, 255, 255))
                for j in range(3):
                    yy = y + 30 + math.sin(ctx["t"] * 10 + j) * 5
                    d.ellipse([50 + j * 26 - 7, yy - 7, 50 + j * 26 + 7, yy + 7], fill=(150, 150, 150))
            break
        h = burbuja(d, 24, y, PW - 48, txt, F(SEMI, 26), mia)
        y += h + 18
    return scr


def esc_web(frame, p, dur, ctx):
    if p < 0.62:
        scr, k = pantalla_web(p, ctx)
    else:
        scr = pantalla_chat(1, ctx, [(0, "Hola, ¿tenéis cita para mañana?", True)], "Tu negocio")
    kk = eb(cl(p / 0.12))
    x, y, km = movil(frame, scr, 0.8 + 0.2 * kk)
    d = ImageDraw.Draw(frame, "RGBA")
    # dedo va al botón y toca
    bx = x + (PW * 0.30) * km
    by = y + (50 + 287 * (PW / ctx["web"].width)) * km
    if 0.25 < p < 0.66:
        q = eo(cl((p - 0.25) / 0.25))
        fx = W / 2 + 250 * (1 - q) - (W / 2 - bx) * q
        fy = 1300 * (1 - q) + by * q
        tap = cl((p - 0.53) / 0.06)
        r = 42 - 10 * math.sin(math.pi * tap)
        d.ellipse([fx - r, fy - r, fx + r, fy + r], fill=(255, 255, 255, 200), outline=CORAL, width=6)
        if 0.53 < p < 0.66:
            rr = 40 + 160 * cl((p - 0.53) / 0.12)
            d.ellipse([fx - rr, fy - rr, fx + rr, fy + rr], outline=CORAL + (int(255 * (1 - cl((p - 0.53) / 0.12))),), width=6)
    lab = "Tu página web" if p < 0.62 else "Te piden cita al momento"
    f = F(BLACK, 40)
    tw = d.textlength(lab, font=f)
    d.rounded_rectangle([W / 2 - tw / 2 - 30, 1360, W / 2 + tw / 2 + 30, 1430], 35, fill=CORAL)
    centro(d, W / 2, 1395, lab, f, TINTA)


def esc_check(frame, p, dur, ctx):
    d = ImageDraw.Draw(frame, "RGBA")
    filas = [("Tú", "me mandas unas fotos", 0.1), ("Yo", "todo lo demás", 0.55)]
    sub = ["Guion · voz · música · montaje", "Web · textos · publicación"]
    for i, (quien, que, ti) in enumerate(filas):
        if p < ti:
            continue
        k = eo((p - ti) / 0.15)
        y = 620 + i * 380
        x = 90 - (1 - k) * 200
        a = int(255 * k)
        card = Image.new("RGBA", (W - 180, 300), (0, 0, 0, 0))
        dc = ImageDraw.Draw(card)
        dc.rounded_rectangle([0, 0, W - 180, 300], 40, fill=(28, 28, 38, a))
        dc.text((50, 40), quien, font=F(BLACK, 90), fill=(CORAL if i else CREMA) + (a,))
        dc.text((50, 150), que, font=F(XBOLD, 54), fill=CREMA + (a,))
        if i == 1:
            dc.text((50, 225), sub[1] if p > 0.8 else sub[0], font=F(SEMI, 32), fill=GRIS + (a,))
        kc = eb(cl((p - ti - 0.1) / 0.15))
        r = 56 * kc
        cx, cy = W - 180 - 100, 110
        dc.ellipse([cx - r, cy - r, cx + r, cy + r], fill=MENTA + (a,))
        if kc > 0.3:
            dc.line([(cx - 24, cy + 2), (cx - 6, cy + 22), (cx + 28, cy - 20)], fill=(255, 255, 255, a), width=12, joint="curve")
        frame.alpha_composite(card, (int(x), y))


def esc_cta(frame, p, dur, ctx):
    msgs = [(0.08, "Hola Manuel, ¿me haces un vídeo de muestra de mi negocio?", True),
            (0.45, "¡Claro! Mándame unas fotos y te lo preparo. Es gratis.", False)]
    scr = pantalla_chat(p, ctx, msgs, "Manuel")
    k = eb(cl(p / 0.12))
    movil(frame, scr, (0.8 + 0.2 * k) * 0.92, dy=-40)
    d = ImageDraw.Draw(frame, "RGBA")
    if p > 0.62:
        kk = eb((p - 0.62) / 0.2)
        f = F(BLACK, int(84 * max(kk, 0.1)))
        txt = "644 168 165"
        tw = d.textlength(txt, font=f)
        d.rounded_rectangle([W / 2 - tw / 2 - 50, 1330, W / 2 + tw / 2 + 50, 1330 + 130 * kk], 65, fill=MENTA)
        centro(d, W / 2, 1330 + 65 * kk, txt, f, TINTA)
        f2 = F(XBOLD, 34)
        centro(d, W / 2, 1500, "Escríbeme por WhatsApp", f2, CREMA)


FUNC = {"intro": esc_intro, "slam": esc_slam, "redes": esc_redes, "scroll": esc_scroll,
        "web": esc_web, "check": esc_check, "cta": esc_cta}


def main():
    voz_id = "es-ES-AlvaroNeural"
    segs, pcms, t = [], [], 0.0
    for e in ESCENAS:
        mp3, pal = asyncio.run(gs._tts(e["voz"], voz_id, "+6%", "+0Hz"))
        pcm = gs.mp3_a_pcm(mp3)
        nz = np.nonzero(np.abs(pcm) > 0.01)[0]
        pcm = pcm[: nz[-1] + int(0.05 * SR)] if len(nz) else pcm
        extra = 0.9 if e["tipo"] in ("cta", "intro") else 0.3
        dur = len(pcm) / SR + extra
        segs.append({"esc": e, "ini": t, "fin": t + dur, "pal": [(t + a, t + b, w) for a, b, w in pal]})
        pcms.append(np.concatenate([pcm, np.zeros(int(dur * SR) - len(pcm), np.float32)]))
        t += dur
        print(f"  {e['tipo']}: {dur:.1f}s")
    total = t + 0.6
    voz = np.concatenate(pcms + [np.zeros(int(0.6 * SR), np.float32)])
    voz = voz / (np.abs(voz).max() + 1e-6) * 0.92
    sfx = np.zeros_like(voz)

    def poner(snd, seg, g=1.0):
        i0 = max(0, int(seg * SR))
        s = snd[: max(0, len(sfx) - i0)]
        sfx[i0:i0 + len(s)] += s * g

    for s in segs[1:]:
        poner(gs.whoosh(), s["ini"] - 0.15, 0.6)
    for s in segs:
        for q in s["esc"].get("pops", []):
            poner(gs.pop(), s["ini"] + q * (s["fin"] - s["ini"]), 1.2)
    mezcla = np.clip(voz + sfx + gs.musica(len(voz) / SR + 0.1)[: len(voz)] * 1.1, -1, 1)
    wav = SALIDA / "definitivo.wav"
    with wave.open(str(wav), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes((mezcla * 32767).astype(np.int16).tobytes())

    ctx = {"web": Image.open(AQUI / "web_demo.png").convert("RGB"),
           "thumbs": [miniatura(SALIDA / "salero_novedades_invierno.mp4", s, 300, 400) for s in (3.5, 9, 13)]
           + [miniatura(SALIDA / "fili_muestra.mp4", s, 300, 400) for s in (4, 9, 14)]}
    todas = [p for s in segs for p in s["pal"]]
    mp4 = SALIDA / "manuel_presentacion.mp4"
    ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                           "-r", str(FPS), "-i", "pipe:0", "-i", str(wav), "-c:v", "libx264", "-preset", "medium",
                           "-crf", "19", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-shortest",
                           "-movflags", "+faststart", str(mp4)], stdin=subprocess.PIPE)
    for fi in range(int(total * FPS)):
        tt = fi / FPS
        s = next((x for x in segs if x["ini"] <= tt < x["fin"]), segs[-1])
        p = (tt - s["ini"]) / (s["fin"] - s["ini"])
        ctx["t"], ctx["esc"] = tt, s["esc"]
        if s["esc"]["tipo"] == "scroll" and "clipA" not in ctx:
            ctx["clipA"] = Clip(SALIDA / "salero_novedades_invierno.mp4", 3.2, PW, PH)
            ctx["clipB"] = Clip(SALIDA / "fili_muestra.mp4", 3.5, PW, PH)
        frame = fondo(tt)
        FUNC[s["esc"]["tipo"]](frame, min(p, 1.0), s["fin"] - s["ini"], ctx)
        if s["esc"]["tipo"] not in ("intro", "slam"):
            cabecera(frame, tt / total)
        subtitulo(frame, s["pal"], tt)
        ff.stdin.write(frame.convert("RGB").tobytes())
    ff.stdin.close()
    ff.wait()
    for c in ("clipA", "clipB"):
        if c in ctx:
            ctx[c].close()
    wav.unlink()
    print("Listo:", mp4)


if __name__ == "__main__":
    os.environ.setdefault("SSL_CERT_FILE", "/root/.ccr/ca-bundle.crt")
    main()
