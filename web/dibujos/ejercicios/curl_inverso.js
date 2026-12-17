Dibujo.registra('curl_inverso', {
  vistas: ['lado', 'frente'],
  pose: [
    { cadera: [0, 305], tronco: 0, hombros: [6, 0], brazo: { sup: [4, 0], ante: [13, 0] }, pierna: { pie: [0, 20, 33], punta: 0, fuera: 8 } },
    { cadera: [0, 305], tronco: 0, hombros: [6, 0], brazo: { sup: [4, 0], ante: [119, 0] }, pierna: { pie: [0, 20, 33], punta: 0, fuera: 8 } },
  ],
  equipo(k, p, J, v) {
    k.suelo(-110, 150, { ancho: 400 }); k.barra(J.mano.c, { medio: 180, r: 32 });
    // pulgar que rodea la barra: por dentro, palmas abajo
    if (k.vista === 'frente') for (const [L, s] of [['c', -1], ['l', 1]]) { const h = J.mano[L], t = J.eje['a' + L].t; k.tubo(v.s(h, v.s(v.k(t, -3), [0, 0, 13 * s])), v.s(h, v.s(v.k(t, 10), [0, 0, 7 * s])), 3.5, { color: k.C.piel, capa: h[0] + 12 }); }
  },
  guia: ['mano'],
  ritmo: [2, 1, 3, 0.4],
  fases: [
    ['Palmas hacia los muslos', 'Nudillos delante, pulgares rodeando la barra.'],
    ['Dobla solo los codos', 'Suelta el aire. Muñecas rectas.'],
    ['Para delante del pecho', 'Dorso de las manos arriba. Aguanta 1 segundo.'],
    ['Baja despacio', 'Coge aire. 3 segundos.'],
  ],
  mide: ['codo', 'brazo'],
});
