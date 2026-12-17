Dibujo.registra('press_pecho_maquina', {
  vistas: ['lado', 'arriba'],
  pose: [
    { cadera: [0, 165], tronco: -2, brazo: { mano: [68, 284, 142], codo: [-0.78, -0.43, 0.46] }, pierna: { pie: [143, 20, 34], punta: 0 } },
    { cadera: [0, 165], tronco: -2, brazo: { mano: [175, 286, 102], codo: [-0.3, -0.4, 1] }, pierna: { pie: [143, 20, 34], punta: 0 } },
  ],
  equipo(k, p, J) {
    k.suelo(-165, 235);
    if (k.vista === 'lado') { k.torre(-112, -10, 478, 70 * p); k.tubo([-146, 482, 0], [127, 482, 0], 6); }
    k.tabla([-52, 150, 0], [-60, 385, 0], 124, 20); k.tabla([-50, 126, 0], [78, 126, 0], 100, 20); k.tubo([8, 112, 0], [8, 4, 0], 7);
    for (const L of ['c', 'l']) { const h = J.mano[L]; if (k.vista === 'lado') { k.tubo([127, 480, h[2]], h, 4, { color: k.C.acero }); } k.tubo([h[0], h[1] - 22, h[2]], [h[0], h[1] + 22, h[2]], 6, { color: k.C.tinta }); }
    if (k.vista === 'lado') k.polea([127, 480, 0]);
  },
  guia: ['mano', 0, -34],
  ritmo: [1.5, 0.5, 3, 0.4],
  fases: [['Asas junto al pecho', 'Escápulas atrás y abajo, pies planos.'], ['Empuja hacia delante', 'Suelta el aire. De 1 a 2 segundos.'], ['Para casi recto', 'Los hombros siguen en el respaldo.'], ['Vuelve despacio', 'Coge aire. 3 segundos.']],
  mide: ['codo', 'brazo'],
});
