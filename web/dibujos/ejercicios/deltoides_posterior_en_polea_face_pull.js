Dibujo.registra('deltoides_posterior_en_polea_face_pull', {
  vistas: ['lado', 'detras'],
  pose(p) {
    const m = (a, b, t = p) => a.map((x, i) => x + (b[i] - x) * t), H = m([183, 505, 15], [58, 535, 122]); H[2] += 14 * Math.sin(Math.PI * p);
    return { cadera: [0, 305], tronco: 0, hombros: [4 - 10 * p, 0], brazo: { mano: H, codo: m([0, -0.7, 0.7], [0.46, -0.16, 0.87], Math.min(1, p * 1.3)) }, pierna: { pie: [2, 20, 38], punta: 0, fuera: 10, rodilla: [1, 0, 0.15] } };
  },
  equipo(k, p, J, v) {
    const ojos = 548, P = [352, ojos, 0]; k.suelo(-110, 450, { ancho: 400 });
    const m = v.m(J.mano.c, J.mano.l, 0.5), al = v.u(v.r(P, m)), nudo = v.s(m, v.k(al, Math.sqrt(Math.max(1, 128 * 128 - J.mano.c[2] ** 2)))); // la cuerda no se estira
    const detras = k.vista === 'detras';
    if (detras) { k.caja([400, 300, 0], [60, 600, 70], { capa: -600 }); } else k.torre(402, 0, 590, (v.l(v.r(P, nudo)) - 40) * 0.5);
    k.caja([362, ojos, 0], [16, 40, 30], { color: k.C.acero, capa: detras ? -500 : 5 }); k.polea(P, { capa: detras ? -490 : 8 });
    k.cable([P, nudo], { grosor: 4, capa: detras ? -400 : 0 });
    for (const L of ['c', 'l']) {
      const h = J.mano[L], t = v.u(v.r(h, nudo)); k.tubo(nudo, v.s(h, v.k(t, 18)), 4, { color: k.C.madera, capa: detras ? -300 : L === 'c' ? h[2] - 4 : h[2] - 6 });
      k.disco(v.s(h, v.k(t, 21)), t, 8, 10, { color: k.C.tinta, capa: detras ? h[0] * -1 - 2 : h[2] - 3 });
    }
    k.disco(nudo, [0, 0, 1], 7, 8, { color: k.C.plata, capa: detras ? -290 : 12 });
  },
  guia: ['mano', 0, -30],
  ritmo: [1.5, 1, 3, 0.4],
  fases: [['Brazos al frente, cable tenso', 'Polea a la altura de los ojos, hombros abajo.'], ['Tira de la cuerda hacia la cara', 'Suelta el aire. Separa las manos y abre los codos.'], ['Manos a los lados de la cara', '1 segundo. Manos más altas que los codos.'], ['Vuelve despacio', 'Coge aire. 3 segundos, sin soltar la tensión.']],
  mide: ['codo', 'brazo'],
});
