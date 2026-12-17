Dibujo.registra('remo_maquina', {
  vistas: ['lado', 'detras'],
  // las asas cuelgan de un eje alto: las manos siguen su arco
  pose: (p, { mezcla, RAD }) => { const a = mezcla(22.2, -6.4, p) * RAD, r = 236.6; return {
    cadera: [0, 165], tronco: 0, hombros: [mezcla(2, -5, p), 0],
    brazo: { mano: [95.5 + r * Math.sin(a), 499 - r * Math.cos(a), 74], codo: [-1, mezcla(-1.5, -0.9, p), 0.35] },
    pierna: { pie: [143, 20, 38], punta: 0 },
  }; },
  equipo(k, p, J) {
    const lado = k.vista === 'lado', E = [95.5, 499];
    k.suelo(-100, lado ? 345 : 100, { ancho: 290 });
    if (lado) { k.torre(290, -10, 495, 88 * p); k.tubo([326, 499, 0], [E[0], E[1], 0], 7); k.tubo([254, 262, 0], [62, 262, 0], 6); k.tubo([10, 12, 0], [250, 12, 0], 6); }
    k.tabla([49, 236, 0], [49, 326, 0], 66, 18); k.tabla([-46, 126, 0], [62, 126, 0], 96, 20); k.tubo([10, 112, 0], [10, 6, 0], 7);
    for (const L of ['c', 'l']) { const h = J.mano[L]; k.tubo([E[0], E[1], h[2]], [h[0], h[1], h[2]], 4, { color: k.C.acero }); k.tubo([h[0], h[1] - 24, h[2]], [h[0], h[1] + 24, h[2]], 6, { color: k.C.tinta }); }
    k.tubo([E[0], E[1], -82], [E[0], E[1], 82], 6); if (lado) k.polea([E[0], E[1], 80], { r: 12 });
  },
  guia: ['mano', 0, 48],
  ritmo: [2, 1, 2.5, 0.5],
  fases: [['Brazos estirados, pecho apoyado', 'Hombros abajo, pies planos.'], ['Tira de las asas hacia ti', 'Suelta el aire. Codos cerca del cuerpo.'], ['Junta los omóplatos', 'El pecho sigue en la almohadilla. 1 segundo.'], ['Vuelve despacio', 'Coge aire. De 2 a 3 segundos.']],
  mide: ['codo', 'rodilla', 'tronco'],
});
