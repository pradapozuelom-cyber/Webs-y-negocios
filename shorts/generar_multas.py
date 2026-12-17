#!/usr/bin/env python3
"""Short (formato nuevo, sin Palito): 5 cosas en el coche que te pueden costar una multa."""
import math
import random

from PIL import Image, ImageDraw

import episodio as ep
from episodio import W, H, AMARILLO, BLANCO, BLACK, F, cl, eb, eo, pildora, texto, stick, tpal, aparece
import generar_stickman as st
from generar_stickman import NEGRO, sello
from generar_rayo import coche

ESCENAS = [
    {"tipo": "gancho", "peligro": 0, "lineas": [("N", "Cinco cosas que haces en el coche… y que te pueden costar una multa.")]},
    {"tipo": "m1", "peligro": 0, "lineas": [("N", "Uno: conducir con chanclas. Si no te dejan manejar bien los pedales, te pueden multar.")]},
    {"tipo": "m2", "peligro": 0, "lineas": [("N", "Dos: sacar el brazo por la ventanilla. Para la DGT, no vas en la posición correcta.")]},
    {"tipo": "m3", "peligro": 0, "lineas": [("N", "Tres: comer mientras conduces. Si te distrae, también es multa.")]},
    {"tipo": "m4", "peligro": 0, "lineas": [("N", "Cuatro: pasar por un charco y empapar a alguien. Sí, eso también se puede multar.")]},
    {"tipo": "m5", "peligro": 0, "lineas": [("N", "Y cinco, la más cara: coger el móvil, aunque estés parado en un semáforo. Doscientos euros y seis puntos.")]},
    {"tipo": "cierre", "peligro": 0, "lineas": [("N", "¿Cuántas sabías? Mándaselo a alguien que conduzca. Esto es lo último… y ya.")]},
]

ROJO = (225, 40, 50)
FONDOS = {}


def fondo_carretera():
    img = st.grad((25, 30, 60), (10, 12, 28))
    d = ImageDraw.Draw(img, "RGBA")
    d.polygon([(W / 2 - 60, 700), (W / 2 + 60, 700), (W + 300, H), (-300, H)], fill=(45, 45, 55))
    return img


def preparar():
    FONDOS["fondo"] = fondo_carretera()


def base(fr, t, rayas=True):
    fr.alpha_composite(FONDOS["fondo"])
    d = ImageDraw.Draw(fr, "RGBA")
    if rayas:
        for i in range(8):
            z = ((i / 8) + t * 0.6) % 1
            y0 = 700 + (H - 700) * z ** 2
            y1 = 700 + (H - 700) * min(1, (z + 0.05)) ** 2
            w0, w1 = 6 + 40 * z ** 2, 6 + 40 * min(1, z + 0.05) ** 2
            d.polygon([(W / 2 - w0, y0), (W / 2 + w0, y0), (W / 2 + w1, y1), (W / 2 - w1, y1)], fill=(240, 220, 90, 200))
    return d


def contador(ui, n):
    d = ImageDraw.Draw(ui, "RGBA")
    for i in range(5):
        x = W / 2 - 200 + i * 100
        on = i < n
        d.ellipse([x - 34, 232 - 34, x + 34, 232 + 34], fill=ROJO if on else (60, 64, 84), outline=BLANCO if i == n - 1 else None, width=5)
        d.text((x, 232), str(i + 1), font=F(BLACK, 38), fill=BLANCO, anchor="mm")


def titulo(ui, p, n, txt):
    du = ImageDraw.Draw(ui, "RGBA")
    k = aparece(p, -0.05)
    texto(du, (W / 2, 400), txt, int(92 * k), AMARILLO, stroke=10)


def multa(ui, p, p0, y=1480, txt="MULTA"):
    if p > p0:
        sello(ui, txt, cl((p - p0) / 0.08), y=y, col=ROJO, size=120)


def chancla(d, x, y, s, ang):
    capa = Image.new("RGBA", (600, 600), (0, 0, 0, 0))
    c = ImageDraw.Draw(capa, "RGBA")
    c.rounded_rectangle([200, 60, 400, 540], 100, fill=(40, 170, 220), outline=NEGRO, width=8)
    c.line([(300, 170), (220, 300)], fill=(250, 220, 60), width=22)
    c.line([(300, 170), (380, 300)], fill=(250, 220, 60), width=22)
    c.ellipse([285, 155, 315, 185], fill=NEGRO)
    capa = capa.rotate(ang, resample=Image.BICUBIC).resize((int(600 * s), int(600 * s)))
    return capa


def pedales(d, x, y):
    for i, (w, h) in enumerate([(110, 170), (150, 170), (110, 150)]):
        px = x - 220 + i * 190
        d.rounded_rectangle([px - w / 2, y - h, px + w / 2, y], 20, fill=(80, 80, 90), outline=(160, 160, 170), width=6)
        for k in range(4):
            d.line([(px - w / 2 + 15, y - h + 30 + k * 35), (px + w / 2 - 15, y - h + 30 + k * 35)], fill=(120, 120, 130), width=6)


def esc_gancho(fr, ui, p, e, ctx):
    t = ctx["t"]
    base(fr, t)
    capa = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    coche(capa, W / 2, 1450, 1.5, t, palito=False, color=ROJO)
    fr.alpha_composite(capa)
    du = ImageDraw.Draw(ui, "RGBA")
    texto(du, (W / 2, 400), "5 MULTAS", int(170 * aparece(p, -0.1)), BLANCO, stroke=14)
    texto(du, (W / 2, 560), "que NO sabías", int(100 * aparece(p, -0.05)), AMARILLO, stroke=10)
    pm = tpal(e, "multa", defecto=0.85)
    multa(ui, p, pm - 0.05, y=780, txt="¡MULTA!")
    # luces de policía
    if math.sin(t * 14) > 0:
        ctx["vig"] = ((0, 60, 255), 0.45)
    else:
        ctx["vig"] = ((255, 0, 30), 0.45)
    ctx["cam"] = (1.05 + 0.05 * math.sin(t * 2), W / 2, H / 2, math.sin(t * 50) * 6 * (p < 0.08), 0)


def esc_m1(fr, ui, p, e, ctx):
    t = ctx["t"]
    base(fr, t, rayas=False)
    d = ImageDraw.Draw(fr, "RGBA")
    pedales(d, W / 2, 1450)
    pp = tpal(e, "pedales", defecto=0.6)
    pm = tpal(e, "multar", defecto=0.9)
    ang = 20 * math.sin(t * 3)
    y = 820 + 200 * eo(cl(p / 0.3))
    cap = chancla(d, W / 2, y, 1.0, ang)
    if p > pp:
        dx = 30 * math.sin(t * 25)
        fr.alpha_composite(cap, (int(W / 2 - 300 + dx), int(y - 300)))
    else:
        fr.alpha_composite(cap, (int(W / 2 - 300), int(y - 300)))
    contador(ui, 1)
    titulo(ui, p, 1, "CHANCLAS")
    du = ImageDraw.Draw(ui, "RGBA")
    if p > pp:
        pildora(du, W / 2, 560, "se escurren de los pedales", int(52 * aparece(p, pp)), BLANCO, NEGRO)
    multa(ui, p, pm)


def esc_m2(fr, ui, p, e, ctx):
    t = ctx["t"]
    base(fr, t)
    capa = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    coche(capa, W / 2, 1400, 1.5, t, palito=False, color=(40, 110, 200))
    fr.alpha_composite(capa)
    d = ImageDraw.Draw(fr, "RGBA")
    # brazo fuera de la ventanilla
    hom = (640, 1090)
    v = math.sin(t * 3) * 8
    codo = (720, 1100)
    mano = (735 + v, 1200)
    d.line([hom, codo, mano], fill=(240, 195, 160), width=30, joint="curve")
    d.line([hom, codo, mano], fill=NEGRO, width=4, joint="curve")
    d.ellipse([mano[0] - 22, mano[1] - 22, mano[0] + 22, mano[1] + 22], fill=(240, 195, 160), outline=NEGRO, width=4)
    contador(ui, 2)
    titulo(ui, p, 2, "BRAZO FUERA")
    pd = tpal(e, "DGT", defecto=0.6)
    du = ImageDraw.Draw(ui, "RGBA")
    if p > pd:
        pildora(du, W / 2, 560, "no vas en la posición correcta", int(48 * aparece(p, pd)), BLANCO, NEGRO)
    du.ellipse([mano[0] - 110, mano[1] - 110, mano[0] + 110, mano[1] + 110], outline=ROJO, width=10)
    multa(ui, p, pd + 0.1, y=1560)


def hamburguesa(d, x, y, s, mordida):
    d.chord([x - 160 * s, y - 150 * s, x + 160 * s, y + 30 * s], 180, 360, fill=(220, 150, 60))
    for k in range(6):
        d.ellipse([x - 100 * s + k * 38 * s, y - 110 * s, x - 92 * s + k * 38 * s, y - 100 * s], fill=(255, 240, 200))
    d.rectangle([x - 170 * s, y - 40 * s, x + 170 * s, y - 10 * s], fill=(80, 170, 60))
    d.rounded_rectangle([x - 165 * s, y - 15 * s, x + 165 * s, y + 35 * s], 20 * s, fill=(110, 60, 35))
    d.rectangle([x - 170 * s, y + 30 * s, x + 170 * s, y + 50 * s], fill=(250, 200, 50))
    d.rounded_rectangle([x - 160 * s, y + 45 * s, x + 160 * s, y + 100 * s], 30 * s, fill=(220, 150, 60))
    if mordida:
        for k in range(3):
            d.ellipse([x + 110 * s + k * 10 * s, y - 120 * s + k * 70 * s, x + 220 * s, y - 40 * s + k * 70 * s], fill=(10, 12, 28))


def volante(d, x, y, r, ang):
    d.ellipse([x - r, y - r, x + r, y + r], outline=(30, 30, 36), width=40)
    for a in (ang, ang + 120, ang + 240):
        rad = math.radians(a)
        d.line([(x, y), (x + math.cos(rad) * r, y + math.sin(rad) * r)], fill=(30, 30, 36), width=30)
    d.ellipse([x - 60, y - 60, x + 60, y + 60], fill=(50, 50, 58))


def esc_m3(fr, ui, p, e, ctx):
    t = ctx["t"]
    base(fr, t)
    d = ImageDraw.Draw(fr, "RGBA")
    pd = tpal(e, "distrae", defecto=0.65)
    volante(d, W / 2 + 120, 1400, 320, 10 * math.sin(t * 4) + (30 * math.sin(t * 9) if p > pd else 0))
    hamburguesa(d, W / 2 - 230, 1000 + 20 * math.sin(t * 3), 1.0, False)
    contador(ui, 3)
    titulo(ui, p, 3, "COMER")
    du = ImageDraw.Draw(ui, "RGBA")
    if p > pd:
        pildora(du, W / 2, 560, "si te distrae", int(56 * aparece(p, pd)), BLANCO, NEGRO)
    multa(ui, p, pd + 0.1, y=760)


def esc_m4(fr, ui, p, e, ctx):
    t = ctx["t"]
    base(fr, t, rayas=False)
    d = ImageDraw.Draw(fr, "RGBA")
    d.rectangle([0, 1450, W, H], fill=(150, 150, 160))
    d.ellipse([350, 1380, 800, 1480], fill=(90, 120, 160))
    pc = tpal(e, "charco", defecto=0.3)
    pe = tpal(e, "empapar", defecto=0.45)
    k = cl(p / max(pe, 0.1))
    capa = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    coche(capa, -300 + 900 * eo(k), 1440, 1.1, t, palito=False, color=(240, 200, 40))
    fr.alpha_composite(capa)
    mojado = p > pe
    stick(d, 880, 1560, 0.6, dict(lean=-10 if mojado else 0, piernas=[(10, 0), (-10, 0)], brazos=[(140, 160), (-140, -160)] if mojado else [(20, 20), (-20, -20)]),
          cara="susto" if mojado else "feliz", t=t, mira=-1)
    if pe < p < pe + 0.35:
        q = cl((p - pe) / 0.35)
        rnd = random.Random(5)
        for _ in range(40):
            a = math.radians(rnd.uniform(200, 340))
            v = rnd.uniform(200, 600)
            x = 650 + math.cos(a) * v * q + 300 * q
            y = 1420 + math.sin(a) * v * q + 700 * q * q
            r = rnd.uniform(8, 18)
            d.ellipse([x - r, y - r, x + r, y + r], fill=(120, 170, 230, int(255 * (1 - q * 0.5))))
    if mojado:
        for i in range(6):
            x = 860 + (i - 3) * 22
            y = 1250 + ((t * 300 + i * 30) % 300)
            d.ellipse([x - 7, y - 10, x + 7, y + 10], fill=(120, 170, 230))
    contador(ui, 4)
    titulo(ui, p, 4, "EL CHARCO")
    pm = tpal(e, "multar", defecto=0.9)
    multa(ui, p, pm - 0.08, y=760)


def semaforo(d, x, y, s, t):
    d.rounded_rectangle([x - 60 * s, y - 200 * s, x + 60 * s, y + 200 * s], 30 * s, fill=(30, 30, 36))
    for i, col in enumerate([(240, 40, 40), (80, 70, 20), (20, 70, 30)]):
        cy = y - 120 * s + i * 120 * s
        d.ellipse([x - 42 * s, cy - 42 * s, x + 42 * s, cy + 42 * s], fill=col)
    d.rectangle([x - 12 * s, y + 200 * s, x + 12 * s, y + 600 * s], fill=(30, 30, 36))


def movil(d, x, y, s, t):
    d.rounded_rectangle([x - 110 * s, y - 200 * s, x + 110 * s, y + 200 * s], 30 * s, fill=(30, 30, 40), outline=BLANCO, width=int(6 * s))
    d.rounded_rectangle([x - 90 * s, y - 170 * s, x + 90 * s, y + 160 * s], 14 * s, fill=(60, 140, 220))
    for k in range(3):
        d.rounded_rectangle([x - 70 * s, y - 140 * s + k * 70 * s, x + 50 * s - k * 20 * s, y - 100 * s + k * 70 * s], 16 * s, fill=(255, 255, 255, 220))


def esc_m5(fr, ui, p, e, ctx):
    t = ctx["t"]
    base(fr, t, rayas=False)
    d = ImageDraw.Draw(fr, "RGBA")
    ps = tpal(e, "semáforo", defecto=0.55)
    pd = tpal(e, "Doscientos", defecto=0.7)
    semaforo(d, 220, 900, 1.2, t)
    movil(d, W / 2 + 150, 1150 + 15 * math.sin(t * 3), 1.4, t)
    contador(ui, 5)
    titulo(ui, p, 5, "EL MÓVIL")
    du = ImageDraw.Draw(ui, "RGBA")
    if p > ps:
        pildora(du, W / 2, 560, "aunque estés parado", int(56 * aparece(p, ps)), BLANCO, NEGRO)
    if p > pd:
        sello(ui, "200 € + 6 PUNTOS", cl((p - pd) / 0.08), y=1560, col=ROJO, size=90)
    ctx["vig"] = ((255, 0, 30), 0.3 + 0.3 * (p > pd) * (math.sin(t * 8) > 0))


ESC = {"gancho": esc_gancho, "m1": esc_m1, "m2": esc_m2, "m3": esc_m3, "m4": esc_m4, "m5": esc_m5,
       "cierre": ep.cierre_comparte("MÁNDASELO", "a alguien que conduzca", "¿cuántas sabías?", "Mándaselo")}
INTENSIDAD = {"gancho": 1.0, "m1": 0.7, "m2": 0.7, "m3": 0.75, "m4": 0.8, "m5": 0.95, "cierre": 0.4}
EFECTOS = [
    ("gancho", None, 0.0, "boom", 1.2), ("gancho", "multa", 0, "crack", 1.0),
    ("m1", None, 0.0, "pop", 1.0), ("m1", "multar", 0, "boom", 1.0),
    ("m2", None, 0.0, "pop", 1.0), ("m2", "DGT", 0, "boom", 1.0),
    ("m3", None, 0.0, "pop", 1.0), ("m3", "distrae", 0, "boom", 1.0),
    ("m4", None, 0.0, "pop", 1.0), ("m4", "empapar", 0, "splash", 1.0), ("m4", "multar", 0, "boom", 1.0),
    ("m5", None, 0.0, "pop", 1.0), ("m5", "Doscientos", 0, "boom", 1.3),
]

if __name__ == "__main__":
    ep.run("multas", ESCENAS, ESC, INTENSIDAD, EFECTOS, preparar=preparar, portada=1.8, etiqueta=("MOTOR", (255, 70, 60)))
