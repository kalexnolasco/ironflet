Dibujo.registra('jalon_con_agarre_en_v', {
  vistas: ['lado', 'frente'],
  pose: [
    { cadera: [0, 165], tronco: -12, cabeza: 6, hombros: [0, 8], brazo: { mano: [32, 506, 18], codo: [0.3, -1, 0.8] }, pierna: { pie: [143, 20, 36], punta: 0 } },
    { cadera: [0, 165], tronco: -12, cabeza: 6, hombros: [-4, -2], brazo: { mano: [31, 318, 18], codo: [-0.05, -1, 0.1] }, pierna: { pie: [143, 20, 36], punta: 0 } },
  ],
  equipo(k, p, J) {
    const h = J.mano.c, alto = 600, lado = k.vista === 'lado', t = h[1] + 46;
    k.suelo(-100, 320, { ancho: 330 });
    if (lado) { k.torre(262, -10, alto, 188 * p); k.tubo([300, alto + 4, 0], [h[0], alto + 4, 0], 7); k.tubo([226, 208, 0], [92, 208, 0], 5); } else k.tubo([h[0], alto + 4, -60], [h[0], alto + 4, 60], 7, { capa: -300 });
    k.cable([[h[0], alto - 8, 0], [h[0], t, 0]]); k.polea([h[0], alto - 8, 0]);
    k.tabla([-46, 126, 0], [62, 126, 0], 100, 20); k.tubo([10, 112, 0], [10, 4, 0], 7);
    for (const z of [-40, 40]) k.rodillo([92, 206, z], 52, 15, { color: k.C.hierro, capa: lado ? (z > 0 ? 60 : -40) : 125 });
    for (const L of ['c', 'l']) { const m = J.mano[L], o = { color: k.C.plata }; k.tubo([m[0] - 20, m[1], m[2]], [m[0] + 20, m[1], m[2]], 5, o); for (const s of [-20, 20]) k.tubo([m[0] + s, m[1], m[2]], [h[0], t, 0], 3.5, o); }
  },
  guia: ['mano', 44, 0],
  ritmo: [2, 1, 2.5, 0.5],
  fases: [['Brazos estirados, manos juntas', 'Palmas enfrentadas, muslos bajo los rodillos.'], ['Baja el agarre ante la cara', 'Suelta el aire. Codos pegados. 2 segundos.'], ['Para en lo alto del pecho', 'Omóplatos abajo y juntos. 1 segundo.'], ['Deja subir despacio', 'Coge aire. De 2 a 3 segundos.']],
  mide: ['codo', 'tronco'],
});
