Dibujo.registra('press_banca', {
  vistas: ['lado', 'planta'],
  pose: [
    { cadera: [0, 152], tronco: -90, hombros: [-10, 0], brazo: { mano: [-159, 325, 110], codo: [0.3, -0.5, 0.8] }, pierna: { pie: [132, 20, 52], punta: 0, fuera: 10, rodilla: [0.5, 1, 0.12] } },
    { cadera: [0, 152], tronco: -90, hombros: [-10, 0], brazo: { mano: [-113, 198, 110], codo: [0.28, -0.77, 0.57] }, pierna: { pie: [132, 20, 52], punta: 0, fuera: 10, rodilla: [0.5, 1, 0.12] } },
  ],
  equipo(k, p, J) {
    const lado = k.vista === 'lado';
    k.suelo(-300, 215, { ancho: 420 });
    k.tabla([-272, 104, 0], [38, 104, 0], 84, 20, { capa: lado ? undefined : -300 });
    k.tubo([-240, 92, 0], [-240, 6, 0], 6); k.tubo([8, 92, 0], [8, 6, 0], 6); k.tubo([-240, 8, 0], [8, 8, 0], 5);
    for (const z of [-140, 140]) if (!lado || z < 0) { // soportes con su gancho y tope de seguridad, por debajo del pecho
      k.tubo([-215, 0, z], [-215, 345, z], 6, { capa: -260 }); k.tubo([-215, 302, z], [-192, 302, z], 4, { capa: -258 }); k.tubo([-192, 302, z], [-192, 318, z], 4, { capa: -257 });
      k.tubo([-55, 0, z], [-55, 180, z], 5, { capa: -260 }); k.tubo([-222, 180, z], [-48, 180, z], 5, { color: k.C.amarillo, capa: -255 });
    }
    k.barra(J.mano.c, { medio: 205 });
  },
  guia: ['mano', 0, 0],
  ritmo: [3, 0.4, 1.5, 0.5],
  fases: [['Brazos casi rectos', 'Barra encima de los hombros, escápulas juntas y pies planos.'], ['Baja despacio al pecho', 'Coge aire. 3 segundos, codos a medio abrir.'], ['Roza la línea de los pezones', 'Sin rebotar y lejos del cuello.'], ['Empuja hacia arriba', 'Suelta el aire. De 1 a 2 segundos.']],
  mide: ['codo', 'brazo'],
});
