Dibujo.registra('curl_martillo', {
  vistas: ['lado', 'frente'],
  pose: [
    { cadera: [0, 305], tronco: 0, hombros: [6, 0], brazo: { sup: [4, 3], ante: [12, 8] }, pierna: { pie: [0, 20, 33], punta: 0, fuera: 8 } },
    { cadera: [0, 305], tronco: 0, hombros: [6, 0], brazo: { sup: [4, 3], ante: [124, 3] }, pierna: { pie: [0, 20, 33], punta: 0, fuera: 8 } },
  ],
  equipo(k, p, J) {
    k.suelo(-110, 150, { ancho: 300 });
    for (const L of ['c', 'l']) { const t = J.eje['a' + L].t; k.mancuerna(J.mano[L], [-t[1], t[0], 0], { r: 17, medio: 18 }); } // mango cruzado al antebrazo, pulgar arriba
  },
  guia: ['mano'],
  ritmo: [2, 1, 3, 0.4],
  fases: [
    ['Palmas mirando al cuerpo', 'Pulgares hacia delante, codos en las costillas.'],
    ['Sube sin girar las palmas', 'Suelta el aire. 2 segundos.'],
    ['Para bajo los hombros', 'Pulgares arriba. Aguanta 1 segundo.'],
    ['Baja despacio', 'Coge aire. Las palmas siguen mirándose.'],
  ],
  mide: ['codo', 'brazo'],
});
