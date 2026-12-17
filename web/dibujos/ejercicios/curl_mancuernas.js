Dibujo.registra('curl_mancuernas', {
  vistas: ['lado', 'frente'],
  pose: [
    { cadera: [0, 305], tronco: 0, hombros: [6, 0], brazo: { sup: [4, 3], ante: [11, 8] }, pierna: { pie: [0, 20, 33], punta: 0, fuera: 8 } },
    { cadera: [0, 305], tronco: 0, hombros: [6, 0], brazo: { sup: [4, 3], ante: [129, 3] }, pierna: { pie: [0, 20, 33], punta: 0, fuera: 8 } },
  ],
  equipo(k, p, J, v) {
    k.suelo(-110, 150, { ancho: 300 }); for (const L of ['c', 'l']) k.mancuerna(J.mano[L], [0, 0, 1], { r: 20, medio: 17 });
    // pulgar que rodea el mango: por fuera, palmas arriba
    if (k.vista === 'frente') for (const [L, s] of [['c', 1], ['l', -1]]) { const h = J.mano[L], t = J.eje['a' + L].t; k.tubo(v.s(h, v.s(v.k(t, -3), [0, 0, 13 * s])), v.s(h, v.s(v.k(t, 10), [0, 0, 7 * s])), 3.5, { color: k.C.piel, capa: h[0] + 12 }); }
  },
  guia: ['mano'],
  ritmo: [2, 1, 3, 0.4],
  fases: [
    ['Mancuernas a los lados', 'Palmas hacia delante, codos en las costillas.'],
    ['Dobla los dos codos a la vez', 'Suelta el aire. Sube en 2 segundos.'],
    ['Para bajo los hombros', 'Las dos a la misma altura. Aguanta 1 segundo.'],
    ['Baja despacio', 'Coge aire. 3 segundos.'],
  ],
  mide: ['codo', 'brazo'],
});
