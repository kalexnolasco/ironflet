Dibujo.registra('curl_barra_z', {
  vistas: ['lado', 'frente'],
  pose: [
    { cadera: [0, 305], tronco: 0, hombros: [6, 0], brazo: { sup: [4, 0], ante: [13, 0] }, pierna: { pie: [0, 20, 33], punta: 0, fuera: 8 } },
    { cadera: [0, 305], tronco: 0, hombros: [6, 0], brazo: { sup: [4, 0], ante: [129, 0] }, pierna: { pie: [0, 20, 33], punta: 0, fuera: 8 } },
  ],
  equipo(k, p, J, v) {
    k.suelo(-110, 150, { ancho: 400 });
    // barra Z: los tramos inclinados giran con el antebrazo; el lado del pulgar, más alto
    const t = J.eje.ac.t, N = [-t[1], t[0], 0], u = v.s(v.k(N, 0.82), v.k(t, -0.57)), h = J.mano.c, c = [h[0], h[1], 0], T = [[0, -12], [10, -12], [34, 12], [46, -12], [78, 12], [90, 0], [180, 0]];
    const P = T.slice().reverse().map(([z, a]) => [-z, a]).concat(T).map(([z, a]) => k.cuenta(k.pr(v.s(c, v.s(v.k(u, a), [0, 0, z]))), 7)), d = 'M' + P.map((q) => q.map((x) => x.toFixed(1)).join(' ')).join(' L');
    k.pon((k.vista === 'lado' ? h[2] : h[0]) - 2, `<path d="${d}" stroke="${k.C.tinta}" stroke-width="14" fill="none"/><path d="${d}" stroke="${k.C.plata}" stroke-width="10" fill="none"/>`);
    for (const z of [-158, 158]) k.disco([c[0], c[1], z], [0, 0, 1], 42, 16, k.vista === 'lado' ? { cristal: z > 0, capa: z > 0 ? 900 : -900 } : {});
  },
  guia: ['mano'],
  ritmo: [2, 1, 3, 0.4],
  fases: [
    ['Manos en los tramos inclinados', 'Codos pegados a las costillas, casi rectos.'],
    ['Dobla solo los codos', 'Suelta el aire. Sube en 2 segundos.'],
    ['Para bajo los hombros', 'Aguanta 1 segundo, con las muñecas rectas.'],
    ['Baja despacio', 'Coge aire. 3 segundos.'],
  ],
  mide: ['codo', 'brazo'],
});
