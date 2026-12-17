Dibujo.registra('curl_predicador_con_barra_z', {
  vistas: ['lado', 'frente'],
  pose: [
    { cadera: [0, 163], tronco: 4, hombros: [14, 0], brazo: { sup: [45, 0], ante: [165, -8] }, pierna: { muslo: [90, 6], espinilla: [0, 0], punta: 0, fuera: 6 } },
    { cadera: [0, 163], tronco: 4, hombros: [14, 0], brazo: { sup: [45, 0], ante: [57, -8] }, pierna: { muslo: [90, 6], espinilla: [0, 0], punta: 0, fuera: 6 } },
  ],
  equipo(k, p, J, v) {
    const lado = k.vista === 'lado', a = J.hombro.c, g = J.eje.bc.t, n = [g[1], -g[0], 0], q = (s, d) => v.s([a[0], a[1], 0], v.s(v.k(g, s), v.k(n, d)));
    k.suelo(-110, 250, { ancho: 400 });
    k.tabla(q(34, 28), q(116, 28), 170, 20, { capa: lado ? -20 : 20 }); // almohadilla a 45°, pegada a la parte trasera de los brazos
    k.tabla([-48, 121, 0], [42, 121, 0], 92, 20, { capa: lado ? -20 : -40 }); k.tubo([0, 108, 0], [0, 8, 0], 7, { capa: lado ? -30 : -50 });
    k.tubo(q(80, 40), [q(80, 40)[0], 8, 0], 7, { capa: lado ? -30 : 10 });
    if (lado) { k.tubo([-40, 8, 0], [205, 8, 0], 6, { capa: -29 }); k.tubo([205, 8, 0], [205, 232, 0], 5, { capa: -30 }); k.cable([[190, 246, 0], [193, 232, 0], [205, 230, 0], [216, 234, 0], [219, 252, 0]], { grosor: 8, color: k.C.hierro, capa: -30 }); } // soporte de la barra
    // barra Z: los tramos inclinados giran con el antebrazo; el lado del pulgar, más alto
    const t = J.eje.ac.t, N = [-t[1], t[0], 0], u = v.s(v.k(N, 0.82), v.k(t, -0.57)), h = J.mano.c, c = [h[0], h[1], 0], T = [[0, -12], [30, -12], [66, 12], [74, -12], [102, 12], [112, 0], [180, 0]];
    const P = T.slice().reverse().map(([z, a]) => [-z, a]).concat(T).map(([z, a]) => k.cuenta(k.pr(v.s(c, v.s(v.k(u, a), [0, 0, z]))), 7)), d = 'M' + P.map((q) => q.map((x) => x.toFixed(1)).join(' ')).join(' L');
    k.pon((k.vista === 'lado' ? h[2] : h[0]) - 2, `<path d="${d}" stroke="${k.C.tinta}" stroke-width="14" fill="none"/><path d="${d}" stroke="${k.C.plata}" stroke-width="10" fill="none"/>`);
    for (const z of [-160, 160]) k.disco([c[0], c[1], z], [0, 0, 1], 32, 16, k.vista === 'lado' ? { cristal: z > 0, capa: z > 0 ? 900 : -900 } : {});
  },
  guia: ['mano'],
  ritmo: [3, 0.4, 2, 1],
  fases: [
    ['Barra arriba, brazos apoyados', 'Pecho en la almohadilla, hombros bajos.'],
    ['Baja despacio', 'Coge aire. 3 segundos, brazos pegados.'],
    ['Frena con el codo algo doblado', 'Sin rebotar ni bloquear el codo.'],
    ['Sube por el mismo arco', 'Suelta el aire. Para antes de la vertical.'],
  ],
  mide: ['codo', 'rodilla'],
});
