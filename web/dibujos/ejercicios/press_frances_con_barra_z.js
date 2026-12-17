Dibujo.registra('press_frances_con_barra_z', {
  vistas: ['lado', 'planta'],
  pose: [
    { cadera: [0, 152], tronco: -90, hombros: [-4, 0], brazo: { sup: [180, -2], ante: [183, -5] }, pierna: { pie: [142, 20, 48], punta: 0, rodilla: [0.5, 1, 0.1] } },
    { cadera: [0, 152], tronco: -90, hombros: [-4, 0], brazo: { sup: [180, -2], ante: [290, -5] }, pierna: { pie: [142, 20, 48], punta: 0, rodilla: [0.5, 1, 0.1] } },
  ],
  equipo(k, p, J, v) {
    k.suelo(-310, 225, { ancho: 300 });
    k.tabla([-276, 95, 0], [42, 95, 0], 88, 22);
    for (const x of [-240, 8]) { k.tubo([x, 82, 0], [x, 8, 0], 7); k.tubo([x, 6, -50], [x, 6, 50], 6); }
    // barra Z: el zigzag queda en el plano de las palmas, a 90° del antebrazo
    const h = J.mano.c, t = J.eje.ac.t, n = v.u([-t[1], t[0], 0]), z0 = h[2], en = (z, d) => [h[0] + n[0] * d, h[1] + n[1] * d, z];
    const T = [[0, -9], [z0 - 18, -9], [z0 + 12, 9], [z0 + 34, -9], [z0 + 56, 0], [z0 + 112, 0]];
    const d = 'M' + T.slice().reverse().map(([z, a]) => [-z, a]).concat(T.slice(1)).map(([z, a]) => k.cuenta(k.pr(en(z, a)), 7).map((x) => x.toFixed(1)).join(' ')).join(' L');
    k.pon((k.vista === 'lado' ? z0 : h[1]) - 2, `<path d="${d}" stroke="${k.C.tinta}" stroke-width="14" fill="none"/><path d="${d}" stroke="${k.C.plata}" stroke-width="10" fill="none"/>`);
    for (const s of [1, -1]) k.disco(en(s * (z0 + 84), 0), [0, 0, 1], 28, 15, k.vista === 'lado' ? { cristal: s > 0, capa: s * 900 } : {});
  },
  guia: ['mano', 0, 0],
  ritmo: [3, 0.4, 2, 0.6],
  fases: [
    ['Brazos verticales, casi rectos', 'La barra, encima de los hombros. Codos a su anchura.'],
    ['Dobla solo los codos', 'Coge aire. Baja en 3 segundos hacia la frente.'],
    ['Frena antes de la frente', 'A 5 o 10 cm, con los codos apuntando al techo.'],
    ['Estira los codos', 'Suelta el aire. 2 segundos, por el mismo arco.'],
  ],
  mide: ['codo', 'brazo'],
});
