Dibujo.registra('remo_al_menton', {
  vistas: ['frente', 'lado'],
  pose(p) {
    const m = (a, b, t = p) => a.map((x, i) => x + (b[i] - x) * t);
    return { cadera: [0, 305], tronco: 0, brazo: { mano: m([37, 283, 78], [57, 431, 78]), codo: m([-0.9, 0, 0.1], [0.18, -0.17, 0.97], Math.min(1, p * 5)) }, pierna: { pie: [2, 20, 38], punta: 0, fuera: 10, rodilla: [1, 0, 0.15] } };
  },
  equipo(k, p, J) { k.suelo(-120, 150, { ancho: 400 }); k.barra(J.mano.c, { medio: 170, r: 34 }); },
  guia: ['mano', 0, 0],
  ritmo: [2, 0.5, 3, 0.4],
  fases: [['Barra junto a los muslos', 'Manos algo más abiertas que los hombros.'], ['Sube los codos hacia los lados', 'Suelta el aire. La barra, cerca del cuerpo.'], ['Codos por debajo del hombro', 'Barra en el pecho, lejos del mentón.'], ['Baja despacio', 'Coge aire. 3 segundos, hasta los muslos.']],
  mide: ['codo', 'brazo'],
});
