(() => {
  // Los pies no se mueven: el de delante, plano; el de atrás, apoyado en la base de los dedos con el talón siempre levantado.
  const DELANTE = 285, atras = (g, R) => { const c = Math.cos(g * R), s = Math.sin(g * R); return [50 - 50 * c + 19 * s, 2 + 50 * s + 19 * c, 34]; };
  Dibujo.registra('zancada_estatica', {
    vistas: ['lado', 'frente'],
    pose(p, { RAD }) {
      const g = 20 + 38 * p;
      return {
        cadera: [163 + 9 * p, 276 - 102 * p], tronco: 2 + 3 * p, cabeza: -2 - 3 * p, brazo: { sup: [-3, 9], ante: [4, 5] },
        piernas: { c: { pie: [DELANTE, 20, 34], punta: 0, rodilla: [1, 0.2, 0.03] }, l: { pie: atras(g, RAD), punta: -g, rodilla: [1, -0.4, 0.03] } },
      };
    },
    equipo(k, p, J) { k.suelo(-70, 390, { ancho: 320 }); for (const L of ['c', 'l']) k.mancuerna(J.mano[L], [1, 0, 0], { r: 23, medio: 20 }); },
    guia: ['cadera', -100, 0],
    ritmo: [2.5, 0.5, 1.5, 0.5],
    fases: [['Un pie delante y otro detrás', 'Espalda recta. El talón de atrás, levantado.'], ['Baja recto hacia el suelo', 'Coge aire. De 2 a 3 segundos.'], ['Las dos rodillas, cerca de 90°', 'La de atrás, cerca del suelo, sin tocarlo.'], ['Sube empujando con los pies', 'Suelta el aire. Los pies no cambian de sitio.']],
    mide: ['rodilla', 'rodilla_lejos', 'tronco'],
  });
})();
