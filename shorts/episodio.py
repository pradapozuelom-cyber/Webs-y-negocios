"""Motor común para los episodios de Palito: voz, efectos, música, medidor de PELIGRO y render.

Cada episodio define ESCENAS (con "peligro"), un dict ESC de funciones de escena,
INTENSIDAD, una lista de efectos [(tipo, palabra|None, frac, sonido, ganancia)] y llama a run().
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
import generar_cielo as gc  # noqa: E402
from generar_cielo import AMARILLO, BLANCO, BLACK, F, cabecera, cl, eb, eo, pildora, subtitulo, texto  # noqa: E402
import generar_stickman as st  # noqa: E402
from generar_stickman import W, H, FPS, SR, SALIDA, camara, stick, tpal, vineta  # noqa: E402
from generar_palito2 import VOZ_N, VOZ_P  # noqa: E402
from generar_ballena import medidor  # noqa: E402

os.environ.setdefault("SSL_CERT_FILE", "/root/.ccr/ca-bundle.crt")


# ------------------------------------------------------------------ banco de sonidos
def banco():
    rng = np.random.default_rng(11)
    tt = np.arange(int(0.3 * SR)) / SR
    b = {}
    b["boom"] = np.sin(2 * np.pi * (40 + 60 * np.exp(-tt * 10)) * tt) * np.exp(-tt * 6)
    b["ding"] = np.sin(2 * np.pi * 1320 * tt) * np.exp(-tt * 6) * 0.3 + np.sin(2 * np.pi * 1980 * tt) * np.exp(-tt * 8) * 0.15
    tb = np.arange(int(0.12 * SR)) / SR
    b["blup"] = np.sin(2 * np.pi * (300 + 900 * tb) * tb) * np.exp(-tb * 25) * 0.3
    ts = np.arange(int(1.2 * SR)) / SR
    b["splash"] = np.convolve(rng.standard_normal(len(ts)), np.ones(6) / 6, mode="same") * 1.2 * np.exp(-ts * 3)
    tk = np.arange(int(0.05 * SR)) / SR
    b["tic"] = np.sin(2 * np.pi * 2200 * tk) * np.exp(-tk * 90) * 0.4
    tg = np.arange(int(0.15 * SR)) / SR
    b["crack"] = rng.standard_normal(len(tg)) * np.exp(-tg * 30) * 0.8
    tr = np.arange(int(1.3 * SR)) / SR
    ruido = np.convolve(rng.standard_normal(len(tr)), np.ones(40) / 40, mode="same")
    b["rugido"] = (ruido * 3 * (0.6 + 0.4 * np.sin(2 * np.pi * 9 * tr)) + np.sin(2 * np.pi * 70 * tr) * 0.3) * np.sin(np.pi * tr / tr[-1]) * 0.9
    th = np.arange(int(1.0 * SR)) / SR
    b["siseo"] = np.diff(rng.standard_normal(len(th) + 1)) * 0.25 * np.sin(np.pi * th / th[-1])
    tw = np.arange(int(1.5 * SR)) / SR
    b["viento"] = np.convolve(rng.standard_normal(len(tw)), np.ones(80) / 80, mode="same") * 4 * np.sin(np.pi * tw / tw[-1])
    tp = np.arange(int(0.25 * SR)) / SR
    b["pop"] = np.sin(2 * np.pi * (500 - 300 * tp) * tp) * np.exp(-tp * 20) * 0.6
    b["whoosh"] = gs.whoosh()
    return b


# ------------------------------------------------------------------ cierres comunes
def cierre_pregunta(l1, l2, kw="comentarios"):
    def esc(fr, ui, p, e, ctx):
        t = ctx["t"]
        pc = tpal(e, kw, defecto=0.5)
        pf = tpal(e, "Esto", defecto=0.7)
        fr.alpha_composite(st.grad((10, 14, 40), (30, 20, 70)))
        d = ImageDraw.Draw(fr, "RGBA")
        du = ImageDraw.Draw(ui, "RGBA")
        if p < pf:
            k = eb(cl(p / 0.1))
            stick(d, W / 2, 1400, 0.75, dict(lean=0, piernas=[(10, 0), (-10, 0)], brazos=[(150, 120), (-30, -60)]), cara="confuso", t=t)
            texto(du, (W / 2, 420), l1, int(108 * max(k, .05)), AMARILLO, stroke=12)
            texto(du, (W / 2, 560), l2, int(108 * max(k, .05)), AMARILLO, stroke=12)
            if p > pc:
                k2 = eb(cl((p - pc) / 0.1))
                du.rounded_rectangle([W / 2 - 300, 680, W / 2 + 300, 790], 55, fill=(255, 255, 255, int(240 * k2)))
                du.polygon([(W / 2 - 200, 785), (W / 2 - 240, 840), (W / 2 - 150, 785)], fill=(255, 255, 255, int(240 * k2)))
                du.text((W / 2, 735), "Te leo en comentarios", font=F(BLACK, 46), fill=(20, 24, 40), anchor="mm")
        else:
            sigueme(fr, ui, p, pf, t)
        ctx["cam"] = (1.0, W / 2, H / 2)
    return esc


def cierre_comparte(l1, l2, pildora_txt, kw_pildora):
    def esc(fr, ui, p, e, ctx):
        t = ctx["t"]
        pv = tpal(e, kw_pildora, defecto=0.45)
        pf = tpal(e, "Esto", defecto=0.65)
        fr.alpha_composite(st.grad((10, 14, 40), (30, 20, 70)))
        d = ImageDraw.Draw(fr, "RGBA")
        du = ImageDraw.Draw(ui, "RGBA")
        if p < pf:
            k = eb(cl(p / 0.1))
            texto(du, (W / 2, 420), l1, int(140 * max(k, .05)), AMARILLO, stroke=12)
            texto(du, (W / 2, 560), l2, int(64 * max(k, .05)), BLANCO, stroke=7)
            x, y, a = W / 2, 820, max(k, .05)
            du.line([(x - 110 * a, y + 60 * a), (x - 110 * a, y - 10 * a), (x + 40 * a, y - 10 * a)], fill=BLANCO, width=int(26 * a), joint="curve")
            du.polygon([(x + 40 * a, y - 80 * a), (x + 140 * a, y - 10 * a), (x + 40 * a, y + 60 * a)], fill=BLANCO)
            stick(d, W / 2, 1520, 0.7, dict(lean=0, piernas=[(10, 0), (-10, 0)], brazos=[(120, 150), (-20, -20)]), cara="feliz", t=t)
            if p > pv:
                pildora(du, W / 2, 1050, pildora_txt, int(56 * max(eb(cl((p - pv) / 0.08)), .05)), (40, 160, 80), BLANCO)
        else:
            sigueme(fr, ui, p, pf, t)
        ctx["cam"] = (1.0, W / 2, H / 2)
    return esc


def sigueme(fr, ui, p, pf, t):
    d = ImageDraw.Draw(fr, "RGBA")
    du = ImageDraw.Draw(ui, "RGBA")
    k = eb(cl((p - pf) / 0.1))
    stick(d, W / 2, 1560, 0.6, dict(lean=0, piernas=[(12, 0), (-12, 0)], brazos=[(160, 175), (160, 175)]), cara="feliz", t=t)
    texto(du, (W / 2, 420), "SÍGUEME", int(150 * max(k, .05)), AMARILLO, stroke=13)
    texto(du, (W / 2, 560), "más aventuras de Palito", int(60 * max(k, .05)), BLANCO, stroke=7)
    gs.rayo(du, W / 2 - 60, 650, 170, AMARILLO)
    texto(du, (W / 2, 900), "LO ÚLTIMO Y YA", int(90 * max(k, .05)), BLANCO, stroke=9)


# ------------------------------------------------------------------ utilidades de dibujo
def cronometro(ui, x, y, r, quedan, k=1.0, total=60):
    if k <= 0:
        return
    d = ImageDraw.Draw(ui, "RGBA")
    r = r * max(eb(cl(k)), .05)
    d.rectangle([x - r * 0.15, y - r * 1.28, x + r * 0.15, y - r * 1.08], fill=(230, 230, 240))
    d.ellipse([x - r * 1.08, y - r * 1.08, x + r * 1.08, y + r * 1.08], fill=(230, 230, 240))
    d.ellipse([x - r, y - r, x + r, y + r], fill=(20, 24, 40))
    frac = cl(quedan / total)
    col = (60, 200, 100) if frac > 0.5 else (255, 200, 40) if frac > 0.25 else (240, 50, 50)
    if frac > 0:
        d.pieslice([x - r * 0.9, y - r * 0.9, x + r * 0.9, y + r * 0.9], -90, -90 + 360 * frac, fill=col)
    d.ellipse([x - r * 0.62, y - r * 0.62, x + r * 0.62, y + r * 0.62], fill=(20, 24, 40))
    s = int(quedan)
    d.text((x, y), f"{s // 60}:{s % 60:02d}", font=F(BLACK, int(r * 0.5)), fill=BLANCO, anchor="mm")


def aparece(p, p0, dur=0.08):
    return max(eb(cl((p - p0) / dur)), .05)


def burbujas(d, t, n=26, seed=1, x0=0, x1=W):
    rnd = random.Random(seed)
    for i in range(n):
        x = rnd.uniform(x0, x1) + math.sin(t * 2 + i) * 12
        y = (rnd.uniform(0, H) - t * rnd.uniform(120, 260)) % H
        r = rnd.uniform(5, 16)
        d.ellipse([x - r, y - r, x + r, y + r], outline=(220, 240, 255, 170), width=3)


# ------------------------------------------------------------------ motor
def run(nombre, ESCENAS, ESC, INTENSIDAD, efectos, preparar=None, portada=2.5, ambiente=None, etiqueta=("CIENCIA", (0, 200, 170))):
    """efectos: lista de (tipo, palabra o None, frac, sonido, ganancia)."""
    solo = [float(x) for x in sys.argv[1:]] or None
    gc.ETIQUETA[0], gc.ETIQUETA[1] = etiqueta
    st.INTENSIDAD.update(INTENSIDAD)
    if preparar:
        preparar()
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
    n = len(voz)
    B = banco()
    S = {s["tipo"]: s for s in segs}

    def poner(snd, seg_, gain=1.0):
        i0 = max(0, int(seg_ * SR))
        x = snd[: max(0, n - i0)]
        sfx[i0:i0 + len(x)] += x * gain

    def at(tipo, palabra=None, frac=0.0):
        s = S[tipo]
        f = tpal(s, palabra, 0, frac) if palabra else frac
        return s["ini"] + f * (s["fin"] - s["ini"])

    if ambiente is not None:
        sfx += ambiente(n, S)
    for s in segs[1:]:
        poner(B["whoosh"], s["ini"] - 0.15, 0.6)
    for tipo, palabra, frac, snd, g in efectos:
        poner(B[snd], at(tipo, palabra, frac), g)
    poner(B["ding"], at(segs[-1]["tipo"], "Esto"), 1.0)
    mus = st.musica_tension(segs, n)
    env = np.convolve(np.abs(voz), np.ones(int(0.05 * SR)) / int(0.05 * SR), mode="same")
    env = np.convolve(np.clip(env / 0.05, 0, 1), np.ones(int(0.25 * SR)) / int(0.25 * SR), mode="same")
    duck = 1 - 0.7 * env
    mezcla = np.clip(voz * 1.1 + (sfx * 0.9 + mus) * duck, -1, 1)
    wav = SALIDA / f"{nombre}.wav"
    with wave.open(str(wav), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes((mezcla * 32767).astype(np.int16).tobytes())

    niveles = [(s["ini"], s["fin"], s["peligro"]) for s in segs]

    def nivel_en(tt_):
        for i, (a, b, n_) in enumerate(niveles):
            if a <= tt_ < b:
                previo = niveles[i - 1][2] if i > 0 else n_
                return previo + (n_ - previo) * eo(cl((tt_ - a) / 0.6))
        return 0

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
        medidor(frame, nivel_en(tt_) if s is not segs[-1] else 0, tt_)
        subtitulo(frame, s["pal_n"], tt_)
        return frame.convert("RGB")

    if solo:
        for seg_t in solo:
            render(int(seg_t * FPS)).save(SALIDA / f"{nombre}_test_{seg_t:05.1f}.png")
        wav.unlink()
        print("segmentos:", [(s["tipo"], round(s["ini"], 1), round(s["fin"], 1)) for s in segs])
        return
    mp4 = SALIDA / f"{nombre}.mp4"
    ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                           "-r", str(FPS), "-i", "pipe:0", "-i", str(wav), "-c:v", "libx264", "-preset", "medium",
                           "-crf", "19", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-shortest",
                           "-movflags", "+faststart", str(mp4)], stdin=subprocess.PIPE)
    for fi in range(int(total * FPS)):
        ff.stdin.write(render(fi).tobytes())
    ff.stdin.close()
    ff.wait()
    wav.unlink()
    render(int(portada * FPS)).save(SALIDA / f"{nombre}_portada.jpg", quality=92)
    print("Listo:", mp4)
