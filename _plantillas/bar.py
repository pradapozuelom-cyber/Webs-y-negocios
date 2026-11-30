"""Genera una web de muestra para un bar a partir de un diccionario de datos.

Uso:  python3 _plantillas/bar.py
Crea <carpeta>/index.html para cada negocio de NEGOCIOS.
"""
import html, json, os, urllib.parse

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE_URL = "https://pradapozuelom-cyber.github.io/Webs-y-negocios/"

NEGOCIOS = [
    {
        "carpeta": "cerveceria-karakol",
        "nombre": "Cervecería Karakol",
        "corto": "Karakol",
        "inicial": "K",
        "tipo": "Cervecería y tapas",
        "direccion": "C. Sinaí 23",
        "cp": "41019 Sevilla",
        "maps": "Cervecería Karakol, Calle Sinaí 23, 41019 Sevilla",
        "telefono": "636644209",
        "whatsapp": "34636644209",  # es un móvil: comprobar que tiene WhatsApp
        "color": "#b4262c", "color2": "#f2b632", "fondo": "#fbf6ee",
        "titular": "Caracoles, marisco y <em>vermut</em> como en ningún sitio",
        "lead": "Tapas de siempre, cerveza bien fría y la mejor temporada de caracoles del barrio. Ven con tiempo, que se llena.",
        "sello": ("🐌", "Temporada de caracoles"),
        "carta": [
            ("🐌", "Caracoles y cabrillas", "Nuestra especialidad en temporada. Hay días que hay que esperar mesa, y merece la pena."),
            ("🦐", "Marisco", "Gambas, langostinos y lo mejor del día para compartir."),
            ("🍷", "Vermut", "El aperitivo perfecto antes de comer, con su aceituna y su tapa."),
            ("🍺", "Cerveza bien tirada", "Fría, con su espuma y en buena compañía."),
        ],
        "resenas": [
            ("Las tapas", "Los clientes destacan las tapas como uno de los puntos fuertes de la casa."),
            ("El marisco y el vermut", "Muchos lo recomiendan para tomar marisco y un buen vermut."),
            ("Los caracoles", "En temporada se llena: hay quien avisa de que conviene ir pronto o reservar."),
        ],
        # día (0=domingo): lista de franjas [inicio, fin] en horas; [] = cerrado; None = consultar
        "horario": {1: [[11.5, 16.5], [19.5, 24]], 2: [[11.5, 16.5], [19.5, 24]], 3: [[11.5, 16.5], [19.5, 24]],
                    4: None, 5: None, 6: None, 0: None},
        "faq": [
            ("¿Cuándo hay caracoles?", "En temporada, normalmente de primavera a principios de verano. Pregúntanos por WhatsApp si ya los tenemos."),
            ("¿Se puede reservar?", "Escríbenos por WhatsApp con el día, la hora y cuántos sois y te confirmamos."),
            ("¿Tenéis terraza?", "Sí, tenemos terraza."),
        ],
    },
    {
        "carpeta": "athenea-bar",
        "nombre": "Athenea Bar",
        "corto": "Athenea",
        "inicial": "A",
        "tipo": "Bar de tapas con terraza",
        "direccion": "C. Estrella Canopus 25",
        "cp": "Pino Montano, 41015 Sevilla",
        "maps": "Athenea Bar, Calle Estrella Canopus 25, 41015 Sevilla",
        "telefono": "955294777",
        "whatsapp": "",  # teléfono fijo: sin WhatsApp
        "color": "#1d5c63", "color2": "#e9a23b", "fondo": "#f6f3ec",
        "titular": "Tapas de barrio, <em>buen precio</em> y mejor trato",
        "lead": "El bar de Pino Montano donde se come bien, se paga lo justo y te atienden como en casa. Con terraza para las tardes de Sevilla.",
        "sello": ("☀️", "Terraza"),
        "carta": [
            ("🍤", "Tapas", "Tapas caseras para compartir, de las de toda la vida."),
            ("☕", "Desayunos", "Abrimos temprano: café, tostadas y a empezar el día."),
            ("🍽️", "Raciones", "Para comer o cenar en buena compañía."),
            ("☀️", "Terraza", "Para tomar algo al fresco en las tardes de Sevilla."),
        ],
        "resenas": [
            ("Calidad-precio", "Para muchos clientes, de lo mejor de Pino Montano en calidad-precio."),
            ("Servicio amable", "Destacan un trato cercano y un servicio atento."),
            ("La comida", "La cocina y las tapas son de lo más valorado."),
        ],
        "horario": {1: [[8, 16]], 2: [], 3: [[8, 23]], 4: [[8, 23]], 5: [[8, 24]], 6: [[8, 24]], 0: [[9, 23]]},
        "faq": [
            ("¿Tenéis terraza?", "Sí, tenemos terraza."),
            ("¿Se puede reservar?", "Llámanos y te guardamos mesa."),
            ("¿Servís desayunos?", "Sí, abrimos por la mañana para desayunos."),
        ],
    },
]

DIAS = [(1, "Lunes"), (2, "Martes"), (3, "Miércoles"), (4, "Jueves"), (5, "Viernes"), (6, "Sábado"), (0, "Domingo")]
WA_SVG = '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M12.04 2C6.58 2 2.13 6.45 2.13 11.91c0 1.75.46 3.45 1.32 4.95L2.05 22l5.25-1.38a9.9 9.9 0 0 0 4.74 1.21h.01c5.46 0 9.9-4.45 9.9-9.91A9.86 9.86 0 0 0 12.04 2Zm5.8 14.03c-.24.68-1.42 1.3-1.95 1.35-.5.05-.97.23-3.27-.68-2.77-1.09-4.52-3.92-4.66-4.1-.13-.18-1.11-1.48-1.11-2.82 0-1.34.7-2 .95-2.27.25-.27.54-.34.72-.34l.52.01c.17 0 .39-.06.61.47.24.56.79 1.92.86 2.06.07.14.11.3.02.48-.09.18-.14.3-.27.46l-.41.48c-.14.13-.28.28-.12.55.16.27.71 1.17 1.52 1.89 1.05.93 1.93 1.22 2.2 1.36.27.13.43.11.59-.07.16-.18.68-.8.86-1.07.18-.27.36-.23.61-.14.25.09 1.59.75 1.86.89.27.13.45.2.52.32.07.11.07.66-.17 1.33Z"/></svg>'


def hhmm(x):
    h = int(x) % 24 if x < 24 else 0
    m = round((x - int(x)) * 60)
    return f"{h}:{m:02d}" if x < 24 else "0:00"


def tel_bonito(t):
    return f"{t[0:3]} {t[3:5]} {t[5:7]} {t[7:9]}"


def generar(n):
    e = html.escape
    q = urllib.parse.quote(n["maps"])
    tel = "+34" + n["telefono"]
    telb = tel_bonito(n["telefono"])
    wa = n["whatsapp"]
    url = BASE_URL + n["carpeta"] + "/"

    filas = []
    for d, nombre in DIAS:
        fr = n["horario"].get(d)
        if fr is None:
            txt = "Consultar"
        elif not fr:
            txt = "Cerrado"
        else:
            txt = " y ".join(f"{hhmm(a)} – {hhmm(b)}" for a, b in fr)
        filas.append(f'<tr data-dia="{d}"><td>{nombre}</td><td>{txt}</td></tr>')

    carta = "\n".join(
        f'<article class="card revelar"><div class="icono" aria-hidden="true">{i}</div><h3>{e(t)}</h3><p>{e(p)}</p></article>'
        for i, t, p in n["carta"])
    resenas = "\n".join(
        f'<article class="card revelar"><span class="estrellas" aria-hidden="true">★★★★★</span><h3>{e(t)}</h3><p>{e(p)}</p></article>'
        for t, p in n["resenas"])
    faq = "\n".join(f'<details class="revelar"><summary>{e(a)}</summary><p>{e(b)}</p></details>' for a, b in n["faq"])

    if wa:
        boton_fijo = f'<a class="fijo wa js-wa" href="https://wa.me/{wa}">{WA_SVG} Reservar por WhatsApp</a>'
        boton_hero = f'<a class="btn btn-wa js-wa" href="https://wa.me/{wa}">{WA_SVG} Reservar mesa</a>'
        boton_form = f'<button class="btn btn-wa" type="submit" style="width:100%">{WA_SVG} Enviar por WhatsApp</button>'
        aviso_form = "Se abrirá WhatsApp con el mensaje ya escrito. Solo tienes que darle a enviar."
    else:
        boton_fijo = f'<a class="fijo" href="tel:{tel}">📞 Llamar para reservar</a>'
        boton_hero = f'<a class="btn btn-pri" href="tel:{tel}">📞 Llamar: {telb}</a>'
        boton_form = f'<button class="btn btn-pri" type="submit" style="width:100%">📞 Llamar para reservar</button>'
        aviso_form = "Te atendemos por teléfono y te guardamos mesa."

    horario_js = json.dumps({str(k): v for k, v in n["horario"].items()})

    return f"""<!doctype html>
<html lang="es">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
  <title>{e(n['nombre'])} · {e(n['tipo'])} en Sevilla</title>
  <meta name="description" content="{e(n['nombre'])}: {e(n['tipo'].lower())} en {e(n['cp'])}. {e(n['direccion'])}.">
  <!-- Web de MUESTRA: no indexar en Google hasta que el negocio la apruebe -->
  <meta name="robots" content="noindex, nofollow">
  <meta name="theme-color" content="{n['color']}">
  <meta property="og:type" content="website">
  <meta property="og:title" content="{e(n['nombre'])} · {e(n['tipo'])} en Sevilla">
  <meta property="og:description" content="{e(n['direccion'])}, {e(n['cp'])}">
  <meta property="og:image" content="{url}og.png">
  <meta property="og:image:width" content="1200">
  <meta property="og:image:height" content="630">
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=DM+Serif+Display&family=Nunito+Sans:wght@400;600;700;800&display=swap" rel="stylesheet">
  <link rel="icon" href="data:image/svg+xml,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64'><rect width='64' height='64' rx='32' fill='{urllib.parse.quote(n['color'])}'/><text x='50%' y='56%' text-anchor='middle' dominant-baseline='middle' font-family='Georgia' font-size='36' fill='white'>{n['inicial']}</text></svg>">
  <style>
    :root {{
      --pri: {n['color']}; --sec: {n['color2']}; --fondo: {n['fondo']};
      --texto: #1f1b18; --suave: #645c55; --blanco: #fff; --borde: #e6dfd4; --wa: #25d366;
      --radio: 18px; --sombra: 0 10px 30px rgba(40, 25, 10, .08);
    }}
    * {{ box-sizing: border-box; }}
    html {{ scroll-behavior: smooth; }}
    body {{ margin: 0; font-family: "Nunito Sans", system-ui, -apple-system, sans-serif; color: var(--texto); background: var(--fondo); line-height: 1.6; font-size: 17px; overflow-x: hidden; }}
    img, iframe, svg {{ max-width: 100%; display: block; }}
    a {{ color: var(--pri); }}
    .wrap {{ width: 100%; max-width: 1080px; margin: 0 auto; padding: 0 20px; }}
    h1, h2, h3 {{ font-family: "DM Serif Display", Georgia, serif; font-weight: 400; }}
    .demo {{ background: var(--texto); color: #fff; font-size: 13px; text-align: center; padding: 8px 16px; }}
    .demo a {{ color: var(--sec); }}
    header {{ position: sticky; top: 0; z-index: 20; background: var(--pri); color: #fff; }}
    .nav {{ display: flex; align-items: center; justify-content: space-between; height: 64px; gap: 12px; }}
    .logo {{ display: flex; align-items: center; gap: 10px; color: #fff; text-decoration: none; font-family: "DM Serif Display", Georgia, serif; font-size: 22px; white-space: nowrap; }}
    .logo span {{ width: 40px; height: 40px; border-radius: 50%; background: #fff; color: var(--pri); display: grid; place-items: center; font-size: 22px; }}
    .menu {{ display: none; gap: 24px; }}
    .menu a {{ color: #fff; opacity: .85; text-decoration: none; font-weight: 700; }}
    .tel {{ background: #fff; color: var(--pri); text-decoration: none; font-weight: 800; padding: 8px 14px; border-radius: 999px; font-size: 15px; white-space: nowrap; }}

    .hero {{ position: relative; overflow: hidden; padding: 44px 0 52px; background: radial-gradient(circle at 85% 10%, color-mix(in srgb, var(--sec) 45%, transparent) 0 28%, transparent 29%), var(--fondo); }}
    .chips {{ display: flex; flex-wrap: wrap; gap: 8px; }}
    .chip {{ display: inline-flex; align-items: center; gap: 8px; background: var(--blanco); border: 1px solid var(--borde); border-radius: 999px; padding: 6px 14px; font-weight: 800; font-size: 14px; box-shadow: var(--sombra); }}
    .punto {{ width: 9px; height: 9px; border-radius: 50%; background: #a9a29a; }}
    .chip.abierto {{ color: #12833f; }}
    .chip.abierto .punto {{ background: #1fbf5c; box-shadow: 0 0 0 4px rgba(31,191,92,.2); animation: latido 1.6s infinite; }}
    @keyframes latido {{ 50% {{ box-shadow: 0 0 0 7px rgba(31,191,92,0); }} }}
    h1 {{ font-size: clamp(38px, 10vw, 64px); line-height: 1.05; margin: 18px 0 14px; color: var(--pri); }}
    h1 em {{ font-style: italic; color: var(--texto); }}
    .lead {{ font-size: 19px; color: var(--suave); max-width: 560px; margin: 0 0 26px; }}
    .botones {{ display: flex; flex-wrap: wrap; gap: 12px; }}
    .btn {{ display: inline-flex; align-items: center; justify-content: center; gap: 10px; padding: 14px 22px; border-radius: 14px; font-weight: 800; text-decoration: none; font-size: 17px; border: 0; cursor: pointer; font-family: inherit; transition: transform .15s; }}
    .btn:hover {{ transform: translateY(-2px); }}
    .btn svg {{ width: 22px; height: 22px; flex: none; }}
    .btn-pri {{ background: var(--pri); color: #fff; }}
    .btn-wa {{ background: var(--wa); color: #fff; box-shadow: 0 8px 20px rgba(37,211,102,.3); }}
    .btn-sec {{ background: var(--blanco); color: var(--pri); border: 2px solid var(--pri); }}
    .sello {{ margin-top: 30px; display: inline-flex; align-items: center; gap: 12px; background: var(--pri); color: #fff; border-radius: 999px; padding: 10px 20px 10px 12px; font-weight: 800; transform: rotate(-2deg); box-shadow: var(--sombra); }}
    .sello b {{ font-size: 28px; }}

    section {{ padding: 56px 0; }}
    .eyebrow {{ text-transform: uppercase; letter-spacing: .14em; font-size: 13px; font-weight: 800; color: var(--pri); margin: 0 0 4px; }}
    h2 {{ font-size: clamp(32px, 7.5vw, 46px); line-height: 1.1; margin: 0 0 12px; }}
    .intro {{ color: var(--suave); max-width: 620px; margin: 0 0 28px; }}
    .blanco {{ background: var(--blanco); }}
    .grid {{ display: grid; gap: 14px; grid-template-columns: 1fr; }}
    .card {{ background: var(--blanco); border: 1px solid var(--borde); border-radius: var(--radio); padding: 22px; box-shadow: var(--sombra); }}
    .blanco .card {{ background: var(--fondo); box-shadow: none; }}
    .icono {{ font-size: 34px; margin-bottom: 8px; }}
    .card h3 {{ margin: 0 0 4px; font-size: 26px; }}
    .card p {{ margin: 0; color: var(--suave); }}
    .estrellas {{ color: #f0a020; letter-spacing: 1px; font-size: 18px; }}

    .form {{ display: grid; gap: 14px; }}
    .form label {{ font-weight: 800; font-size: 15px; display: block; margin-bottom: 6px; }}
    .form input, .form select {{ width: 100%; font: inherit; padding: 13px 14px; border-radius: 12px; border: 2px solid var(--borde); background: var(--blanco); color: var(--texto); }}
    .form input:focus, .form select:focus {{ outline: none; border-color: var(--pri); }}
    .aviso {{ margin: 0; font-size: 15px; color: var(--suave); }}

    .horario-mapa {{ display: grid; gap: 18px; grid-template-columns: 1fr; }}
    .tabla {{ width: 100%; border-collapse: collapse; }}
    .tabla td {{ padding: 11px 0; border-bottom: 1px solid var(--borde); }}
    .tabla td:last-child {{ text-align: right; font-weight: 800; }}
    .tabla tr.hoy td {{ color: var(--pri); }}
    .tabla tr.hoy td:first-child::after {{ content: " · hoy"; font-weight: 700; }}
    .estado {{ font-weight: 900; margin-bottom: 6px; }}
    .estado.abierto {{ color: #12833f; }} .estado.cerrado {{ color: #a23b3b; }}
    .mapa {{ border-radius: var(--radio); overflow: hidden; border: 1px solid var(--borde); min-height: 340px; background: #e7e1d6; }}
    .mapa iframe {{ width: 100%; height: 100%; min-height: 340px; border: 0; }}
    address {{ font-style: normal; margin-top: 14px; }}
    .acciones {{ display: flex; flex-wrap: wrap; gap: 10px; margin-top: 16px; }}

    details {{ background: var(--blanco); border: 1px solid var(--borde); border-radius: 14px; padding: 0 18px; margin-bottom: 10px; }}
    summary {{ cursor: pointer; font-weight: 800; padding: 16px 28px 16px 0; list-style: none; position: relative; }}
    summary::-webkit-details-marker {{ display: none; }}
    summary::after {{ content: "+"; position: absolute; right: 0; top: 11px; font-size: 24px; color: var(--pri); transition: transform .2s; }}
    details[open] summary::after {{ transform: rotate(45deg); }}
    details p {{ margin: 0 0 16px; color: var(--suave); }}

    .cta {{ background: var(--pri); color: #fff; border-radius: 26px; padding: 40px 24px; text-align: center; }}
    .cta h2 {{ color: #fff; }} .cta p {{ opacity: .9; margin: 0 auto 22px; max-width: 520px; }}
    .cta .btn {{ background: #fff; color: var(--pri); }}
    footer {{ padding: 32px 0 120px; color: var(--suave); font-size: 14px; text-align: center; }}

    .fijo {{ position: fixed; z-index: 50; left: 16px; right: 16px; bottom: calc(16px + env(safe-area-inset-bottom)); display: flex; align-items: center; justify-content: center; gap: 10px; color: #fff; text-decoration: none; font-weight: 900; font-size: 17px; padding: 15px 20px; border-radius: 999px; background: var(--pri); box-shadow: 0 10px 28px rgba(0,0,0,.25); animation: entrar .5s ease .6s both; }}
    .fijo.wa {{ background: var(--wa); }}
    .fijo svg {{ width: 24px; height: 24px; flex: none; }}
    @keyframes entrar {{ from {{ transform: translateY(120%); opacity: 0; }} }}
    .js .revelar {{ opacity: 0; transform: translateY(22px); transition: opacity .6s, transform .6s; }}
    .js .revelar.visible {{ opacity: 1; transform: none; }}

    @media (min-width: 720px) {{
      .menu {{ display: flex; }}
      .grid {{ grid-template-columns: repeat(2, 1fr); }}
      .grid.tres {{ grid-template-columns: repeat(3, 1fr); }}
      .hero {{ padding: 80px 0; }}
      .horario-mapa {{ grid-template-columns: 1fr 1.3fr; align-items: stretch; }}
      .form {{ grid-template-columns: repeat(3, 1fr); }}
      .form .ancho {{ grid-column: 1 / -1; }}
      .fijo {{ left: auto; right: 24px; bottom: 24px; padding: 15px 26px; }}
      footer {{ padding-bottom: 40px; }}
    }}
    @media (min-width: 980px) {{ .grid.cuatro {{ grid-template-columns: repeat(4, 1fr); }} }}
    @media (prefers-reduced-motion: reduce) {{
      *, *::before, *::after {{ animation: none !important; transition: none !important; }}
      .js .revelar {{ opacity: 1; transform: none; }}
    }}
  </style>
  <script>document.documentElement.classList.add("js");</script>
</head>
<body>
  <div class="demo">Web de muestra creada para {e(n['nombre'])} · Diseño: Manuel, diseñador web en Sevilla · <a href="https://wa.me/34644168165">644 168 165</a></div>

  <header>
    <div class="wrap nav">
      <a class="logo" href="#inicio"><span>{n['inicial']}</span>{e(n['corto'])}</a>
      <nav class="menu" aria-label="Secciones">
        <a href="#carta">La casa</a><a href="#opiniones">Opiniones</a><a href="#reservar">Reservar</a><a href="#horario">Horario</a>
      </nav>
      <a class="tel" href="tel:{tel}">📞 Llamar</a>
    </div>
  </header>

  <main>
    <section class="hero" id="inicio">
      <div class="wrap">
        <div class="chips">
          <span class="chip"><span class="estrellas" aria-hidden="true">★★★★★</span> Muy valorado en Google</span>
          <span class="chip js-chip"><span class="punto"></span><span class="js-chip-texto">{e(n['tipo'])}</span></span>
        </div>
        <h1>{n['titular']}</h1>
        <p class="lead">{e(n['lead'])}</p>
        <div class="botones">
          {boton_hero}
          <a class="btn btn-sec" href="#horario">Ver horario</a>
        </div>
        <div class="sello"><b aria-hidden="true">{n['sello'][0]}</b>{e(n['sello'][1])}</div>
      </div>
    </section>

    <section class="blanco" id="carta">
      <div class="wrap">
        <p class="eyebrow">La casa</p>
        <h2>Lo que no te puedes perder</h2>
        <p class="intro">Lo que más piden los que ya nos conocen.</p>
        <!-- REVISAR con el negocio: platos y especialidades -->
        <div class="grid cuatro">{carta}</div>
      </div>
    </section>

    <section id="opiniones">
      <div class="wrap">
        <p class="eyebrow">Opiniones</p>
        <h2>Lo que dicen los clientes</h2>
        <!-- PONER aquí la nota y nº de reseñas de Google, y 3 reseñas reales literales con nombre e inicial -->
        <div class="grid tres">{resenas}</div>
        <p style="margin-top:22px"><a class="btn btn-sec" href="https://www.google.com/maps/search/?api=1&query={q}">Leer las reseñas en Google</a></p>
      </div>
    </section>

    <section class="blanco" id="reservar">
      <div class="wrap">
        <div class="card revelar">
          <p class="eyebrow">Reserva en 10 segundos</p>
          <h2>¿Os guardamos mesa?</h2>
          <form class="form js-form" style="margin-top:18px">
            <div><label for="dia">Día</label>
              <select id="dia" name="dia"><option>Hoy</option><option>Mañana</option><option>Este fin de semana</option><option>Otro día</option></select></div>
            <div><label for="hora">Hora</label>
              <select id="hora" name="hora"><option>Mediodía</option><option>Por la tarde</option><option>Por la noche</option></select></div>
            <div><label for="pers">Personas</label>
              <select id="pers" name="pers"><option>2</option><option>3</option><option selected>4</option><option>5</option><option>6</option><option>Más de 6</option></select></div>
            <div class="ancho"><label for="nombre">Tu nombre</label><input id="nombre" name="nombre" placeholder="Ej.: Carmen" autocomplete="given-name"></div>
            <div class="ancho">{boton_form}</div>
            <p class="ancho aviso">{aviso_form}</p>
          </form>
        </div>
      </div>
    </section>

    <section id="horario">
      <div class="wrap">
        <p class="eyebrow">Horario y ubicación</p>
        <h2>Dónde estamos</h2>
        <div class="horario-mapa">
          <div class="card revelar">
            <div class="estado js-estado" aria-live="polite">Horario</div>
            <!-- REVISAR: horario sacado de directorios, confirmar en Google Maps -->
            <table class="tabla"><tbody>{''.join(filas)}</tbody></table>
            <address><strong>{e(n['nombre'])}</strong><br>{e(n['direccion'])}<br>{e(n['cp'])}<br><a href="tel:{tel}">{telb}</a></address>
            <div class="acciones">
              <a class="btn btn-pri" href="https://www.google.com/maps/dir/?api=1&destination={q}">📍 Cómo llegar</a>
              <a class="btn btn-sec" href="tel:{tel}">📞 Llamar</a>
            </div>
          </div>
          <div class="mapa revelar"><iframe title="Mapa de {e(n['nombre'])}" loading="lazy" referrerpolicy="no-referrer-when-downgrade" src="https://maps.google.com/maps?q={q}&z=16&output=embed"></iframe></div>
        </div>
      </div>
    </section>

    <section class="blanco">
      <div class="wrap">
        <p class="eyebrow">Dudas</p>
        <h2>Preguntas frecuentes</h2>
        {faq}
      </div>
    </section>

    <section>
      <div class="wrap">
        <div class="cta revelar">
          <h2>¿Quedamos en {e(n['corto'])}?</h2>
          <p>Trae a la familia o a los amigos. Te esperamos.</p>
          <a class="btn {'js-wa' if wa else ''}" href="{('https://wa.me/' + wa) if wa else 'tel:' + tel}">{'Reservar por WhatsApp' if wa else '📞 Llamar: ' + telb}</a>
        </div>
      </div>
    </section>
  </main>

  <footer><div class="wrap">© <span class="js-year">2026</span> {e(n['nombre'])} · {e(n['direccion'])}, {e(n['cp'])}<br>Web de muestra · Diseño web: Manuel · 644 168 165</div></footer>

  {boton_fijo}

  <script>
    var WHATSAPP = {json.dumps(wa)};
    var TELEFONO = {json.dumps(tel)};
    var NEGOCIO = {json.dumps(n['nombre'])};
    var HORARIO = {horario_js};  // día (0=domingo): [[inicio, fin], ...]; [] cerrado; null consultar

    function wa(t) {{ return "https://wa.me/" + WHATSAPP + "?text=" + encodeURIComponent(t); }}
    if (WHATSAPP) document.querySelectorAll(".js-wa").forEach(function (a) {{ a.href = wa("Hola, quería reservar mesa en " + NEGOCIO + "."); }});

    document.querySelector(".js-form").addEventListener("submit", function (ev) {{
      ev.preventDefault();
      var f = ev.target, nombre = f.nombre.value.trim();
      if (!WHATSAPP) {{ window.location.href = "tel:" + TELEFONO; return; }}
      var t = "Hola, " + (nombre ? "soy " + nombre + ". Quería" : "quería") + " reservar mesa en " + NEGOCIO +
        " para " + f.pers.value + " personas, " + f.dia.value.toLowerCase() + " " + f.hora.value.toLowerCase() + ". ¿Tenéis sitio?";
      window.location.href = wa(t);
    }});

    try {{
      var p = new Intl.DateTimeFormat("en-GB", {{ timeZone: "Europe/Madrid", weekday: "short", hour: "2-digit", minute: "2-digit", hourCycle: "h23" }}).formatToParts(new Date());
      var g = function (t) {{ return (p.find(function (x) {{ return x.type === t; }}) || {{}}).value; }};
      var dia = ["Sun","Mon","Tue","Wed","Thu","Fri","Sat"].indexOf(g("weekday"));
      var hora = parseInt(g("hour"), 10) + parseInt(g("minute"), 10) / 60;
      var fila = document.querySelector('tr[data-dia="' + dia + '"]'); if (fila) fila.classList.add("hoy");
      var fr = HORARIO[dia], est = document.querySelector(".js-estado");
      if (fr === null) {{ est.textContent = "Horario de hoy: consúltanos"; }}
      else {{
        var abierto = fr.some(function (r) {{ return hora >= r[0] && hora < r[1]; }});
        est.textContent = abierto ? "● Abierto ahora" : "● Cerrado ahora";
        est.classList.add(abierto ? "abierto" : "cerrado");
        if (abierto) {{ document.querySelector(".js-chip").classList.add("abierto"); document.querySelector(".js-chip-texto").textContent = "Abierto ahora"; }}
      }}
    }} catch (e) {{}}

    var els = document.querySelectorAll(".revelar");
    if ("IntersectionObserver" in window) {{
      var io = new IntersectionObserver(function (en) {{ en.forEach(function (x) {{ if (x.isIntersecting) {{ x.target.classList.add("visible"); io.unobserve(x.target); }} }}); }}, {{ threshold: 0.12 }});
      els.forEach(function (el) {{ io.observe(el); }});
    }} else els.forEach(function (el) {{ el.classList.add("visible"); }});
    document.querySelector(".js-year").textContent = new Date().getFullYear();
  </script>
</body>
</html>
"""


if __name__ == "__main__":
    for n in NEGOCIOS:
        d = os.path.join(RAIZ, n["carpeta"])
        os.makedirs(d, exist_ok=True)
        with open(os.path.join(d, "index.html"), "w", encoding="utf-8") as fh:
            fh.write(generar(n))
        print("ok", n["carpeta"])
