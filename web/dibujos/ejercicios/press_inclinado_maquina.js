Dibujo.registra('press_inclinado_maquina', {
  vistas: ['lado', 'planta'],
  pose(p, { RAD }) { // las asas siguen el arco de la palanca, que gira detrás de la cabeza
    const P = [-248, 403], A = [-55, 326], g = 35.1 * p * RAD, x = A[0] - P[0], y = A[1] - P[1], m = (a, b) => a + (b - a) * p;
    return { cadera: [0, 165], tronco: -45, cabeza: -2, brazo: { mano: [P[0] + x * Math.cos(g) - y * Math.sin(g), P[1] + x * Math.sin(g) + y * Math.cos(g), m(150, 108)], codo: [m(0.3, 0.2), m(-0.9, -0.5), m(0.6, 0.8)] }, pierna: { pie: [146, 20, 36], punta: 0, rodilla: [0.3, 1, 0] } };
  },
  equipo(k, p, J) {
    const lado = k.vista === 'lado', a = lado ? {} : { capa: -300 }, P = [-248, 403], g = 35.1 * p * Math.PI / 180, R = [-70, 432], x = R[0] - P[0], y = R[1] - P[1], K = [P[0] + x * Math.cos(g) - y * Math.sin(g), P[1] + x * Math.sin(g) + y * Math.cos(g)];
    k.suelo(-310, 220, { ancho: 420 });
    k.tubo([-290, 8, 0], [60, 8, 0], 7); k.tubo([-248, 8, 0], [-248, 403, 0], 8); k.tubo([-240, 250, 0], [-160, 200, 0], 6); k.tubo([10, 112, 0], [10, 8, 0], 7);
    k.tabla([-38, 120, 0], [-225, 307, 0], 100, 20, a); k.tabla([-30, 125, 0], [86, 125, 0], 100, 20, a);
    k.tubo([P[0], P[1], -120], [P[0], P[1], 120], 8, { capa: lado ? -100 : 300 });
    for (const L of ['l', 'c']) { const h = J.mano[L], z = L === 'c' ? 120 : -120, o = { color: k.C.acero, capa: lado ? (L === 'c' ? 60 : -90) : 330 };
      k.tubo([P[0], P[1], z], [K[0], K[1], z], 6, o); k.tubo([K[0], K[1], z], h, 5, o);
      k.disco([K[0], K[1], z + Math.sign(z) * 16], [0, 0, 1], 34, 14, { capa: lado ? (L === 'c' ? 62 : -92) : 332 });
      k.tubo([h[0], h[1], h[2] - 20], [h[0], h[1], h[2] + 20], 6, { color: k.C.tinta }); }
    k.disco([P[0], P[1], lado ? 60 : 0], [0, 0, 1], 13, 10, { color: k.C.amarillo, capa: lado ? 70 : 310 });
  },
  guia: ['mano', 0, 0],
  ritmo: [1.5, 0.5, 3, 0.4],
  fases: [['Asas al lado del pecho alto', 'Debajo de las clavículas, espalda y glúteos apoyados.'], ['Empuja hacia arriba', 'Suelta el aire. De 1 a 2 segundos.'], ['Para con el brazo casi recto', 'Asas más altas que los ojos, hombros en el respaldo.'], ['Baja despacio', 'Coge aire. 3 segundos, acompaña la palanca.']],
  mide: ['codo', 'brazo'],
});
