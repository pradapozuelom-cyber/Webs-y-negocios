/*
  DATOS DE LA WEB — Agrupación Parroquial de Nuestra Señora del Rosario (San Jerónimo, Sevilla)

  MANTENIMIENTO: casi todo lo que cambia durante el año está aquí.
  Para cambiar un horario, un culto, un aviso o un precio, se edita este archivo y se vuelve a publicar.
  Los datos marcados con "ejemplo: true" son de muestra y hay que confirmarlos con la agrupación.
*/
window.DATOS = {
  nombre: "Agrupación Parroquial de Nuestra Señora del Rosario",
  nombreCorto: "Rosario de San Jerónimo",
  sede: "Parroquia de Nuestra Señora del Rosario",
  direccion: "C/ Boquerón, 23 · San Jerónimo · 41015 Sevilla",
  mapa: "https://www.google.com/maps/search/?api=1&query=Parroquia+Nuestra+Se%C3%B1ora+del+Rosario+Calle+Boquer%C3%B3n+23+Sevilla",
  telefonoSecretaria: "", // pendiente: añadir teléfono o WhatsApp de secretaría
  email: "",              // pendiente: añadir correo de secretaría
  redes: { x: "https://x.com/aprosariosj" },

  // Estación de penitencia (cuenta atrás de la portada)
  salida: { titulo: "Sábado de Pasión", fecha: "2027-03-20T17:30:00", lugar: "Salida prevista desde la Parroquia" },

  titulares: [
    { id: "senor", nombre: "Señor del Amor en su Divina Misericordia", corto: "Señor del Amor", foto: "fotos/senor.jpg", pos: "center 18%",
      texto: "Imagen tallada por Mariano Sánchez del Pino y bendecida en 2015. Titular cristífero de la Agrupación, preside el Vía Crucis de Cuaresma." },
    { id: "salud", nombre: "María Santísima de la Salud", corto: "Virgen de la Salud", foto: "fotos/salud.jpg", pos: "center 30%",
      texto: "Dolorosa de Mariano Sánchez del Pino, bendecida en 2016. Acompaña al Señor del Amor en la estación de penitencia del Sábado de Pasión." },
    { id: "rosario", nombre: "Nuestra Señora del Rosario", corto: "Virgen del Rosario", foto: "fotos/rosario.jpg", pos: "center 12%",
      texto: "Titular de gloria. La imagen fue donada por las Hermanas de la Cruz y fue venerada por Santa Ángela de la Cruz. Procesiona por el barrio en el mes de octubre." },
  ],

  // Cultos del año. fecha en formato AAAA-MM-DD; hora "" si está por confirmar.
  cultos: [
    { titulo: "Vía Crucis con el Señor del Amor", fecha: "2027-03-05", hora: "", tipo: "Cuaresma", ejemplo: true },
    { titulo: "Reparto de papeletas de sitio", fecha: "2027-03-01", hora: "19:00", tipo: "Secretaría", ejemplo: true },
    { titulo: "Estación de penitencia", fecha: "2027-03-20", hora: "17:30", tipo: "Sábado de Pasión" },
    { titulo: "Salida de Nuestra Señora del Rosario", fecha: "2027-10-09", hora: "", tipo: "Gloria", ejemplo: true },
  ],

  avisos: [
    { titulo: "Cuotas 2027", texto: "Ya puedes domiciliar tu cuota anual con el formulario de alta o en secretaría.", ejemplo: true },
    { titulo: "Igualá de costaleros", texto: "Consulta día y hora con los capataces en secretaría.", ejemplo: true },
    { titulo: "Bolsa de caridad", texto: "Recogida de alimentos para las familias del barrio en la parroquia.", ejemplo: true },
  ],

  // Horarios. dias: 0=domingo … 6=sábado. Se usan para el indicador "Abierto ahora".
  horarios: {
    templo: { ejemplo: true, tramos: [
      { dias: [1,2,3,4,5], de: "09:00", a: "13:00" }, { dias: [1,2,3,4,5], de: "18:00", a: "21:00" },
      { dias: [6], de: "10:00", a: "13:00" }, { dias: [0], de: "10:00", a: "14:00" } ] },
    secretaria: { ejemplo: true, tramos: [ { dias: [2,4], de: "19:30", a: "21:30" } ] },
    misas: { ejemplo: true, lista: [ ["Lunes a viernes", "19:30"], ["Sábados", "20:00"], ["Domingos", "11:00 · 13:00"] ] },
  },

  // Papeleta de sitio
  papeletas: {
    sitios: [
      { id: "cirio", nombre: "Cirio", precio: 25 },
      { id: "cruz", nombre: "Cruz de penitente", precio: 25 },
      { id: "vara", nombre: "Vara", precio: 35 },
      { id: "insignia", nombre: "Insignia", precio: 40 },
      { id: "monaguillo", nombre: "Monaguillo", precio: 15 },
      { id: "costalero", nombre: "Costalero", precio: 0 },
    ],
    tramos: ["Señor del Amor", "Virgen de la Salud"],
    reparto: [ ["Lunes 1 de marzo", "19:00–21:30", "Insignias y varas"], ["Martes 2 de marzo", "19:00–21:30", "Cirios y cruces"], ["Miércoles 3 de marzo", "19:00–21:30", "Todos"] ],
    ejemplo: true,
  },

  cuota: { adulto: 30, menor: 15, edadMenor: 14, ejemplo: true },

  documentos: [
    { nombre: "Solicitud de ingreso", paginas: 2 },
    { nombre: "Orden de domiciliación de la cuota (SEPA)", paginas: 1 },
    { nombre: "Autorización para menores", paginas: 1 },
    { nombre: "Reglas de la Agrupación", paginas: 48 },
  ],
};
