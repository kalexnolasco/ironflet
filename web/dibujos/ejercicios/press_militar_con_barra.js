Dibujo.registra('press_militar_con_barra', {
  vistas: ['lado', 'frente'],
  pose(p) {
    const s = (x) => { x = Math.max(0, Math.min(1, x)); return x * x * (3 - 2 * x); };
    const y = 477 + 186 * p, x = 46 + 5 * s(p / 0.2) - 49 * s((p - 0.42) / 0.58); // sube pegada a la cara y acaba encima del hombro
    const barbilla = -11 * s(p / 0.12) * (1 - s((p - 0.42) / 0.25));
    return { cadera: [0, 305], tronco: 0, cabeza: barbilla, hombros: [0, 8 * s(p)], brazo: { mano: [x, y, 94], codo: [0.42, -1, 0.35] }, pierna: { pie: [2, 20, 38], punta: 0, fuera: 10, rodilla: [1, 0, 0.15] } };
  },
  equipo(k, p, J) {
    const lado = k.vista === 'lado';
    k.suelo(-150, 190, { ancho: 480 });
    for (const z of [-150, 150]) {
      if (lado && z > 0) continue; // el lado cercano de la jaula taparía a la persona
      const o = { capa: -300 };
      k.tubo([140, 6, z], [140, 600, z], 8, o); k.tubo([-120, 8, z], [160, 8, z], 7, o);
      k.tubo([140, 438, z], [-110, 438, z], 6, { ...o, color: k.C.acero }); // barra de seguridad
      k.tubo([140, 462, z], [122, 462, z], 6, { ...o, color: k.C.amarillo }); k.tubo([122, 462, z], [122, 478, z], 4, { ...o, color: k.C.amarillo }); // soporte
    }
    k.barra(J.mano.c, { medio: 205, r: 46 });
    if (k.vista === 'frente') for (const L of ['c', 'l']) { // deltoides delantero y lateral: de frente se ven enteros
      const S = J.hombro[L], a = k.pr(S), b = k.pr(J.codo[L]), d = [b[0] - a[0], b[1] - a[1]], n = Math.hypot(...d) || 1, w = [-d[1] / n, d[0] / n];
      const P = (t, r) => `${(a[0] + d[0] * t + w[0] * r).toFixed(1)} ${(a[1] + d[1] * t + w[1] * r).toFixed(1)}`;
      if (n > 45) k.pon((S[0] + J.codo[L][0]) / 2 + 7.5, `<path d="M${P(-0.12, 0)} C${P(-0.12, 12)} ${P(0, 18)} ${P(0.14, 16)} C${P(0.3, 14)} ${P(0.42, 8)} ${P(0.5, 0)} C${P(0.42, -8)} ${P(0.3, -14)} ${P(0.14, -16)} C${P(0, -18)} ${P(-0.12, -12)} ${P(-0.12, 0)} Z" fill="${k.C.rojo}" stroke="${k.C.tinta}" stroke-width="1.6"/>`);
    }
  },
  guia: ['mano', 0, 0],
  ritmo: [1.5, 0.5, 3, 0.4],
  fases: [['Barra en las clavículas', 'Codos un poco por delante. Abdomen y glúteos firmes.'], ['Empuja recto hacia arriba', 'Suelta el aire. Barbilla un poco atrás al pasar.'], ['Barra encima de los hombros', 'Brazos casi rectos, sin arquear la espalda.'], ['Baja hasta las clavículas', 'Coge aire. 3 segundos, siempre por delante.']],
  mide: ['codo', 'brazo'],
});
