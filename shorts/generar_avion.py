#!/usr/bin/env python3
"""Short: ¿Qué pasa si intentas abrir la puerta de un avión en pleno vuelo? (con Palito).

Uso:
    python3 shorts/generar_avion.py            # vídeo completo
    python3 shorts/generar_avion.py 1.0 5.5    # fotogramas de prueba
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
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(Path(__file__).parent))
import generar_short as gs  # noqa: E402
import generar_cielo as gc  # noqa: E402
from generar_cielo import AMARILLO, BLANCO, BLACK, XBOLD, F, cabecera, cl, eb, eo, pildora, subtitulo, texto  # noqa: E402
import generar_stickman as st  # noqa: E402
from generar_stickman import W, H, FPS, SR, SALIDA, NEGRO, camara, sello, stick, tpal, vineta  # noqa: E402
from generar_palito2 import VOZ_N, VOZ_P, burbuja_palito  # noqa: E402
from generar_rayo import tachar, flash, coche  # noqa: E402

ESCENAS = [
    {"tipo": "gancho", "lineas": [("N", "Palito está a once mil metros de altura… y quiere abrir la puerta del avión.")]},
    {"tipo": "tira", "lineas": [("P", "¡Ábrete, hombre!"),
                                ("N", "Tira con todas sus fuerzas… y la puerta no se mueve ni un milímetro.")]},
    {"tipo": "presion", "lineas": [("N", "Porque dentro del avión hay mucho más aire apretado que fuera. Y ese aire empuja la puerta con unas diez toneladas. Como siete coches encima.")]},
    {"tipo": "tapon", "lineas": [("N", "Además, la puerta es como un tapón: es más grande que el hueco. Para abrirla, primero hay que meterla hacia dentro… contra esas diez toneladas.")]},
    {"tipo": "cierre", "lineas": [("N", "Y por si acaso: fuera hay cincuenta grados bajo cero."),
                                  ("P", "Vale, vale… me siento."),
                                  ("N", "Sígueme para ver qué le pasa a Palito mañana. Esto es lo último… y ya.")]},
]

SUELO_A = 1470
FONDOS = {}
DOOR = (700, 560, 1010, SUELO_A)  # x0, y0, x1, y1 de la puerta
MANILLA = (760, 1000)


# ------------------------------------------------------------------ fondos
def fondo_cabina():
    img = st.grad((238, 240, 246), (205, 210, 222))
    d = ImageDraw.Draw(img, "RGBA")
    # techo y portaequipajes
    d.rectangle([0, 0, W, 300], fill=(222, 226, 236))
    d.rounded_rectangle([-40, 300, 640, 450], 40, fill=(245, 246, 250), outline=(180, 186, 200), width=4)
    d.line([(-40, 420), (640, 420)], fill=(180, 186, 200), width=3)
    for x in range(80, 640, 26):
        d.ellipse([x, 455, x + 10, 465], fill=(150, 156, 170))
    # suelo
    d.rectangle([0, SUELO_A, W, H], fill=(52, 62, 98))
    for x in range(-200, W, 60):
        d.line([(x, SUELO_A), (x + 200, H)], fill=(60, 72, 112), width=4)
    # marco de la puerta
    x0, y0, x1, y1 = DOOR
    d.rounded_rectangle([x0 - 34, y0 - 34, x1 + 34, y1], 70, fill=(175, 182, 196))
    d.rounded_rectangle([x0 - 14, y0 - 14, x1 + 14, y1], 60, fill=(120, 128, 146))
    # cartel salida
    d.rounded_rectangle([x0 + 40, y0 - 150, x1 - 40, y0 - 70], 14, fill=(20, 150, 70))
    d.text(((x0 + x1) / 2, y0 - 110), "SALIDA", font=F(BLACK, 44), fill=BLANCO, anchor="mm")
    return img


def ventanilla(d, cx, cy, t, rx=70, ry=95, hielo=0.0):
    d.ellipse([cx - rx - 16, cy - ry - 16, cx + rx + 16, cy + ry + 16], fill=(225, 228, 236), outline=(170, 176, 190), width=4)
    d.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=(110, 170, 240))
    rnd = random.Random(int(cx))
    for i in range(3):
        bx = cx - rx + ((rnd.uniform(0, 300) - t * 260) % 300) - 60
        by = cy + rnd.uniform(-40, 60)
        d.ellipse([bx - 50, by - 18, bx + 50, by + 18], fill=(255, 255, 255, 230))
    if hielo > 0:
        d.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], outline=(230, 245, 255, int(255 * hielo)), width=int(26 * hielo))


def puerta(fr, t, temblor=0.0, alarma=0.0):
    x0, y0, x1, y1 = DOOR
    dx = math.sin(t * 70) * 3 * temblor
    d = ImageDraw.Draw(fr, "RGBA")
    d.rounded_rectangle([x0 + dx, y0, x1 + dx, y1 - 6], 54, fill=(232, 235, 242), outline=(140, 148, 165), width=6)
    d.ellipse([x0 + 85 + dx, y0 + 80, x1 - 85 + dx, y0 + 300], fill=(225, 228, 236), outline=(160, 166, 180), width=4)
    ventanilla(d, (x0 + x1) / 2 + dx, y0 + 190, t, 60, 82)
    d.rounded_rectangle([x0 + 30 + dx, y0 + 380, x1 - 30 + dx, y0 + 420], 10, fill=(200, 205, 218))
    d.text(((x0 + x1) / 2 + dx, y0 + 400), "NO ABRIR EN VUELO", font=F(BLACK, 24), fill=(200, 30, 40), anchor="mm")
    # manilla
    mx, my = MANILLA
    d.rounded_rectangle([mx - 30 + dx, my - 30, mx + 30 + dx, my + 30], 12, fill=(120, 128, 146))
    d.rounded_rectangle([mx - 12 + dx, my - 14, mx + 190 + dx, my + 14], 14, fill=(240, 190, 30), outline=NEGRO, width=4)
    if alarma > 0:
        luz = 0.5 + 0.5 * (math.sin(t * 14) > 0)
        d.ellipse([x1 - 60, y0 - 60, x1 + 10, y0 + 10], fill=(255, 40, 40, int(255 * luz)))


def asientos(d, x0, n=2):
    for i in range(n):
        x = x0 - i * 300
        d.rounded_rectangle([x, 900, x + 90, SUELO_A - 170], 30, fill=(40, 70, 150))
        d.rounded_rectangle([x - 150, SUELO_A - 250, x + 90, SUELO_A - 170], 24, fill=(48, 82, 170))
        d.rectangle([x - 120, SUELO_A - 170, x - 100, SUELO_A], fill=(90, 95, 110))
        d.rectangle([x + 40, SUELO_A - 170, x + 60, SUELO_A], fill=(90, 95, 110))
        d.rounded_rectangle([x + 10, 880, x + 100, 960], 20, fill=(235, 238, 245))


def cabina(fr, t, hielo=0.0):
    fr.alpha_composite(FONDOS["cabina"])
    d = ImageDraw.Draw(fr, "RGBA")
    for cx in (130, 430):
        ventanilla(d, cx, 720, t, hielo=hielo)
    return d


def gotas(d, cabeza, t, k):
    if k <= 0:
        return
    rnd = random.Random(int(t * 6))
    for i in range(3):
        x = cabeza[0] + rnd.uniform(-70, 70)
        y = cabeza[1] - 60 + ((t * 300 + i * 40) % 120)
        d.polygon([(x, y - 18), (x - 10, y + 4), (x + 10, y + 4)], fill=(80, 170, 255))
        d.ellipse([x - 10, y - 6, x + 10, y + 14], fill=(80, 170, 255))


def moleculas(d, caja, n, t, col, seed, r=9):
    x0, y0, x1, y1 = caja
    rnd = random.Random(seed)
    for i in range(n):
        bx, by = rnd.uniform(x0 + r, x1 - r), rnd.uniform(y0 + r, y1 - r)
        ph = rnd.uniform(0, 6.28)
        x = bx + math.sin(t * 5 + ph) * 14
        y = by + math.cos(t * 4.3 + ph * 1.3) * 14
        d.ellipse([x - r, y - r, x + r, y + r], fill=col)


def flecha(d, a, b, col, ancho=22):
    d.line([a, b], fill=col, width=ancho)
    ang = math.atan2(b[1] - a[1], b[0] - a[0])
    p = ancho * 1.6
    d.polygon([(b[0] + math.cos(ang) * p, b[1] + math.sin(ang) * p),
               (b[0] + math.cos(ang + 2.3) * p, b[1] + math.sin(ang + 2.3) * p),
               (b[0] + math.cos(ang - 2.3) * p, b[1] + math.sin(ang - 2.3) * p)], fill=col)


def pose_tirar(t, fuerza=1.0):
    v = math.sin(t * 18) * 6 * fuerza
    return dict(lean=-18 - v, piernas=[(30, 10), (-25, 5)], brazos=[(70 + v, 85), (78 + v, 92)])


# ------------------------------------------------------------------ escenas
def esc_gancho(fr, ui, p, e, ctx):
    t = ctx["t"]
    d = cabina(fr, t)
    asientos(d, 420, 2)
    puerta(fr, t, temblor=0.3, alarma=1.0)
    d = ImageDraw.Draw(fr, "RGBA")
    pts = stick(d, 470, SUELO_A, 1.0, dict(lean=6, piernas=[(10, 0), (-10, 0)], brazos=[(80, 90), (60, 70)]), cara="listo", t=t, mira=1)
    du = ImageDraw.Draw(ui, "RGBA")
    k = eb(cl(p / 0.12))
    texto(du, (W / 2, 420), "11.000 METROS", int(100 * max(k, .05)), BLANCO, stroke=12)
    pq = tpal(e, "puerta", defecto=0.7)
    if p > pq - 0.05:
        k2 = eb(cl((p - pq + 0.05) / 0.1))
        texto(du, (W / 2, 560), "¿ABRIR LA PUERTA?", int(96 * max(k2, .05)), (255, 70, 70), stroke=10)
        ctx["vig"] = ((230, 0, 20), 0.6 + 0.4 * (math.sin(t * 14) > 0))
    ctx["cam"] = (1.0 + 0.25 * eo(p), 640, 1050, math.sin(t * 50) * 4, 0)


def esc_tira(fr, ui, p, e, ctx):
    t = ctx["t"]
    d = cabina(fr, t)
    asientos(d, 300, 1)
    puerta(fr, t, temblor=0.0, alarma=1.0)
    d = ImageDraw.Draw(fr, "RGBA")
    mx, my = MANILLA
    pts = stick(d, 490, SUELO_A, 1.0, pose_tirar(t), cara="susto", t=t, mira=1, bob=False)
    for m in (pts["mano0"], pts["mano1"]):
        d.line([m, (mx + 90, my)], fill=NEGRO, width=14)
    gotas(d, pts["cabeza"], t, cl((p - 0.3) / 0.1))
    du = ImageDraw.Draw(ui, "RGBA")
    if p > 0.25:
        k = eb(cl((p - 0.25) / 0.1))
        texto(du, (W / 2 + math.sin(t * 40) * 6, 460), "¡¡ÑÑÑGH!!", int(120 * max(k, .05)), AMARILLO, stroke=11)
    pm = tpal(e, "milimetro", defecto=0.85)
    if p > pm - 0.05:
        sello(ui, "NI 1 MILÍMETRO", cl((p - pm + 0.05) / 0.1), y=640, col=(220, 30, 40), size=92)
    burbuja_palito(ui, e, ctx, (pts["cabeza"][0] - 120, pts["cabeza"][1] + 20))
    ctx["cam"] = (1.25, 620, 1050, math.sin(t * 60) * 6, math.cos(t * 51) * 4)


def esc_presion(fr, ui, p, e, ctx):
    t = ctx["t"]
    pa = tpal(e, "empuja", defecto=0.35)
    pd = tpal(e, "diez", defecto=0.55)
    pc = tpal(e, "siete", defecto=0.8)
    fr.alpha_composite(st.grad((10, 26, 70), (6, 12, 36)))
    d = ImageDraw.Draw(fr, "RGBA")
    # corte del avión: cabina (izq) | pared con puerta | cielo (der)
    pared = 700
    d.rectangle([0, 620, pared, 1500], fill=(40, 70, 140))
    moleculas(d, (20, 640, pared - 20, 1480), 120, t, (140, 200, 255), 1)
    moleculas(d, (pared + 80, 640, W - 20, 1480), 14, t, (90, 120, 170), 2)
    d.rectangle([pared, 620, pared + 60, 1500], fill=(200, 205, 218))
    x0, y0 = pared - 10, 820
    d.rectangle([x0, y0, x0 + 80, y0 + 480], fill=(240, 190, 30), outline=NEGRO, width=5)
    du = ImageDraw.Draw(ui, "RGBA")
    texto(du, (330, 580), "DENTRO", 64, BLANCO, stroke=7)
    texto(du, (900, 580), "FUERA", 64, (150, 170, 210), stroke=7)
    pildora(du, 330, 1560, "mucho aire apretado", 44, (140, 200, 255), NEGRO)
    pildora(du, 900, 1560, "poco aire", 44, (90, 120, 170), BLANCO)
    if p > pa:
        k = eo(cl((p - pa) / 0.15))
        for i, y in enumerate(range(880, 1300, 90)):
            off = math.sin(t * 8 + i) * 12
            flecha(d, (x0 - 330 * k + off, y), (x0 - 20 + off * 0.2, y), (255, 214, 10), 22)
    if p > pd:
        k = eb(cl((p - pd) / 0.1))
        texto(du, (W / 2, 400), "10 TONELADAS", int(124 * max(k, .05)), AMARILLO, stroke=12)
    if p > pc:
        k = eo(cl((p - pc) / 0.15))
        ui.alpha_composite(Image.new("RGBA", (W, H), (6, 12, 36, int(215 * k))))
        capa = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        for i in range(7):
            ki = eb(cl((p - pc - i * 0.012) / 0.06))
            if ki <= 0:
                continue
            fila, col = divmod(i, 2)
            x = 330 + col * 420 + (210 if fila == 3 else 0)
            y = 1500 - fila * 230 - (1 - ki) * 400
            coche(capa, x, y, 0.62, t, color=[(225, 40, 50), (40, 120, 220), (40, 170, 90), (240, 160, 30)][i % 4])
        ui.alpha_composite(capa)
        texto(du, (W / 2, 520), "= 7 COCHES ENCIMA", int(84 * max(eb(cl((p - pc) / 0.1)), .05)), BLANCO, stroke=9)
        ctx["cam"] = (1.0, W / 2, H / 2, math.sin(t * 60) * 10 * max(0, 1 - (p - pc) / 0.08), 0)
    else:
        ctx["cam"] = (1.0, W / 2, H / 2)


def esc_tapon(fr, ui, p, e, ctx):
    t = ctx["t"]
    pt = tpal(e, "tapon", defecto=0.2)
    pg = tpal(e, "grande", defecto=0.35)
    pdn = tpal(e, "dentro", defecto=0.7)
    fr.alpha_composite(st.grad((10, 26, 70), (6, 12, 36)))
    d = ImageDraw.Draw(fr, "RGBA")
    # vista desde arriba: pared horizontal con hueco; cabina abajo, cielo arriba
    yw = 950
    hueco = (400, 680)
    d.rectangle([0, yw - 40, hueco[0], yw + 40], fill=(200, 205, 218))
    d.rectangle([hueco[1], yw - 40, W, yw + 40], fill=(200, 205, 218))
    d.rectangle([0, yw + 40, W, 1560], fill=(40, 70, 140))
    moleculas(d, (20, yw + 170, W - 20, 1540), 90, t, (140, 200, 255), 3)
    moleculas(d, (20, 620, W - 20, yw - 60), 10, t, (90, 120, 170), 4)
    # puerta (más grande que el hueco), pegada por dentro
    intento = cl((p - pdn) / 0.2)
    baja = 14 * math.sin(t * 30) * intento
    pu = [hueco[0] - 90, yw + 42 + abs(baja), hueco[1] + 90, yw + 130 + abs(baja)]
    d.rectangle(pu, fill=(240, 190, 30), outline=NEGRO, width=6)
    du = ImageDraw.Draw(ui, "RGBA")
    texto(du, (W / 2, 700), "CIELO", 56, (150, 170, 210), stroke=6)
    texto(du, (W / 2, 1480), "CABINA", 56, BLANCO, stroke=6)
    if p > pt:
        k = eb(cl((p - pt) / 0.1))
        texto(du, (W / 2, 420), "COMO UN TAPÓN", int(116 * max(k, .05)), AMARILLO, stroke=12)
    if p > pg:
        k = eb(cl((p - pg) / 0.1))
        du.line([(pu[0], yw + 190), (pu[2], yw + 190)], fill=AMARILLO, width=6)
        du.line([(hueco[0], yw - 80), (hueco[1], yw - 80)], fill=(255, 120, 120), width=6)
        pildora(du, W / 2, 560, "puerta MÁS GRANDE que el hueco", int(46 * max(k, .05)), BLANCO, NEGRO)
    for i, x in enumerate(range(pu[0] + 40, pu[2] - 20, 90)):
        off = math.sin(t * 8 + i) * 10
        flecha(d, (x, yw + 380 + off), (x, yw + 175 + off * 0.2), (255, 214, 10), 18)
    if p > pdn:
        k = cl((p - pdn) / 0.15)
        flecha(du, (W / 2 + 330, yw + 90), (W / 2 + 330, yw + 330), (255, 70, 70), 26)
        texto(du, (W / 2 + 330, yw + 420), "hacia dentro", 46, (255, 120, 120), stroke=6)
        tachar(ui, W / 2 + 330, yw + 220, 120, cl((p - pdn - 0.1) / 0.2))
    ctx["cam"] = (1.0, W / 2, H / 2)


def esc_cierre(fr, ui, p, e, ctx):
    t = ctx["t"]
    lins = e["lin"]
    p2 = (lins[1]["ini"] - e["ini"]) / (e["fin"] - e["ini"])
    p3 = (lins[2]["ini"] - e["ini"]) / (e["fin"] - e["ini"])
    pf = tpal(e, "esto", defecto=0.85)
    du = ImageDraw.Draw(ui, "RGBA")
    if p < p2:
        fr.alpha_composite(st.grad((150, 200, 245), (230, 245, 255)))
        d = ImageDraw.Draw(fr, "RGBA")
        rnd = random.Random(8)
        for i in range(10):
            x = (rnd.uniform(0, W + 400) - t * 500) % (W + 400) - 200
            y = rnd.uniform(1100, 1800)
            d.ellipse([x - 220, y - 70, x + 220, y + 70], fill=(255, 255, 255))
        for i in range(60):
            x, y = rnd.uniform(0, W), (rnd.uniform(0, H) + t * 600) % H
            d.line([(x, y), (x + 4, y + 18)], fill=(255, 255, 255), width=4)
        k = eb(cl(p / 0.15))
        texto(du, (W / 2, 700), "-50 °C", int(260 * max(k, .05)), (60, 150, 255), stroke=16)
        texto(du, (W / 2, 900), "AHÍ FUERA", int(90 * max(k, .05)), BLANCO, stroke=10)
        ctx["cam"] = (1.0, W / 2, H / 2, math.sin(t * 40) * 4, 0)
    elif p < p3:
        d = cabina(fr, t, hielo=1.0)
        puerta(fr, t)
        d = ImageDraw.Draw(fr, "RGBA")
        asientos(d, 470, 1)
        pts = stick(d, 445, SUELO_A + 2, 1.0, dict(lean=-8, piernas=[(85, 85), (80, 80)], brazos=[(30, 60), (-30, -60)]), cara="feliz", t=t, mira=-1, bob=False)
        d.line([(pts["hip"][0] - 60, pts["hip"][1] - 10), (pts["hip"][0] + 90, pts["hip"][1] - 10)], fill=(40, 40, 50), width=16)
        burbuja_palito(ui, e, ctx, (pts["cabeza"][0] - 40, pts["cabeza"][1] - 70))
        ctx["cam"] = (1.15, 520, 1050)
    else:
        fr.alpha_composite(st.grad((10, 14, 40), (30, 20, 70)))
        d = ImageDraw.Draw(fr, "RGBA")
        k = eb(cl((p - p3) / 0.12))
        stick(d, W / 2, 1560, 0.6, dict(lean=0, piernas=[(12, 0), (-12, 0)], brazos=[(160, 175), (160, 175)]), cara="feliz", t=t)
        texto(du, (W / 2, 420), "SÍGUEME", int(150 * max(k, .05)), AMARILLO, stroke=13)
        texto(du, (W / 2, 560), "mañana, otra de Palito", int(60 * max(k, .05)), BLANCO, stroke=7)
        if p > pf:
            k2 = eb(cl((p - pf) / 0.1))
            gs.rayo(du, W / 2 - 60, 650, 170, AMARILLO)
            texto(du, (W / 2, 900), "LO ÚLTIMO Y YA", int(90 * max(k2, .05)), BLANCO, stroke=9)
        ctx["cam"] = (1.0, W / 2, H / 2)


ESC = {"gancho": esc_gancho, "tira": esc_tira, "presion": esc_presion, "tapon": esc_tapon, "cierre": esc_cierre}
st.INTENSIDAD.update({"gancho": 1.0, "tira": 0.9, "presion": 0.7, "tapon": 0.6, "cierre": 0.45})


def main(solo_frames=None):
    gc.ETIQUETA[0], gc.ETIQUETA[1] = "CIENCIA", (0, 200, 170)
    FONDOS["cabina"] = fondo_cabina()
    segs, pcms, t = [], [], 0.0
    for e in ESCENAS:
        ini = t
        lin, pal_all, pal_n, trozos = [], [], [], []
        for quien, txt in e["lineas"]:
            voz = VOZ_N if quien == "N" else VOZ_P
            mp3, pal = asyncio.run(gs._tts(txt, *voz))
            pcm = gs.mp3_a_pcm(mp3)
            nz = np.nonzero(np.abs(pcm) > 0.01)[0]
            pcm = pcm[: nz[-1] + int(0.05 * SR)] if len(nz) else pcm
            dur = len(pcm) / SR + 0.15
            words = [(t + a, t + b, w) for a, b, w in pal]
            lin.append({"quien": quien, "texto": txt, "ini": t, "fin": t + dur - 0.15})
            pal_all += words
            if quien == "N":
                pal_n += words
            trozos.append(np.concatenate([pcm, np.zeros(int(dur * SR) - len(pcm), np.float32)]))
            t += dur
        segs.append({**e, "ini": ini, "fin": t, "pal": pal_all, "pal_n": pal_n, "lin": lin})
        pcms.append(np.concatenate(trozos))
        print(f"  {e['tipo']}: {t - ini:.1f}s")
    cola = 1.0
    total = t + cola
    voz = np.concatenate(pcms + [np.zeros(int(cola * SR), np.float32)])
    voz = voz / (np.abs(voz).max() + 1e-6) * 0.95
    sfx = np.zeros_like(voz)

    def poner(snd, seg_, gain=1.0):
        i0 = max(0, int(seg_ * SR))
        x = snd[: max(0, len(sfx) - i0)]
        sfx[i0:i0 + len(x)] += x * gain

    S = {s["tipo"]: s for s in segs}

    def at(tipo, palabra=None, frac=0.0):
        s = S[tipo]
        f = tpal(s, palabra, 0, frac) if palabra else frac
        return s["ini"] + f * (s["fin"] - s["ini"])

    rng = np.random.default_rng(6)
    n = len(voz)
    tt_all = np.arange(n) / SR
    motor = np.convolve(rng.standard_normal(n), np.ones(60) / 60, mode="same") * 0.5 + np.sin(2 * np.pi * 95 * tt_all) * 0.015
    fin_cab = int(S["presion"]["ini"] * SR)
    motor[fin_cab:] *= 0.35
    sfx += motor * 0.6
    tt = np.arange(int(0.3 * SR)) / SR
    boom = np.sin(2 * np.pi * (40 + 60 * np.exp(-tt * 10)) * tt) * np.exp(-tt * 6)
    ding = np.sin(2 * np.pi * 1320 * tt) * np.exp(-tt * 6) * 0.3 + np.sin(2 * np.pi * 1980 * tt) * np.exp(-tt * 8) * 0.15
    ta = np.arange(int(0.25 * SR)) / SR
    pitido = np.sin(2 * np.pi * 980 * ta) * 0.25 * (ta < 0.18)
    tv = np.arange(int(2.0 * SR)) / SR
    viento = np.convolve(rng.standard_normal(len(tv)), np.ones(12) / 12, mode="same") * 1.2 * np.sin(np.pi * tv / tv[-1])
    traqueteo = np.zeros(int(1.2 * SR))
    for i in range(0, len(traqueteo) - 2000, int(0.09 * SR)):
        traqueteo[i:i + 2000] += rng.standard_normal(2000) * np.exp(-np.arange(2000) / 300) * 0.35
    x = 0.3
    while x < S["tira"]["ini"]:
        poner(pitido, x, 1.0)
        x += 0.45
    poner(boom, 0.05, 1.0)
    for s in segs[1:]:
        poner(gs.whoosh(), s["ini"] - 0.15, 0.6)
    poner(traqueteo, at("tira", frac=0.2), 1.0)
    poner(traqueteo, at("tira", frac=0.5), 0.8)
    poner(boom, at("tira", "milimetro"), 1.0)
    poner(boom * 1.3, at("presion", "diez"), 1.2)
    for i in range(7):
        poner(boom[: int(0.15 * SR)], at("presion", "siete") + 0.12 * i, 0.6)
    poner(ding, at("tapon", "tapon"), 1.0)
    poner(boom, at("tapon", "dentro"), 0.8)
    poner(viento, S["cierre"]["ini"], 1.0)
    poner(ding, at("cierre", "sigueme"), 1.2)
    mus = st.musica_tension(segs, n)
    mezcla = np.clip(voz + sfx * 0.9 + mus, -1, 1)
    wav = SALIDA / "avion_puerta.wav"
    with wave.open(str(wav), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes((mezcla * 32767).astype(np.int16).tobytes())

    def render(fi):
        tt_ = fi / FPS
        s = next((x for x in segs if x["ini"] <= tt_ < x["fin"]), segs[-1])
        p = min(1.0, (tt_ - s["ini"]) / (s["fin"] - s["ini"]))
        ctx = {"t": tt_, "cam": (1.0, W / 2, H / 2), "vig": None}
        frame = Image.new("RGBA", (W, H), (0, 0, 0, 255))
        ui = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ESC[s["tipo"]](frame, ui, p, s, ctx)
        frame = camara(frame, *ctx["cam"])
        if tt_ - s["ini"] < 0.12 and s is not segs[0]:
            frame = camara(frame, 1 + 0.08 * (1 - (tt_ - s["ini"]) / 0.12), W / 2, H / 2)
        if ctx["vig"]:
            v = vineta(ctx["vig"][0], ctx["vig"][1])
            if v is not None:
                frame.alpha_composite(v)
        frame.alpha_composite(ui)
        cabecera(frame, tt_ / total)
        subtitulo(frame, s["pal_n"], tt_)
        return frame.convert("RGB")

    if solo_frames:
        for seg_t in solo_frames:
            render(int(seg_t * FPS)).save(SALIDA / f"avion_test_{seg_t:05.1f}.png")
        wav.unlink()
        print("segmentos:", [(s["tipo"], round(s["ini"], 1), round(s["fin"], 1)) for s in segs])
        return
    mp4 = SALIDA / "avion_puerta.mp4"
    ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                           "-r", str(FPS), "-i", "pipe:0", "-i", str(wav), "-c:v", "libx264", "-preset", "medium",
                           "-crf", "19", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-shortest",
                           "-movflags", "+faststart", str(mp4)], stdin=subprocess.PIPE)
    for fi in range(int(total * FPS)):
        ff.stdin.write(render(fi).tobytes())
    ff.stdin.close()
    ff.wait()
    wav.unlink()
    render(int(2.0 * FPS)).save(SALIDA / "avion_puerta_portada.jpg", quality=92)
    print("Listo:", mp4)


if __name__ == "__main__":
    os.environ.setdefault("SSL_CERT_FILE", "/root/.ccr/ca-bundle.crt")
    if len(sys.argv) > 1:
        main([float(x) for x in sys.argv[1:]])
    else:
        main()
