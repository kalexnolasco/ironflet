Dibujo.registra('press_hombro_mancuernas', {
  vistas: ['frente', 'lado'],
  pose(p) {
    const s = p * p * (3 - 2 * p), m = (a, b) => a + (b - a) * p, S = [-20, 327, 62];
    const A = [0.48, -0.26, 0.84]; // codo al empezar: abierto y unos 30° por delante
    const H0 = [S[0] + 100 * A[0], S[1] + 100 * A[1] + 90, 62 + 100 * A[2]], H1 = [S[0] + 8, S[1] + 8 + 189, 55];
    return { cadera: [0, 165], tronco: -7, cabeza: 5, hombros: [0, 8 * s], brazo: { mano: [m(H0[0], H1[0]), m(H0[1], H1[1]), m(H0[2], H1[2]) + 10 * Math.sin(Math.PI * p)], codo: A }, pierna: { pie: [143, 20, 36], punta: 0, fuera: 6 } };
  },
  equipo(k, p, J) {
    k.suelo(-150, 235, { ancho: 400 });
    k.tabla([-48, 152, 0], [-72, 345, 0], 96, 20); k.tabla([-46, 126, 0], [80, 126, 0], 88, 20); // respaldo a 83° y asiento
    k.tubo([10, 112, 0], [10, 12, 0], 8); k.tubo([-90, 8, 0], [70, 8, 0], 7); k.tubo([-68, 250, 0], [-84, 20, 0], 6, { color: k.C.acero, capa: -80 });
    for (const x of [-90, 70]) k.tubo([x, 8, -55], [x, 8, 55], 7);
    for (const L of ['c', 'l']) k.mancuerna(J.mano[L], [0, 0, 1]);
    if (k.vista === 'frente') for (const L of ['c', 'l']) { // deltoides delantero y lateral: de frente se ven enteros
      const S = J.hombro[L], a = k.pr(S), b = k.pr(J.codo[L]), d = [b[0] - a[0], b[1] - a[1]], n = Math.hypot(...d) || 1, w = [-d[1] / n, d[0] / n];
      const P = (t, r) => `${(a[0] + d[0] * t + w[0] * r).toFixed(1)} ${(a[1] + d[1] * t + w[1] * r).toFixed(1)}`;
      if (n > 45) k.pon((S[0] + J.codo[L][0]) / 2 + 7.5, `<path d="M${P(-0.12, 0)} C${P(-0.12, 12)} ${P(0, 18)} ${P(0.14, 16)} C${P(0.3, 14)} ${P(0.42, 8)} ${P(0.5, 0)} C${P(0.42, -8)} ${P(0.3, -14)} ${P(0.14, -16)} C${P(0, -18)} ${P(-0.12, -12)} ${P(-0.12, 0)} Z" fill="${k.C.rojo}" stroke="${k.C.tinta}" stroke-width="1.6"/>`);
    }
  },
  guia: ['mano'],
  ritmo: [1.5, 0.5, 3, 0.4],
  fases: [['Mancuernas junto a la cara', 'Codos debajo de las manos y algo por delante.'], ['Empuja las dos a la vez', 'Suelta el aire. Acércalas sin chocarlas.'], ['Encima de los hombros', 'Brazos casi rectos, sin encoger los hombros.'], ['Baja despacio', 'Coge aire. 3 segundos, hasta barbilla y orejas.']],
  mide: ['codo', 'brazo'],
});
