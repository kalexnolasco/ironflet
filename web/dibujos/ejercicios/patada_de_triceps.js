Dibujo.registra('patada_de_triceps', {
  vistas: ['lado', 'arriba'], soloLado: 'c',
  pose: (() => {
    const q = (g) => ({
      cadera: [0, 303], tronco: 78, cabeza: -12,
      brazos: { c: { sup: [-86, 2], ante: [g, 2] }, l: { mano: [165, 154, 62], codo: [-1, 0, 0.3] } },
      piernas: { c: { pie: [-4, 20, 46], punta: 0, fuera: 6 }, l: { muslo: [0, 2], espinilla: [-90, 2], punta: -165 } },
    });
    return [q(2), q(-88)];
  })(),
  equipo(k, p, J, v) {
    const lado = k.vista === 'lado';
    k.suelo(-230, 310, { ancho: 320 });
    // banco debajo de la rodilla y la mano izquierdas
    k.tabla([-128, 130, -48], [232, 130, -48], 88, 22, { capa: lado ? -90 : undefined });
    for (const x of [-92, 196]) { k.tubo([x, 118, -48], [x, 8, -48], 7, { capa: lado ? -95 : undefined }); k.tubo([x, 6, -92], [x, 6, -4], 6, { capa: lado ? -96 : undefined }); }
    const t = J.eje.ac.t; k.mancuerna(J.mano.c, [-t[1], t[0], 0], { r: 18, medio: 18 });
    // mano izquierda plana sobre el banco
    const m = J.mano.l; k.tubo([m[0], m[1] - 5, m[2]], [m[0] + 26, m[1] - 7, m[2]], 7, { color: lado ? k.C.lejos : k.C.piel, capa: lado ? m[2] + 11 : m[1] + 11 });
  },
  guia: ['mano', 0, 0],
  ritmo: [2, 1, 3, 0.4],
  fases: [
    ['Brazo pegado al tronco', 'Codo a 90 grados, espalda larga y bien apoyada.'],
    ['Estira solo el codo', 'Suelta el aire. 2 segundos, sin impulso.'],
    ['Brazo en línea, hacia atrás', 'Aguanta 1 segundo. El hombro no sube.'],
    ['Dobla el codo despacio', 'Coge aire. 3 segundos, hasta el antebrazo vertical.'],
  ],
  mide: ['codo', 'tronco'],
});
