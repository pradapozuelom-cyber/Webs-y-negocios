# Web de la Agrupación del Rosario de San Jerónimo — Publicación y mantenimiento

Carpeta de la web: `web_agrupacion/`
- `index.html` — la web (diseño y funcionamiento).
- `datos.js` — **todo lo que cambia durante el año**: cultos, avisos, horarios, precios de papeletas, días de reparto, cuotas, documentos, titulares.
- `fotos/` — fotos de los titulares.
- `../hermandad_demo/Rosario_San_Jeronimo_propuesta.html` — versión en un solo archivo para enseñarla en el móvil.

## 1. Antes de publicar (cuando el hermano mayor dé el visto bueno)
Pedir a la Agrupación:
- [ ] Escudo en buena calidad (para la cabecera).
- [ ] Horarios reales de templo, secretaría y misas.
- [ ] Cultos del año con fecha y hora.
- [ ] Precios de papeletas, días de reparto y cuota anual.
- [ ] Teléfono o correo de secretaría (a donde llegarán las solicitudes de alta y de papeleta).
- [ ] Los documentos en PDF (solicitud de ingreso, SEPA, autorización de menores, reglas).
- [ ] Texto de su política de privacidad (o lo redactamos con ellos).
- [ ] Quién de la junta pasará las novedades para el mantenimiento.

Después, en `datos.js`, quitar las marcas `ejemplo: true` de lo confirmado.

## 2. Publicar con dominio propio (sin "claude" en la dirección)
1. **Dominio a nombre de la Agrupación** (unos 10 €/año): por ejemplo `rosariosanjeronimo.es` o `agrupacionrosariosanjeronimo.es`. Se compra en un registrador como DonDominio, IONOS o Hostinger. Mejor que lo pague y lo tenga la Agrupación a su nombre.
2. **Alojamiento gratuito** para webs como esta: Netlify, Cloudflare Pages o GitHub Pages. Se sube la carpeta `web_agrupacion/` y se conecta el dominio.
3. En `index.html`, **borrar la línea** `<meta name="robots" content="noindex">`. Está puesta para que la propuesta no salga en Google antes de tiempo.
4. **Google:** dar de alta el dominio en Google Search Console y enviar la dirección. En unos días aparece al buscar "Rosario de San Jerónimo". Crear también su ficha en Google Maps (Perfil de empresa) con la dirección de la parroquia.
5. **Formularios reales:** conectar los formularios de alta y papeleta para que lleguen al correo de secretaría. Netlify Forms o Formspree tienen opciones gratuitas. Ahora mismo solo muestran la confirmación en pantalla.

## 3. Mantenimiento (20 €/mes)
Peticiones típicas y dónde se cambian:
| Petición | Dónde |
|---|---|
| Nuevo culto o cambio de fecha/hora | `datos.js` → `cultos` |
| Aviso nuevo (cuotas, igualá, caridad…) | `datos.js` → `avisos` |
| Cambio de horario del templo o secretaría | `datos.js` → `horarios` |
| Precios de papeleta o días de reparto | `datos.js` → `papeletas` |
| Fecha de la salida (cuenta atrás) | `datos.js` → `salida` |
| Foto nueva de un titular | `fotos/` + `datos.js` → `titulares` |
| Documento PDF nuevo | `documentos/` + `datos.js` → `documentos` |

Para pedírselo a Claude basta con decir, por ejemplo: *"En la web de la agrupación, cambia la misa de los sábados a las 19:00 y añade un aviso de la Función Principal el 15 de mayo"*. Claude edita `datos.js`, comprueba la web y la deja lista para volver a subir.
