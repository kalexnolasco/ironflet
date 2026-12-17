Dibujo.registra('press_inclinado_en_multipower', {
  vistas: ['lado', 'planta'],
  pose: [
    { cadera: [0, 160], tronco: -60, cabeza: -4, hombros: [-10, 0], brazo: { mano: [-110, 412.4, 110], codo: [-0.1, -0.3, 1] }, pierna: { pie: [146, 20, 52], punta: 0, fuera: 10, rodilla: [0.3, 1, 0.1] } },
    { cadera: [0, 160], tronco: -60, cabeza: -4, hombros: [-10, 0], brazo: { mano: [-110, 277, 110], codo: [0.1, -0.83, 0.55] }, pierna: { pie: [146, 20, 52], punta: 0, fuera: 10, rodilla: [0.3, 1, 0.1] } },
  ],
  equipo(k, p, J) {
    const lado = k.vista === 'lado', x = J.mano.c[0], a = lado ? {} : { capa: -300 };
    k.suelo(-270, 225, { ancho: 420 });
    k.tubo([-205, 8, 0], [70, 8, 0], 7); k.tubo([-28, 110, 0], [-28, 8, 0], 7); k.tubo([-150, 165, 0], [-60, 8, 0], 5);
    k.tabla([-38, 126, 0], [-234, 239, 0], 84, 20, a); k.tabla([-12, 115, 0], [92, 126, 0], 84, 20, a);
    for (const z of [-150, 150]) if (!lado || z < 0) {
      k.tubo([x - 70, 8, z], [x + 70, 8, z], 7, { capa: -270 });
      for (const d of [-13, 13]) k.tubo([x + d, 8, z], [x + d, 480, z], 4, { color: k.C.acero, capa: -262 });
      k.caja([x, 484, z], [60, 16, 24], { capa: -258 });
      k.caja([x, 259, z], [94, 14, 26], { color: k.C.amarillo, capa: -256 });
    }
    k.barra(J.mano.c, { medio: 205 });
    for (const z of [-150, 150]) if (!lado || z < 0) k.caja([x, J.mano.c[1], z], [44, 30, 20], { color: k.C.acero, capa: lado ? -250 : 430 });
  },
  guia: ['mano', 0, 0],
  ritmo: [3, 0.4, 1.5, 0.5],
  fases: [['Barra sobre el pecho alto', 'Respaldo a 30°, topes puestos y ganchos sueltos.'], ['Baja recto por los raíles', 'Coge aire. 3 segundos.'], ['Roza el pecho alto', 'Entre clavículas y pezones, lejos del cuello.'], ['Empuja hacia arriba', 'Suelta el aire. De 1 a 2 segundos.']],
  mide: ['codo', 'brazo'],
});
