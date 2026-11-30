"""Genera webs de muestra de una página para negocios locales.

Uso:  python3 _plantillas/negocio.py
Crea <carpeta>/index.html para cada negocio de NEGOCIOS.

Campos opcionales:
  telefono   ""  -> sin botones de llamar
  whatsapp   ""  -> el botón fijo y el formulario llaman (o van a reservar_url)
  reservar_url   -> enlace externo de reservas (p. ej. Treatwell) si no hay teléfono
  valoracion     -> texto del chip de la portada (por defecto "Muy valorado en Google")
  resenas  None  -> oculta la sección de opiniones
  horario  None  -> oculta la tabla y pone "consúltanos"
"""
import html, json, os, urllib.parse

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE_URL = "https://pradapozuelom-cyber.github.io/Webs-y-negocios/"

FORM_BAR = {
    "eyebrow": "Reserva en 10 segundos", "titulo": "¿Os guardamos mesa?",
    "campos": [("dia", "Día", ["Hoy", "Mañana", "Este fin de semana", "Otro día"]),
               ("hora", "Hora", ["Mediodía", "Por la tarde", "Por la noche"]),
               ("pers", "Personas", ["2", "3", "4", "5", "6", "Más de 6"])],
    "msg": "quería reservar mesa en {negocio} para {pers} personas, {dia} {hora}. ¿Tenéis sitio?",
    "boton_wa": "Reservar por WhatsApp", "boton_tel": "Llamar para reservar",
    "corto": "quería reservar mesa en {negocio}.", "menu": "Reservar",
}
FORM_CITA_PELO = {
    "eyebrow": "Pide cita en 10 segundos", "titulo": "¿Cuándo te viene bien?",
    "campos": [("serv", "Servicio", None),
               ("dia", "Día", ["Hoy", "Mañana", "Esta semana", "La semana que viene"]),
               ("hora", "Hora", ["Por la mañana", "Por la tarde", "Me da igual"])],
    "msg": "quería pedir cita en {negocio} para {serv}, {dia} {hora}. ¿Tenéis hueco?",
    "boton_wa": "Pedir cita por WhatsApp", "boton_tel": "Llamar para pedir cita",
    "corto": "quería pedir cita en {negocio}.", "menu": "Pedir cita",
}
FORM_PRESUPUESTO = {
    "eyebrow": "Presupuesto sin compromiso", "titulo": "¿Qué necesitas?",
    "campos": [("serv", "Trabajo", None),
               ("urg", "¿Para cuándo?", ["Es urgente", "Esta semana", "Sin prisa"]),
               ("zona", "Zona", ["En Sevilla capital", "En el área metropolitana"])],
    "msg": "necesito {serv} ({urg}, {zona}). ¿Me podéis dar presupuesto?",
    "boton_wa": "Pedir presupuesto", "boton_tel": "Llamar para pedir presupuesto",
    "corto": "quería pedir presupuesto a {negocio}.", "menu": "Presupuesto",
}
FORM_REPARACION = {
    "eyebrow": "Presupuesto sin compromiso", "titulo": "¿Qué le pasa?",
    "campos": [("serv", "Reparación", None),
               ("marca", "Marca", ["iPhone", "Samsung", "Xiaomi", "Otra marca"]),
               ("cuando", "¿Para cuándo?", ["Lo antes posible", "Esta semana", "Sin prisa"])],
    "msg": "necesito {serv} ({marca}, {cuando}). ¿Me decís precio?",
    "boton_wa": "Pedir presupuesto", "boton_tel": "Llamar para pedir presupuesto",
    "corto": "quería pedir presupuesto para una reparación.", "menu": "Presupuesto",
}
FORM_FLORES = {
    "eyebrow": "Encarga en 10 segundos", "titulo": "¿Qué te preparamos?",
    "campos": [("tipo", "Encargo", None),
               ("cuando", "¿Para cuándo?", ["Hoy", "Mañana", "Esta semana", "Otra fecha"]),
               ("entrega", "Entrega", ["Paso a recogerlo", "Envío a domicilio"])],
    "msg": "quería encargar {tipo} para {cuando} ({entrega}). ¿Me decís precio?",
    "boton_wa": "Encargar por WhatsApp", "boton_tel": "Llamar para encargar",
    "corto": "quería hacer un encargo en {negocio}.", "menu": "Encargar",
}

NEGOCIOS = [
    # ---------------------------------------------------------------- BARES
    {
        "carpeta": "cerveceria-karakol", "nombre": "Cervecería Karakol", "corto": "Karakol", "inicial": "K",
        "tipo": "Cervecería y tapas", "direccion": "C. Sinaí 23", "cp": "41019 Sevilla",
        "maps": "Cervecería Karakol, Calle Sinaí 23, 41019 Sevilla",
        "telefono": "636644209", "whatsapp": "34636644209",  # móvil: comprobar que tiene WhatsApp
        "color": "#b4262c", "color2": "#f2b632", "fondo": "#fbf6ee",
        "titular": "Caracoles, marisco y <em>vermut</em> como en ningún sitio",
        "lead": "Tapas de siempre, cerveza bien fría y la mejor temporada de caracoles del barrio. Ven con tiempo, que se llena.",
        "sello": ("🐌", "Temporada de caracoles"),
        "seccion": ("La casa", "Lo que no te puedes perder", "Lo que más piden los que ya nos conocen."),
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
        "horario": {1: [[11.5, 16.5], [19.5, 24]], 2: [[11.5, 16.5], [19.5, 24]], 3: [[11.5, 16.5], [19.5, 24]],
                    4: None, 5: None, 6: None, 0: None},
        "form": FORM_BAR,
        "faq": [
            ("¿Cuándo hay caracoles?", "En temporada, normalmente de primavera a principios de verano. Pregúntanos por WhatsApp si ya los tenemos."),
            ("¿Se puede reservar?", "Escríbenos por WhatsApp con el día, la hora y cuántos sois y te confirmamos."),
            ("¿Tenéis terraza?", "Sí, tenemos terraza."),
        ],
        "cta": ("¿Quedamos en Karakol?", "Trae a la familia o a los amigos. Te esperamos."),
    },
    {
        "carpeta": "athenea-bar", "nombre": "Athenea Bar", "corto": "Athenea", "inicial": "A",
        "tipo": "Bar de tapas con terraza", "direccion": "C. Estrella Canopus 25", "cp": "Pino Montano, 41015 Sevilla",
        "maps": "Athenea Bar, Calle Estrella Canopus 25, 41015 Sevilla",
        "telefono": "955294777", "whatsapp": "",  # fijo
        "color": "#1d5c63", "color2": "#e9a23b", "fondo": "#f6f3ec",
        "titular": "Tapas de barrio, <em>buen precio</em> y mejor trato",
        "lead": "El bar de Pino Montano donde se come bien, se paga lo justo y te atienden como en casa. Con terraza para las tardes de Sevilla.",
        "sello": ("☀️", "Terraza"),
        "seccion": ("La casa", "Lo que no te puedes perder", "Lo que más piden los que ya nos conocen."),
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
        "form": FORM_BAR,
        "faq": [
            ("¿Tenéis terraza?", "Sí, tenemos terraza."),
            ("¿Se puede reservar?", "Llámanos y te guardamos mesa."),
            ("¿Servís desayunos?", "Sí, abrimos por la mañana para desayunos."),
        ],
        "cta": ("¿Quedamos en Athenea?", "Trae a la familia o a los amigos. Te esperamos."),
    },
    # ---------------------------------------------------------- PELUQUERÍAS
    {
        "carpeta": "cano-stilistas", "nombre": "Cano Stilistas", "corto": "Cano Stilistas", "inicial": "C",
        "tipo": "Peluquería", "direccion": "C. Cisneo Alto 1", "cp": "Macarena, 41008 Sevilla",
        "maps": "Cano Stilistas, Calle Cisneo Alto 1, 41008 Sevilla",
        "telefono": "", "whatsapp": "",  # PENDIENTE: pedir el teléfono / WhatsApp
        "reservar_url": "https://www.treatwell.es/establecimiento/cano-stilistas/",
        "valoracion": "5,0 en Treatwell · más de 400 opiniones",
        "cifras": [("", 5.0, 1, "", "nota en Treatwell"), ("+", 400, 0, "", "opiniones"), ("", 6, 0, " días", "abiertos a la semana"), ("", 4, 0, "", "servicios estrella")],
        "color": "#7a2e4d", "color2": "#e8b4b8", "fondo": "#fbf5f4",
        "titular": "Tu pelo, en las <em>mejores manos</em> de la Macarena",
        "lead": "Corte, color y peinado con un trato que hace que vuelvas. Más de 400 clientas y clientes nos dan un 5 de 5.",
        "sello": ("✂️", "5,0 de nota media"),
        "seccion": ("Servicios", "Lo que hacemos", "Cuéntanos qué quieres y te asesoramos."),
        "carta": [
            ("✂️", "Corte", "Para ella y para él, adaptado a tu cara y a tu estilo."),
            ("🎨", "Color y mechas", "Tintes, mechas e iluminación para un color que te favorezca."),
            ("💇", "Lavar y peinar", "Para un día especial o para salir guapa de la peluquería."),
            ("👰", "Peinados y recogidos", "Bodas, comuniones y eventos."),
        ],
        "resenas": [
            ("Nota perfecta", "Una media de 5,0 sobre 5 con más de 400 opiniones en Treatwell."),
            ("Clientes que repiten", "Tantas opiniones solo se consiguen con gente que vuelve una y otra vez."),
            ("Trato cercano", "Una peluquería de barrio donde te conocen por tu nombre."),
        ],
        "resenas_titulo": "5,0 ★ en Treatwell",
        "horario": {1: [[10, 19]], 2: [[10, 19]], 3: [[10, 19]], 4: [[10, 19]], 5: [[10, 19]], 6: [[9.5, 13.5]], 0: []},
        "form": FORM_CITA_PELO,
        "servicios_form": ["un corte", "color / mechas", "lavar y peinar", "un peinado para un evento"],
        "faq": [
            ("¿Cómo pido cita?", "Reserva online en un minuto o pásate por la peluquería."),
            ("¿Qué horario tenéis?", "De lunes a viernes de 10:00 a 19:00 y los sábados de 9:30 a 13:30."),
            ("¿Dónde estáis?", "En la calle Cisneo Alto 1, en la Macarena (41008 Sevilla)."),
        ],
        "cta": ("¿Te cambias de look?", "Pide tu cita y déjate asesorar."),
    },
    {
        "carpeta": "tarik-barber-shop", "nombre": "Tarik Barber Shop", "corto": "Tarik Barber", "inicial": "T",
        "tipo": "Barbería", "direccion": "C. Arzobispo Don Nuño 6", "cp": "41006 Sevilla",
        "maps": "Tarik Barber Shop, Calle Arzobispo Don Nuño 6, 41006 Sevilla",
        "telefono": "602112240", "whatsapp": "34602112240",  # móvil: comprobar WhatsApp
        "valoracion": "Sin esperas: pide cita",
        "color": "#111418", "color2": "#c9a227", "fondo": "#f4f2ee",
        "titular": "Corte y barba <em>a navaja</em>, como debe ser",
        "lead": "Degradados, perfilados y arreglo de barba con toalla caliente. Entra, siéntate y sal como nuevo.",
        "sello": ("🔥", "Barba con toalla caliente"),
        "seccion": ("Servicios", "Lo que hacemos", "Dinos qué quieres y te lo dejamos al detalle."),
        "carta": [
            ("✂️", "Corte de pelo", "Clásico o moderno, a tijera o a máquina."),
            ("💈", "Degradado (fade)", "Degradados limpios y perfilados al milímetro."),
            ("🧔", "Arreglo de barba", "Perfilado a navaja con toalla caliente."),
            ("👦", "Corte infantil", "Para los más pequeños de la casa."),
        ],
        "resenas": None,  # PENDIENTE: añadir reseñas reales de Google
        "horario": None,  # PENDIENTE: confirmar horario
        "form": FORM_CITA_PELO,
        "servicios_form": ["un corte", "corte y barba", "un degradado", "arreglo de barba"],
        "faq": [
            ("¿Hace falta cita?", "Te recomendamos pedirla por WhatsApp para no esperar."),
            ("¿Dónde estáis?", "En la calle Arzobispo Don Nuño 6 (41006 Sevilla)."),
            ("¿Cortáis a niños?", "Sí, pregúntanos por WhatsApp."),
        ],
        "cta": ("¿Toca corte?", "Escríbenos y te buscamos hueco."),
    },
    {
        "carpeta": "crislomar-barberia", "nombre": "Crislomar Barbería", "corto": "Crislomar", "inicial": "C",
        "tipo": "Barbería", "direccion": "Av. de Emilio Lemos 43", "cp": "Sevilla Este, 41020 Sevilla",
        "maps": "Crislomar Barbería, Avenida de Emilio Lemos 43, 41020 Sevilla",
        "telefono": "693618462", "whatsapp": "34693618462",  # móvil: comprobar WhatsApp
        "valoracion": "Sin esperas: pide cita",
        "color": "#0f3d3e", "color2": "#e07a3f", "fondo": "#f3f5f2",
        "titular": "Tu barbería en <em>Sevilla Este</em>",
        "lead": "Cortes modernos, degradados y barba perfecta, en la Avenida de Emilio Lemos. Pide cita por WhatsApp y no esperes.",
        "sello": ("💈", "Emilio Lemos 43"),
        "seccion": ("Servicios", "Lo que hacemos", "Dinos qué quieres y te lo dejamos al detalle."),
        "carta": [
            ("✂️", "Corte de pelo", "Clásico o moderno, a tijera o a máquina."),
            ("💈", "Degradado (fade)", "Degradados limpios y perfilados al milímetro."),
            ("🧔", "Arreglo de barba", "Perfilado a navaja y acabado con toalla caliente."),
            ("👦", "Corte infantil", "Para los más pequeños de la casa."),
        ],
        "resenas": None,
        "horario": None,
        "form": FORM_CITA_PELO,
        "servicios_form": ["un corte", "corte y barba", "un degradado", "arreglo de barba"],
        "faq": [
            ("¿Hace falta cita?", "Te recomendamos pedirla por WhatsApp para no esperar."),
            ("¿Dónde estáis?", "En la Avenida de Emilio Lemos 43, Sevilla Este (41020)."),
            ("¿Cortáis a niños?", "Sí, pregúntanos por WhatsApp."),
        ],
        "cta": ("¿Toca corte?", "Escríbenos y te buscamos hueco."),
    },
    # ------------------------------------------------------------ SERVICIOS
    {
        "carpeta": "electroservi", "nombre": "ElectroServi", "corto": "ElectroServi", "inicial": "E",
        "tipo": "Electricista en Sevilla", "direccion": "Servicio a domicilio", "cp": "Sevilla y alrededores",
        "maps": "Sevilla", "sin_local": True,
        "telefono": "604918819", "whatsapp": "34604918819",  # móvil: comprobar WhatsApp
        "valoracion": "8,5/10 en Cronoshare · 43 trabajos", "sin_estrellas": True,
        "cifras": [("+", 15, 0, "", "años de experiencia"), ("", 43, 0, "", "trabajos en Cronoshare"), ("", 8.5, 1, "/10", "nota de clientes"), ("", 1, 0, " año", "de garantía")],
        "color": "#123a6b", "color2": "#ffc400", "fondo": "#f3f6fa",
        "titular": "Tu electricista de confianza en <em>Sevilla</em>",
        "lead": "Más de 15 años arreglando, instalando y renovando instalaciones eléctricas. Te atendemos de lunes a domingo y te damos 1 año de garantía.",
        "sello": ("⚡", "1 año de garantía"),
        "seccion": ("Servicios", "Lo que hacemos", "Desde un enchufe que no va hasta la instalación completa de tu casa o tu local."),
        "carta": [
            ("🔌", "Averías", "Saltan los plomos, no hay luz, un enchufe que no funciona… Lo localizamos y lo arreglamos."),
            ("💡", "Iluminación", "Cambio a LED, lámparas, focos y reformas de iluminación."),
            ("🏠", "Domótica", "Automatiza luces, persianas y más desde el móvil."),
            ("🧰", "Instalaciones", "Instalaciones nuevas, ampliaciones y renovación de cuadros eléctricos."),
        ],
        "resenas": [
            ("Clientes satisfechos", "Una nota de 8,5 sobre 10 en Cronoshare."),
            ("Experiencia", "Más de 15 años de oficio y 43 trabajos hechos solo a través de Cronoshare."),
            ("Garantía", "Todos los trabajos con 1 año de garantía."),
        ],
        "resenas_titulo": "Trabajos que hablan por nosotros",
        "horario": None,
        "horario_texto": "Atención telefónica de lunes a domingo",
        "form": FORM_PRESUPUESTO,
        "servicios_form": ["arreglar una avería", "cambiar la iluminación", "una instalación nueva", "renovar el cuadro eléctrico", "domótica"],
        "faq": [
            ("¿Atendéis urgencias?", "Llámanos o escríbenos por WhatsApp y te decimos cuándo podemos ir."),
            ("¿Dais garantía?", "Sí, todos los trabajos tienen 1 año de garantía."),
            ("¿El presupuesto cuesta algo?", "No, te damos presupuesto sin compromiso."),
            ("¿Qué zonas cubrís?", "Sevilla capital y alrededores."),
        ],
        "cta": ("¿Tienes un problema con la luz?", "Escríbenos y te damos presupuesto sin compromiso."),
    },
    # ------------------------------------------------------------ COMERCIOS
    {
        "carpeta": "floristeria-orquidea", "nombre": "Floristería Orquídea", "corto": "Orquídea", "inicial": "O",
        "tipo": "Floristería", "direccion": "Av. 28 de Febrero 28", "cp": "41970 Santiponce, Sevilla",
        "maps": "Floristería Orquídea, Avenida 28 de Febrero 28, Santiponce, Sevilla",
        "telefono": "610862233", "whatsapp": "34610862233",  # móvil: comprobar WhatsApp
        "valoracion": "Entrega a domicilio",
        "color": "#6b3f8f", "color2": "#f4a6c0", "fondo": "#fbf7fb",
        "titular": "Flores frescas para <em>cada momento</em>",
        "lead": "Ramos, centros y arreglos hechos a mano en Santiponce. Encárgalo por WhatsApp y te lo llevamos a casa.",
        "sello": ("🌸", "Te lo llevamos a casa"),
        "seccion": ("Encargos", "Lo que preparamos", "Cuéntanos la ocasión y te lo preparamos a tu gusto."),
        "carta": [
            ("💐", "Ramos", "Para un cumpleaños, un aniversario o porque sí."),
            ("🌷", "Centros de flores", "Para regalar o para decorar la casa."),
            ("💍", "Bodas y comuniones", "Ramos de novia, decoración y detalles."),
            ("🕊️", "Coronas y condolencias", "Con todo el respeto y a tiempo."),
        ],
        "resenas": None,
        "horario": None,
        "form": FORM_FLORES,
        "servicios_form": ["un ramo", "un centro de flores", "flores para una boda", "una corona"],
        "faq": [
            ("¿Hacéis envíos?", "Sí, hacemos entregas a domicilio. Pregúntanos por WhatsApp."),
            ("¿Puedo encargar para hoy?", "Escríbenos y te decimos si llegamos a tiempo."),
            ("¿Dónde estáis?", "En la Avenida 28 de Febrero 28, Santiponce."),
        ],
        "cta": ("¿A quién le alegras el día?", "Encarga tus flores por WhatsApp en un minuto."),
    },
    {
        "carpeta": "serviphone", "nombre": "ServiPhone", "corto": "ServiPhone", "inicial": "S",
        "tipo": "Reparación de móviles", "direccion": "Ctra. de Carmona 40", "cp": "41008 Sevilla",
        "maps": "ServiPhone, Carretera de Carmona 40, 41008 Sevilla",
        "telefono": "664515722", "whatsapp": "34664515722",  # móvil: comprobar WhatsApp
        "valoracion": "Servicio técnico en Sevilla",
        "color": "#0b2545", "color2": "#00e0c6", "fondo": "#f2f6f9",
        "titular": "¿Pantalla rota? <em>Te lo arreglamos</em>",
        "lead": "Reparamos móviles, tablets, ordenadores y consolas en la Carretera de Carmona. Pide presupuesto por WhatsApp con una foto y te decimos precio.",
        "sello": ("📱", "Presupuesto por WhatsApp"),
        "seccion": ("Servicios", "Qué arreglamos", "Cuéntanos qué le pasa y te damos presupuesto sin compromiso."),
        "carta": [
            ("📱", "Pantallas", "Cambio de pantalla y cristal para las principales marcas."),
            ("🔋", "Baterías", "¿Tu móvil no aguanta el día? Te cambiamos la batería."),
            ("💻", "Ordenadores y tablets", "Reparación, limpieza y puesta a punto."),
            ("🎮", "Consolas", "Mandos, lectores, puertos de carga y más."),
        ],
        "resenas": None,
        "horario": None,
        "form": FORM_REPARACION,
        "servicios_form": ["cambiar la pantalla", "cambiar la batería", "arreglar el puerto de carga", "reparar una tablet u ordenador", "reparar una consola"],
        "faq": [
            ("¿Cuánto cuesta?", "Depende del modelo. Escríbenos por WhatsApp con la marca y el modelo y te damos precio."),
            ("¿Vendéis móviles?", "Sí, también vendemos móviles."),
            ("¿Dónde estáis?", "En la Carretera de Carmona 40, 41008 Sevilla."),
        ],
        "cta": ("¿Qué le pasa a tu móvil?", "Mándanos un WhatsApp y te decimos precio sin compromiso."),
    },
]

DIAS = [(1, "Lunes"), (2, "Martes"), (3, "Miércoles"), (4, "Jueves"), (5, "Viernes"), (6, "Sábado"), (0, "Domingo")]
WA_SVG = '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M12.04 2C6.58 2 2.13 6.45 2.13 11.91c0 1.75.46 3.45 1.32 4.95L2.05 22l5.25-1.38a9.9 9.9 0 0 0 4.74 1.21h.01c5.46 0 9.9-4.45 9.9-9.91A9.86 9.86 0 0 0 12.04 2Zm5.8 14.03c-.24.68-1.42 1.3-1.95 1.35-.5.05-.97.23-3.27-.68-2.77-1.09-4.52-3.92-4.66-4.1-.13-.18-1.11-1.48-1.11-2.82 0-1.34.7-2 .95-2.27.25-.27.54-.34.72-.34l.52.01c.17 0 .39-.06.61.47.24.56.79 1.92.86 2.06.07.14.11.3.02.48-.09.18-.14.3-.27.46l-.41.48c-.14.13-.28.28-.12.55.16.27.71 1.17 1.52 1.89 1.05.93 1.93 1.22 2.2 1.36.27.13.43.11.59-.07.16-.18.68-.8.86-1.07.18-.27.36-.23.61-.14.25.09 1.59.75 1.86.89.27.13.45.2.52.32.07.11.07.66-.17 1.33Z"/></svg>'


def hhmm(x):
    if x >= 24:
        return "0:00"
    return f"{int(x)}:{round((x - int(x)) * 60):02d}"


def tel_bonito(t):
    return f"{t[0:3]} {t[3:5]} {t[5:7]} {t[7:9]}"


def generar(n):
    e = html.escape
    q = urllib.parse.quote(n["maps"])
    tel = "+34" + n["telefono"] if n["telefono"] else ""
    telb = tel_bonito(n["telefono"]) if tel else ""
    wa = n["whatsapp"]
    rurl = n.get("reservar_url", "")
    url = BASE_URL + n["carpeta"] + "/"
    form = n["form"]
    sin_local = n.get("sin_local", False)

    # Acción principal: WhatsApp > teléfono > reserva online
    if wa:
        principal = ("https://wa.me/" + wa, WA_SVG + " " + e(form["boton_wa"]), "wa", True)
    elif tel:
        principal = ("tel:" + tel, "📞 " + e(form["boton_tel"]), "pri", False)
    else:
        principal = (rurl, "📅 Reservar cita online", "pri", False)
    p_href, p_txt, p_cls, p_js = principal
    js_wa = " js-wa" if p_js else ""

    # Horario
    if n["horario"] is None:
        horario_html = f'<p class="estado">{e(n.get("horario_texto", "Horario: consúltanos"))}</p><!-- PENDIENTE: confirmar horario -->'
    else:
        filas = []
        for d, nom in DIAS:
            fr = n["horario"].get(d)
            txt = "Consultar" if fr is None else ("Cerrado" if not fr else " y ".join(f"{hhmm(a)} – {hhmm(b)}" for a, b in fr))
            filas.append(f'<tr data-dia="{d}"><td>{nom}</td><td>{txt}</td></tr>')
        horario_html = ('<div class="estado js-estado" aria-live="polite">Horario</div>'
                        '<!-- REVISAR: horario sacado de directorios, confirmar en Google Maps -->'
                        f'<table class="tabla"><tbody>{"".join(filas)}</tbody></table>')

    carta = "\n".join(f'<article class="card revelar"><div class="icono" aria-hidden="true">{i}</div><h3>{e(t)}</h3><p>{e(p)}</p></article>'
                      for i, t, p in n["carta"])

    if n["resenas"]:
        resenas = "\n".join(f'<article class="card revelar">{"" if n.get("sin_estrellas") else '<span class="estrellas" aria-hidden="true">★★★★★</span>'}<h3>{e(t)}</h3><p>{e(p)}</p></article>'
                            for t, p in n["resenas"])
        sec_resenas = f"""
    <section id="opiniones">
      <div class="wrap">
        <p class="eyebrow">Opiniones</p>
        <h2>{e(n.get('resenas_titulo', 'Lo que dicen los clientes'))}</h2>
        <!-- PONER aquí la nota y nº de reseñas de Google, y 3 reseñas reales literales con nombre e inicial -->
        <p class="desliza">Desliza para ver más →</p>
        <div class="carrusel">{resenas}</div>
        <p style="margin-top:22px"><a class="btn btn-sec" href="https://www.google.com/maps/search/?api=1&query={q}">Leer las reseñas en Google</a></p>
      </div>
    </section>"""
        menu_op = '<a href="#opiniones">Opiniones</a>'
    else:
        sec_resenas = "\n    <!-- PENDIENTE: sección de opiniones (añadir reseñas reales de Google) -->"
        menu_op = ""

    # Formulario
    campos = []
    for cid, label, opts in form["campos"]:
        if opts is None:
            opts = n.get("servicios_form", ["información"])
        o = "".join(f"<option>{e(x)}</option>" for x in opts)
        campos.append(f'<div><label for="{cid}">{e(label)}</label><select id="{cid}" name="{cid}">{o}</select></div>')
    if wa:
        boton_form = f'<button class="btn btn-wa" type="submit" style="width:100%">{WA_SVG} Enviar por WhatsApp</button>'
        aviso = "Se abrirá WhatsApp con el mensaje ya escrito. Solo tienes que darle a enviar."
    elif tel:
        boton_form = f'<button class="btn btn-pri" type="submit" style="width:100%">📞 {e(form["boton_tel"])}</button>'
        aviso = "Te atendemos por teléfono."
    else:
        boton_form = '<button class="btn btn-pri" type="submit" style="width:100%">📅 Reservar online</button>'
        aviso = "Te llevamos a la página de reservas."

    tel_header = f'<a class="tel" href="tel:{tel}">📞 Llamar</a>' if tel else (f'<a class="tel" href="{rurl}">📅 Reservar</a>' if rurl else "")
    tel_addr = f'<br><a href="tel:{tel}">{telb}</a>' if tel else ""
    tel_btn = f'<a class="btn btn-sec" href="tel:{tel}">📞 Llamar</a>' if tel else ""
    chip = n.get("valoracion", "Muy valorado en Google")
    items = "".join(f"<span>{e(t)}</span>" for _, t, _ in n["carta"]) * 3
    marquee = f'<div class="marquee" aria-hidden="true"><div class="track">{items}{items}</div></div>'
    if n.get("cifras"):
        cs = "".join(f'<div class="cifra revelar"><strong data-num="{v}" data-dec="{d}" data-pre="{e(pre)}" data-suf="{e(suf)}">{e(pre)}{str(v).replace(".", ",")}{e(suf)}</strong><span>{e(lab)}</span></div>'
                     for pre, v, d, suf, lab in n["cifras"])
        cifras = f'<section style="padding:36px 0 8px"><div class="wrap"><div class="cifras">{cs}</div></div></section>'
    else:
        cifras = ""
    estrellas_chip = '<span class="estrellas" aria-hidden="true">★★★★★</span> ' if n["resenas"] and not n.get("sin_estrellas") else ""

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
    .logo span {{ width: 40px; height: 40px; border-radius: 50%; background: #fff; color: var(--pri); display: grid; place-items: center; font-size: 22px; flex: none; }}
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
    .estado {{ font-weight: 900; margin: 0 0 6px; }}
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

    /* ===== Estilo "impacto" ===== */
    .hero {{ min-height: 88svh; display: flex; align-items: center; color: #fff; isolation: isolate;
      background: linear-gradient(160deg, var(--pri) 0%, color-mix(in srgb, var(--pri) 55%, #000) 100%); }}
    .hero .wrap {{ position: relative; z-index: 2; }}
    .blob {{ position: absolute; border-radius: 50%; filter: blur(60px); opacity: .55; z-index: 1; animation: flotar 12s ease-in-out infinite; pointer-events: none; }}
    .blob.b1 {{ width: 340px; height: 340px; background: var(--sec); right: -120px; top: -60px; }}
    .blob.b2 {{ width: 280px; height: 280px; background: color-mix(in srgb, var(--sec) 50%, #fff); left: -140px; bottom: -80px; animation-delay: -6s; }}
    @keyframes flotar {{ 50% {{ transform: translate(-30px, 40px) scale(1.12); }} }}
    .hero h1 {{ color: #fff; font-size: clamp(44px, 12vw, 84px); line-height: 1; letter-spacing: -.01em; }}
    .hero h1 em {{ color: var(--sec); }}
    .hero .lead {{ color: rgba(255,255,255,.86); }}
    .hero .chip {{ background: rgba(255,255,255,.12); border-color: rgba(255,255,255,.25); color: #fff; box-shadow: none; backdrop-filter: blur(6px); -webkit-backdrop-filter: blur(6px); }}
    .hero .chip.abierto {{ color: #8ff0b4; }}
    .btn-ghost {{ background: transparent; color: #fff; border: 2px solid rgba(255,255,255,.55); }}
    .hero .btn-pri {{ background: var(--sec); color: var(--texto); }}
    .hero .sello {{ background: var(--sec); color: var(--texto); }}
    .scroll-hint {{ display: block; margin-top: 34px; font-size: 13px; letter-spacing: .14em; text-transform: uppercase; opacity: .7; animation: bajar 1.8s ease-in-out infinite; }}
    @keyframes bajar {{ 50% {{ transform: translateY(6px); }} }}

    .marquee {{ background: var(--sec); color: var(--texto); overflow: hidden; white-space: nowrap; padding: 14px 0; font-weight: 900; font-size: 18px; text-transform: uppercase; letter-spacing: .06em; }}
    .marquee .track {{ display: inline-flex; gap: 38px; animation: cinta 26s linear infinite; padding-left: 38px; }}
    .marquee span::after {{ content: "✦"; margin-left: 38px; opacity: .6; }}
    @keyframes cinta {{ to {{ transform: translateX(-50%); }} }}

    .cifras {{ display: grid; grid-template-columns: repeat(2, 1fr); gap: 12px; }}
    .cifra {{ background: var(--blanco); border: 1px solid var(--borde); border-radius: var(--radio); padding: 20px 14px; text-align: center; box-shadow: var(--sombra); }}
    .cifra strong {{ display: block; font-family: "DM Serif Display", Georgia, serif; font-size: 40px; color: var(--pri); line-height: 1.1; }}
    .cifra span {{ font-size: 14px; color: var(--suave); font-weight: 700; }}

    .icono {{ width: 60px; height: 60px; border-radius: 18px; display: grid; place-items: center; font-size: 30px;
      background: linear-gradient(135deg, var(--pri), color-mix(in srgb, var(--pri) 60%, var(--sec))); box-shadow: 0 8px 18px color-mix(in srgb, var(--pri) 35%, transparent); margin-bottom: 14px; }}
    .card {{ transition: transform .25s ease, box-shadow .25s ease; }}
    .card:hover {{ transform: translateY(-4px); box-shadow: 0 16px 36px rgba(0,0,0,.12); }}

    .carrusel {{ display: grid; grid-auto-flow: column; grid-auto-columns: 84%; gap: 14px; overflow-x: auto; scroll-snap-type: x mandatory; padding: 4px 2px 14px; -webkit-overflow-scrolling: touch; }}
    .carrusel > * {{ scroll-snap-align: start; }}
    .desliza {{ font-size: 14px; color: var(--suave); font-weight: 700; margin: 0 0 12px; }}

    .cta {{ background: linear-gradient(135deg, var(--pri), color-mix(in srgb, var(--pri) 55%, #000)); position: relative; overflow: hidden; }}
    .cta::after {{ content: ""; position: absolute; width: 260px; height: 260px; border-radius: 50%; background: var(--sec); opacity: .25; right: -80px; top: -90px; filter: blur(10px); }}
    .cta > * {{ position: relative; z-index: 1; }}
    .cta .btn {{ background: var(--sec); color: var(--texto); animation: latir 2.2s ease-in-out infinite; }}
    @keyframes latir {{ 50% {{ transform: scale(1.05); }} }}
    .fijo::after {{ content: ""; position: absolute; inset: -4px; border-radius: inherit; box-shadow: 0 0 0 0 currentColor; animation: brillo 2.4s ease-out infinite; color: inherit; opacity: .5; pointer-events: none; }}
    .fijo.wa::after {{ color: #25d366; }}
    @keyframes brillo {{ 0% {{ box-shadow: 0 0 0 0 color-mix(in srgb, currentColor 70%, transparent); }} 100% {{ box-shadow: 0 0 0 16px transparent; }} }}

    @media (min-width: 720px) {{
      .carrusel {{ grid-auto-flow: row; grid-template-columns: repeat(3, 1fr); overflow: visible; }}
      .desliza {{ display: none; }}
      .cifras {{ grid-template-columns: repeat(4, 1fr); }}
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
        <a href="#servicios">{e(n['seccion'][0])}</a>{menu_op}<a href="#reservar">{e(form['menu'])}</a><a href="#horario">Horario</a>
      </nav>
      {tel_header}
    </div>
  </header>

  <main>
    <section class="hero" id="inicio">
      <div class="blob b1" aria-hidden="true"></div><div class="blob b2" aria-hidden="true"></div>
      <div class="wrap">
        <div class="chips">
          <span class="chip">{estrellas_chip}{e(chip)}</span>
          <span class="chip js-chip"><span class="punto"></span><span class="js-chip-texto">{e(n['tipo'])}</span></span>
        </div>
        <h1>{n['titular']}</h1>
        <p class="lead">{e(n['lead'])}</p>
        <div class="botones">
          <a class="btn btn-{p_cls}{js_wa}" href="{p_href}">{p_txt}</a>
          {'<a class="btn btn-ghost" href="#servicios">Ver servicios</a>' if sin_local else '<a class="btn btn-ghost" href="#horario">Cómo llegar</a>'}
        </div>
        <div class="sello"><b aria-hidden="true">{n['sello'][0]}</b>{e(n['sello'][1])}</div>
        <span class="scroll-hint" aria-hidden="true">↓ Desliza</span>
      </div>
    </section>
    {marquee}
    {cifras}

    <section class="blanco" id="servicios">
      <div class="wrap">
        <p class="eyebrow">{e(n['seccion'][0])}</p>
        <h2>{e(n['seccion'][1])}</h2>
        <p class="intro">{e(n['seccion'][2])}</p>
        <!-- REVISAR con el negocio: servicios / especialidades exactas -->
        <div class="grid cuatro">{carta}</div>
      </div>
    </section>
{sec_resenas}

    <section class="blanco" id="reservar">
      <div class="wrap">
        <div class="card revelar">
          <p class="eyebrow">{e(form['eyebrow'])}</p>
          <h2>{e(form['titulo'])}</h2>
          <form class="form js-form" style="margin-top:18px">
            {''.join(campos)}
            <div class="ancho"><label for="nombre">Tu nombre</label><input id="nombre" name="nombre" placeholder="Ej.: Carmen" autocomplete="given-name"></div>
            <div class="ancho">{boton_form}</div>
            <p class="ancho aviso">{aviso}</p>
          </form>
        </div>
      </div>
    </section>

    <section id="horario">
      <div class="wrap">
        <p class="eyebrow">{'Zona de trabajo' if sin_local else 'Horario y ubicación'}</p>
        <h2>{'Dónde trabajamos' if sin_local else 'Dónde estamos'}</h2>
        <div class="horario-mapa">
          <div class="card revelar">
            {horario_html}
            <address><strong>{e(n['nombre'])}</strong><br>{e(n['direccion'])}<br>{e(n['cp'])}{tel_addr}</address>
            <div class="acciones">
              {'' if sin_local else f'<a class="btn btn-pri" href="https://www.google.com/maps/dir/?api=1&destination={q}">📍 Cómo llegar</a>'}
              {tel_btn}
            </div>
          </div>
          <div class="mapa revelar"><iframe title="Mapa de {e(n['nombre'])}" loading="lazy" referrerpolicy="no-referrer-when-downgrade" src="https://maps.google.com/maps?q={q}&z={12 if sin_local else 16}&output=embed"></iframe></div>
        </div>
      </div>
    </section>

    <section class="blanco">
      <div class="wrap">
        <p class="eyebrow">Dudas</p>
        <h2>Preguntas frecuentes</h2>
        {''.join(f'<details class="revelar"><summary>{e(a)}</summary><p>{e(b)}</p></details>' for a, b in n["faq"])}
      </div>
    </section>

    <section>
      <div class="wrap">
        <div class="cta revelar">
          <h2>{e(n['cta'][0])}</h2>
          <p>{e(n['cta'][1])}</p>
          <a class="btn{js_wa}" href="{p_href}">{p_txt}</a>
        </div>
      </div>
    </section>
  </main>

  <footer><div class="wrap">© <span class="js-year">2026</span> {e(n['nombre'])} · {e(n['direccion'])}, {e(n['cp'])}<br>Web de muestra · Diseño web: Manuel · 644 168 165</div></footer>

  <a class="fijo{' wa' if wa else ''}{js_wa}" href="{p_href}">{p_txt}</a>

  <script>
    var WHATSAPP = {json.dumps(wa)};
    var TELEFONO = {json.dumps(tel)};
    var RESERVAR = {json.dumps(rurl)};
    var NEGOCIO = {json.dumps(n['nombre'])};
    var MENSAJE = {json.dumps(form['msg'])};
    var MENSAJE_CORTO = {json.dumps(form['corto'])};
    var HORARIO = {json.dumps({str(k): v for k, v in n['horario'].items()}) if n['horario'] else 'null'};

    function wa(t) {{ return "https://wa.me/" + WHATSAPP + "?text=" + encodeURIComponent(t); }}
    if (WHATSAPP) document.querySelectorAll(".js-wa").forEach(function (a) {{ a.href = wa("Hola, " + MENSAJE_CORTO.replace("{{negocio}}", NEGOCIO)); }});

    document.querySelector(".js-form").addEventListener("submit", function (ev) {{
      ev.preventDefault();
      var f = ev.target, nombre = f.nombre.value.trim();
      if (!WHATSAPP) {{ window.location.href = TELEFONO ? "tel:" + TELEFONO : RESERVAR; return; }}
      var t = MENSAJE.replace("{{negocio}}", NEGOCIO).replace(/\\{{(\\w+)\\}}/g, function (_, k) {{ if (!f[k]) return ""; var v = f[k].value; return v.charAt(0).toLowerCase() + v.slice(1); }});
      if (nombre) t = "soy " + nombre + ". " + t.charAt(0).toUpperCase() + t.slice(1);
      window.location.href = wa("Hola, " + t);
    }});

    try {{
      if (HORARIO) {{
        var p = new Intl.DateTimeFormat("en-GB", {{ timeZone: "Europe/Madrid", weekday: "short", hour: "2-digit", minute: "2-digit", hourCycle: "h23" }}).formatToParts(new Date());
        var g = function (t) {{ return (p.find(function (x) {{ return x.type === t; }}) || {{}}).value; }};
        var dia = ["Sun","Mon","Tue","Wed","Thu","Fri","Sat"].indexOf(g("weekday"));
        var hora = parseInt(g("hour"), 10) + parseInt(g("minute"), 10) / 60;
        var fila = document.querySelector('tr[data-dia="' + dia + '"]'); if (fila) fila.classList.add("hoy");
        var fr = HORARIO[dia], est = document.querySelector(".js-estado");
        if (fr === null || fr === undefined) {{ est.textContent = "Horario de hoy: consúltanos"; }}
        else {{
          var abierto = fr.some(function (r) {{ return hora >= r[0] && hora < r[1]; }});
          est.textContent = abierto ? "● Abierto ahora" : "● Cerrado ahora";
          est.classList.add(abierto ? "abierto" : "cerrado");
          if (abierto) {{ document.querySelector(".js-chip").classList.add("abierto"); document.querySelector(".js-chip-texto").textContent = "Abierto ahora"; }}
        }}
      }}
    }} catch (e) {{}}

    // Números que cuentan solos
    function contar(el) {{
      var fin = parseFloat(el.dataset.num), dec = parseInt(el.dataset.dec || "0", 10), t0 = null;
      var pre = el.dataset.pre || "", suf = el.dataset.suf || "";
      function paso(t) {{
        if (!t0) t0 = t; var k = Math.min((t - t0) / 1200, 1), v = fin * (1 - Math.pow(1 - k, 3));
        el.textContent = pre + v.toFixed(dec).replace(".", ",") + suf;
        if (k < 1) requestAnimationFrame(paso);
      }}
      requestAnimationFrame(paso);
    }}
    if ("IntersectionObserver" in window && !matchMedia("(prefers-reduced-motion: reduce)").matches) {{
      var io2 = new IntersectionObserver(function (en) {{ en.forEach(function (x) {{ if (x.isIntersecting) {{ contar(x.target); io2.unobserve(x.target); }} }}); }}, {{ threshold: .6 }});
      document.querySelectorAll("[data-num]").forEach(function (el) {{ io2.observe(el); }});
    }}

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
    import sys
    solo = sys.argv[1:]
    for n in NEGOCIOS:
        if solo and n["carpeta"] not in solo:
            continue
        d = os.path.join(RAIZ, n["carpeta"])
        os.makedirs(d, exist_ok=True)
        with open(os.path.join(d, "index.html"), "w", encoding="utf-8") as fh:
            fh.write(generar(n))
        print("ok", n["carpeta"])
