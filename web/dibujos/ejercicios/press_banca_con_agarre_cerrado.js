Dibujo.registra('press_banca_con_agarre_cerrado', {
  vistas: ['lado', 'planta'],
  // el codo va debajo de la mano: la barra avanza hacia los pies sobre todo al principio de la bajada
  pose: (p) => ({
    cadera: [0, 152], tronco: -90, hombros: [-20, 0],
    brazo: { mano: [-163 + 85 * (0.55 * p + 0.45 * Math.sin(p * Math.PI / 2)), 321.3 - 119.3 * p, 76], codo: [93, -20, 42] },
    pierna: { pie: [142, 20, 48], punta: 0, rodilla: [0.5, 1, 0.1] },
  }),
  equipo(k, p, J) {
    const lado = k.vista === 'lado';
    k.suelo(-310, 225, { ancho: 420 });
    k.tabla([-276, 95, 0], [42, 95, 0], 88, 22);
    for (const x of [-240, 8]) { k.tubo([x, 82, 0], [x, 8, 0], 7); k.tubo([x, 6, -50], [x, 6, 50], 6); }
    // soporte con topes de seguridad justo por debajo del pecho; de lado solo se dibuja el de detrás
    for (const z of lado ? [-135] : [-135, 135]) {
      k.tubo([-222, 4, z], [-222, 372, z], 7); k.tubo([-222, 300, z], [-203, 300, z], 5, { color: k.C.amarillo }); k.tubo([-203, 300, z], [-203, 316, z], 5, { color: k.C.amarillo });
      k.tubo([-222, 180, z], [-30, 180, z], 6, { color: k.C.amarillo }); k.tubo([-30, 180, z], [-30, 4, z], 6);
    }
    k.barra(J.mano.c, { medio: 205, r: 56 });
  },
  guia: ['mano', 0, 0],
  ritmo: [3, 0.4, 1.5, 0.5],
  fases: [
    ['Brazos casi rectos', 'La barra, encima de los hombros. Manos a su anchura.'],
    ['Baja con los codos cerca', 'Coge aire. 3 segundos.'],
    ['Roza la parte baja del pecho', 'Sin rebotar. Antebrazos verticales, muñecas rectas.'],
    ['Empuja hacia arriba', 'Suelta el aire. De 1 a 2 segundos.'],
  ],
  mide: ['codo', 'brazo'],
});
