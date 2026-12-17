Dibujo.registra('extension_de_triceps_sobre_la_cabeza', {
  vistas: ['lado', 'frente'],
  pose: [
    { cadera: [0, 301.5], tronco: 0, brazo: { sup: [180, -11], ante: [189, -16] }, piernas: { c: { pie: [38, 20, 32], punta: 0, fuera: 5 }, l: { pie: [-38, 20, 32], punta: 0, fuera: 5 } } },
    { cadera: [0, 301.5], tronco: 0, brazo: { sup: [180, -7], ante: [270, -21] }, piernas: { c: { pie: [38, 20, 32], punta: 0, fuera: 5 }, l: { pie: [-38, 20, 32], punta: 0, fuera: 5 } } },
  ],
  equipo(k, p, J) {
    k.suelo(-130, 150, { ancho: 280 });
    // una mancuerna vertical: las manos sujetan el disco de arriba por debajo y el resto cuelga
    const h = J.mano.c, x = h[0], y = h[1], lado = k.vista === 'lado', capa = lado ? -2 : x - 30;
    k.tubo([x, y + 14, 0], [x, y - 34, 0], 6, { color: k.C.acero, capa });
    k.disco([x, y + 25, 0], [0, 1, 0], 25, 20, { capa: capa + 1 }); k.disco([x, y - 40, 0], [0, 1, 0], 25, 20, { capa: capa + 1 });
  },
  guia: ['mano', 0, 0],
  ritmo: [3, 0.4, 2, 0.6],
  fases: [
    ['Brazos arriba, casi rectos', 'Costillas abajo. Las manos, bajo el disco de arriba.'],
    ['Dobla solo los codos', 'Coge aire. Baja en 3 segundos por detrás.'],
    ['Para con los codos a 90 grados', 'Sin tocar la nuca ni arquear la espalda.'],
    ['Estira los codos', 'Suelta el aire. Sube en 2 segundos.'],
  ],
  mide: ['codo', 'brazo'],
});
