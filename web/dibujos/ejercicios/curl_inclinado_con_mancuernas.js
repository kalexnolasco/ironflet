Dibujo.registra('curl_inclinado_con_mancuernas', {
  vistas: ['lado', 'frente'],
  pose: [
    { cadera: [0, 163], tronco: -30, cabeza: -4, brazo: { sup: [0, 8], ante: [6, 12] }, pierna: { muslo: [90, 9], espinilla: [0, 0], punta: 0, fuera: 9 } },
    { cadera: [0, 163], tronco: -30, cabeza: -4, brazo: { sup: [0, 8], ante: [126, 4] }, pierna: { muslo: [90, 9], espinilla: [0, 0], punta: 0, fuera: 9 } },
  ],
  equipo(k, p, J, v) {
    k.suelo(-190, 220, { ancho: 330 });
    const e = (s, n) => { const q = J.espina(s); return v.s(q.p, v.k(q.n, n)); }, lado = k.vista === 'lado';
    k.tabla(e(0.02, -47), e(1.62, -47), 84, 20, { capa: lado ? -20 : -150 }); // respaldo a 60°
    k.tabla([-22, 121, 0], [92, 121, 0], 84, 20, { capa: lado ? -20 : 20 });
    if (lado) { k.tubo([50, 108, 0], [50, 8, 0], 7, { capa: -30 }); k.tubo([-25, 108, 0], [-95, 8, 0], 7, { capa: -30 }); k.tubo([-62, 60, 0], e(0.75, -62), 5, { capa: -31 }); k.tubo([-125, 8, 0], [75, 8, 0], 6, { capa: -29 }); }
    else k.tubo([50, 108, 0], [50, 8, 0], 7, { capa: 10 });
    for (const L of ['c', 'l']) k.mancuerna(J.mano[L], [0, 0, 1], { r: 20, medio: 17 });
    // pulgar que rodea el mango: por fuera, palmas arriba
    if (k.vista === 'frente') for (const [L, s] of [['c', 1], ['l', -1]]) { const h = J.mano[L], t = J.eje['a' + L].t; k.tubo(v.s(h, v.s(v.k(t, -3), [0, 0, 13 * s])), v.s(h, v.s(v.k(t, 10), [0, 0, 7 * s])), 3.5, { color: k.C.piel, capa: h[0] + 12 }); }
  },
  guia: ['mano'],
  ritmo: [2, 1, 3, 0.4],
  fases: [
    ['Brazos colgando, respaldo a 60°', 'Palmas hacia delante, espalda apoyada.'],
    ['Dobla los dos codos a la vez', 'Suelta el aire. Los codos no se adelantan.'],
    ['Para delante de los hombros', 'Aguanta 1 segundo, hombros en el respaldo.'],
    ['Baja despacio', 'Coge aire. 3 segundos.'],
  ],
  mide: ['codo', 'brazo'],
});
