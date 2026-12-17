Dibujo.registra('curl_en_polea', {
  vistas: ['lado', 'frente'],
  pose: [
    { cadera: [0, 305], tronco: 0, hombros: [6, 0], brazo: { sup: [4, 0], ante: [13, 0] }, pierna: { pie: [0, 20, 33], punta: 0, fuera: 8 } },
    { cadera: [0, 305], tronco: 0, hombros: [6, 0], brazo: { sup: [4, 0], ante: [129, 0] }, pierna: { pie: [0, 20, 33], punta: 0, fuera: 8 } },
  ],
  equipo(k, p, J, v) {
    const c = [J.mano.c[0], J.mano.c[1], 0], Q = [158, 32, 0], largo = v.l(v.r(Q, c)), u = v.u(v.r(Q, c));
    k.suelo(-110, k.vista === 'lado' ? 275 : 150, { ancho: 300 });
    if (k.vista === 'lado') { k.torre(222, -10, 470, Math.max(8, largo - 265)); k.tubo([158, 32, 0], [190, 32, 0], 7); }
    else k.tubo([150, 8, 0], [150, 32, 0], 7);
    k.cable([v.s(c, v.k(u, 12)), v.r(Q, v.k(u, 10))], { grosor: 4, capa: k.vista === 'lado' ? 60 : 30 }); k.polea(Q, { eje: k.vista === 'lado' ? [0, 0, 1] : [1, 0, 0.01] });
    k.barra(J.mano.c, { medio: 88, r: 0 }); k.tubo(c, v.s(c, v.k(u, 14)), 5, { color: k.C.acero, capa: k.vista === 'lado' ? 59 : c[0] - 1 });
    // pulgar que rodea la barra: por fuera, palmas arriba
    if (k.vista === 'frente') for (const [L, s] of [['c', 1], ['l', -1]]) { const h = J.mano[L], t = J.eje['a' + L].t; k.tubo(v.s(h, v.s(v.k(t, -3), [0, 0, 13 * s])), v.s(h, v.s(v.k(t, 10), [0, 0, 7 * s])), 3.5, { color: k.C.piel, capa: h[0] + 12 }); }
  },
  guia: ['mano'],
  ritmo: [2, 1, 3, 0.4],
  fases: [
    ['Cable tenso, barra en los muslos', 'Palmas hacia delante, codos en las costillas.'],
    ['Dobla solo los codos', 'Suelta el aire. Sube en 2 segundos.'],
    ['Para bajo los hombros', 'Aguanta 1 segundo, sin adelantar los codos.'],
    ['Baja frenando el cable', 'Coge aire. 3 segundos, sin apoyar las placas.'],
  ],
  mide: ['codo', 'brazo'],
});
