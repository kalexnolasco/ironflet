Dibujo.registra('elevaciones_laterales_maquina', {
  vistas: ['frente', 'lado'],
  pose(p) {
    return { cadera: [0, 165], tronco: -2, brazo: { sup: [0, 9 + 76 * p], ante: [90, 0] }, pierna: { pie: [143, 20, 36], punta: 0, fuera: 6 } };
  },
  equipo(k, p, J, v) {
    const lado = k.vista === 'lado';
    k.suelo(-175, 235, { ancho: 420 });
    if (lado) k.torre(-125, 0, 440, 70 * p, { capa: -200 }); else for (const z of [-40, 40]) k.tubo([-125, 6, z], [-125, 440, z], 8, { capa: -300 });
    if (!lado) k.tubo([-125, 440, -40], [-125, 440, 40], 8, { capa: -300 });
    k.tabla([-52, 150, 0], [-58, 350, 0], 104, 20, { capa: -90 }); k.tabla([-50, 126, 0], [78, 126, 0], 96, 20); k.tubo([8, 112, 0], [8, 8, 0], 8); k.tubo([-125, 8, 0], [60, 8, 0], 7);
    k.tubo([-88, J.hombro.c[1], -62], [-88, J.hombro.c[1], 62], 7, { capa: -250 }); if (lado) k.tubo([-100, J.hombro.c[1], 0], [-84, J.hombro.c[1], 0], 7, { capa: -250 });
    for (const L of ['c', 'l']) {
      const z = L === 'c' ? 1 : -1, S = J.hombro[L], d = J.eje['b' + L].t, f = v.u([0, d[2] * z, -d[1] * z]); // f: hacia fuera del brazo
      const en = (a, b, x) => [x, S[1] + d[1] * a + f[1] * b, S[2] + d[2] * a + f[2] * b];
      const of = lado ? { capa: z > 0 ? 60 : -140 } : { capa: -120 };
      const eje = [-84, S[1], S[2]];
      k.tubo(eje, en(30, 34, -84), 6, { ...of, color: k.C.acero }); k.tubo(en(30, 34, -84), en(72, 34, -84), 6, { ...of, color: k.C.acero }); // palanca
      k.tubo(en(72, 34, -84), en(72, 34, S[0]), 6, { ...of, color: k.C.acero });
      k.disco(eje, [1, 0, 0], 15, 10, { color: k.C.amarillo, capa: of.capa + 1 }); // eje a la altura del hombro
      const P = []; for (const a of [50, 92]) for (const b of [18, 33]) for (const x of [-26, 26]) P.push(en(a, b, S[0] + x));
      const h = J.mano[L];
      k.bulto(P, { ancho: 4, color: k.C.tinta, borde: k.C.plata, capa: lado ? (z > 0 ? 95 : -130) : 30, opaco: lado && z > 0 ? 0.55 : 1 }); // almohadilla
      k.tubo(v.s(h, v.k(d, -20)), v.s(h, v.k(d, 20)), 6, { color: k.C.tinta, capa: lado ? (z > 0 ? 100 : -100) : h[0] + 5 }); // agarre
    }
  },
  guia: ['codo'],
  ritmo: [1.5, 0.5, 3, 0.4],
  fases: [['Brazos junto al cuerpo', 'Eje de la máquina a la altura del hombro.'], ['Empuja con los brazos', 'Suelta el aire. Las manos solo guían.'], ['Codos a la altura del hombro', 'Nunca más altos y sin encoger los hombros.'], ['Baja despacio', 'Coge aire. 3 segundos, sin que choquen las placas.']],
  mide: ['brazo', 'codo'],
});
