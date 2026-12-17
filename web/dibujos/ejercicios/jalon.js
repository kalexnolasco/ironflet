Dibujo.registra('jalon', {
  vistas: ['lado', 'detras'],
  pose: [
    { cadera: [0, 165], tronco: -12, cabeza: 6, hombros: [0, 8], brazo: { mano: [22, 507, 116], codo: [0.5, -1, 0.9] }, pierna: { pie: [143, 20, 36], punta: 0 } },
    { cadera: [0, 165], tronco: -12, cabeza: 6, hombros: [-4, -2], brazo: { mano: [22, 322, 116], codo: [-0.05, -1, 0.25] }, pierna: { pie: [143, 20, 36], punta: 0 } },
  ],
  equipo(k, p, J) {
    const h = J.mano.c, alto = 585, lado = k.vista === 'lado';
    k.suelo(-100, 320, { ancho: 330 });
    if (lado) { k.torre(262, -10, alto, 185 * p); k.tubo([300, alto + 4, 0], [h[0], alto + 4, 0], 7); } else { k.tubo([262, 4, 0], [262, alto, 0], 9, { capa: -600 }); k.tubo([262, alto + 4, -60], [262, alto + 4, 60], 7, { capa: -600 }); }
    k.cable([[h[0], alto - 8, 0], [h[0], h[1] + 4, 0]]); k.polea([h[0], alto - 8, 0], lado ? {} : { eje: [0, 0, 1] });
    k.tabla([-46, 126, 0], [62, 126, 0], 100, 20); k.tubo([10, 112, 0], [10, 4, 0], 7);
    if (lado) k.tubo([226, 208, 0], [92, 208, 0], 5);
    for (const z of [-40, 40]) k.rodillo([92, 206, z], 52, 15, { color: k.C.hierro, capa: lado ? (z > 0 ? 60 : -40) : -120 });
    k.tubo([h[0], h[1], -125], [h[0], h[1], 125], 5, { color: k.C.plata }); for (const s of [-1, 1]) k.tubo([h[0], h[1], s * 125], [h[0], h[1] - 20, s * 165], 5, { color: k.C.plata });
  },
  guia: ['mano', 34, 0],
  ritmo: [2, 1, 2.5, 0.5],
  fases: [['Brazos estirados en V', 'Muslos bajo los rodillos, tronco un poco atrás.'], ['Baja la barra ante la cara', 'Suelta el aire. Codos hacia el suelo. 2 segundos.'], ['Para en lo alto del pecho', 'Omóplatos abajo y juntos. 1 segundo.'], ['Deja subir despacio', 'Coge aire. De 2 a 3 segundos.']],
  mide: ['codo', 'tronco'],
});
