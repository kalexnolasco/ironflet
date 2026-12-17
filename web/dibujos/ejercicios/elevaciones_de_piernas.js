Dibujo.registra('elevaciones_de_piernas', {
  vistas: ['lado', 'planta'], mano: 'abierta',
  pose(p) { // las piernas giran en la cadera con la rodilla fija; la espalda no se mueve
    const m = 175 - 35 * p;
    return { cadera: [0, 52], tronco: -90, cabeza: -9, brazo: { sup: [74, 9], ante: [88, 2] }, pierna: { muslo: [m, -3], espinilla: [m - 17, -1], punta: m - 17 - 90 + 60 } };
  },
  equipo(k) { k.suelo(-320, 290, { ancho: 320 }); k.tabla([-305, 5, 0], [120, 5, 0], 230, 9, { color: k.C.acero, capa: -900 }); },
  guia: ['tobillo', 34, -26],
  ritmo: [3, 0.5, 2, 0.5],
  fases: [['Piernas hacia el techo', 'Zona lumbar pegada al suelo, rodillas algo dobladas.'], ['Baja las dos piernas', 'Coge aire. 3 segundos, sin que la espalda se arquee.'], ['Para a unos 45° del suelo', 'O antes, si la zona lumbar se despega.'], ['Sube sin impulso', 'Suelta el aire. 2 segundos.']],
  mide: ['cadera', 'rodilla'],
});
