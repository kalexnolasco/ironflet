Dibujo.registra('flexiones', {
  vistas: ['lado', 'planta'], mano: 'abierta',
  pose(p, { RAD }) { // una tabla recta que gira sobre las puntas de los pies; el tobillo acompaña un poco hacia delante
    const m = (a, b) => a + (b - a) * p, g = m(16.58, -0.7), f = m(-74, -102), T = [-268 - 60 * Math.cos(f * RAD), 4 - 60 * Math.sin(f * RAD)], c = Math.cos(g * RAD), s = Math.sin(g * RAD);
    const X = 163.5;
    return { cadera: [T[0] + 285.5 * c, T[1] + 285.5 * s], tronco: 90 - g, cabeza: -6, hombros: [-8 * p, 0], brazo: { mano: [X - 14, 14, 134], codo: [m(-1, -0.75), m(0.1, 0.45), 0.8] }, pierna: { pie: [T[0], T[1], 24], punta: f, rodilla: [0, -1, 0] } };
  },
  equipo(k) { k.suelo(-330, 290, { ancho: 320 }); },
  guia: ['hombro', 0, 0],
  ritmo: [2.5, 0.4, 1.5, 0.5],
  fases: [['Cuerpo recto como una tabla', 'Manos bajo los hombros, abdomen y glúteos firmes.'], ['Baja todo a la vez', 'Coge aire. De 2 a 3 segundos, codos a unos 45°.'], ['Pecho a 3-5 cm del suelo', 'Cadera en línea y cuello recto.'], ['Empuja el suelo', 'Suelta el aire. De 1 a 2 segundos.']],
  mide: ['codo', 'brazo'],
});
