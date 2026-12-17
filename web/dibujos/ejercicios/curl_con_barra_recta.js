Dibujo.registra('curl_con_barra_recta', {
  vistas: ['lado', 'frente'],
  pose: [
    { cadera: [0, 305], tronco: 0, hombros: [6, 0], brazo: { sup: [4, 0], ante: [13, 0] }, pierna: { pie: [0, 20, 33], punta: 0, fuera: 8 } },
    { cadera: [0, 305], tronco: 0, hombros: [6, 0], brazo: { sup: [4, 0], ante: [129, 0] }, pierna: { pie: [0, 20, 33], punta: 0, fuera: 8 } },
  ],
  equipo(k, p, J, v) {
    k.suelo(-110, 150, { ancho: 400 }); k.barra(J.mano.c, { medio: 180, r: 42 });
    // pulgar que rodea la barra: por fuera, palmas arriba
    if (k.vista === 'frente') for (const [L, s] of [['c', 1], ['l', -1]]) { const h = J.mano[L], t = J.eje['a' + L].t; k.tubo(v.s(h, v.s(v.k(t, -3), [0, 0, 13 * s])), v.s(h, v.s(v.k(t, 10), [0, 0, 7 * s])), 3.5, { color: k.C.piel, capa: h[0] + 12 }); }
  },
  guia: ['mano'],
  ritmo: [2, 1, 3, 0.4],
  fases: [
    ['Barra delante de los muslos', 'Palmas hacia delante, codos pegados a las costillas.'],
    ['Dobla solo los codos', 'Suelta el aire. Sube en 2 segundos.'],
    ['Para bajo los hombros', 'Aguanta 1 segundo, sin echarte atrás.'],
    ['Baja despacio', 'Coge aire. 3 segundos.'],
  ],
  mide: ['codo', 'brazo'],
});
