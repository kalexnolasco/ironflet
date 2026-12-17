Dibujo.registra('press_banca_en_multipower', {
  vistas: ['lado', 'planta'],
  pose: [
    { cadera: [0, 152], tronco: -90, hombros: [-10, 0], brazo: { mano: [-117, 319.2, 110], codo: [0.3, -0.5, 0.8] }, pierna: { pie: [132, 20, 52], punta: 0, fuera: 10, rodilla: [0.5, 1, 0.12] } },
    { cadera: [0, 152], tronco: -90, hombros: [-10, 0], brazo: { mano: [-117, 198, 110], codo: [0.29, -0.77, 0.57] }, pierna: { pie: [132, 20, 52], punta: 0, fuera: 10, rodilla: [0.5, 1, 0.12] } },
  ],
  equipo(k, p, J) {
    const lado = k.vista === 'lado', x = J.mano.c[0];
    k.suelo(-300, 215, { ancho: 420 });
    k.tabla([-272, 104, 0], [38, 104, 0], 84, 20, { capa: lado ? undefined : -300 });
    k.tubo([-240, 92, 0], [-240, 6, 0], 6); k.tubo([8, 92, 0], [8, 6, 0], 6); k.tubo([-240, 8, 0], [8, 8, 0], 5);
    for (const z of [-150, 150]) if (!lado || z < 0) {
      k.tubo([x - 70, 8, z], [x + 70, 8, z], 7, { capa: -270 });
      for (const d of [-13, 13]) k.tubo([x + d, 8, z], [x + d, 410, z], 4, { color: k.C.acero, capa: -262 });
      k.caja([x, 414, z], [60, 16, 24], { capa: -258 });
      k.caja([x, 180, z], [94, 14, 26], { color: k.C.amarillo, capa: -256 });
    }
    k.barra(J.mano.c, { medio: 205 });
    for (const z of [-150, 150]) if (!lado || z < 0) k.caja([x, J.mano.c[1], z], [44, 30, 20], { color: k.C.acero, capa: lado ? -250 : 330 });
  },
  guia: ['mano', 0, 0],
  ritmo: [3, 0.4, 1.5, 0.5],
  fases: [['Barra sobre los pezones', 'Ganchos sueltos, topes puestos y brazos casi rectos.'], ['Baja recto por los raíles', 'Coge aire. 3 segundos.'], ['Roza el pecho', 'Codos debajo de la barra y a medio abrir.'], ['Empuja hacia arriba', 'Suelta el aire. De 1 a 2 segundos.']],
  mide: ['codo', 'brazo'],
});
