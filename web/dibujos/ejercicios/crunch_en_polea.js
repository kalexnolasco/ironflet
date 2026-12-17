Dibujo.registra('crunch_en_polea', {
  vistas: ['lado', 'frente'],
  pose(p) { // la cadera no se mueve: solo se enrolla la espalda; las manos van pegadas a la cabeza
    const q = { cadera: [0, 178], tronco: 8 + 8 * p, curva: 5 + 47 * p, cabeza: 4 + 4 * p, hombros: [4, 0], pierna: { muslo: [0, 0], espinilla: [-88, 0], punta: 196 } };
    const { v } = Dibujo, H = Dibujo.cuerpo(q).marco, en = (n, u, l) => v.s(H.p, v.s(v.s(v.k(H.n, n), v.k(H.u, u)), v.k(H.l, l)));
    const m = en(46, 96, 44), d = v.s(H.n, v.k(H.u, -0.45));
    return { ...q, brazo: { mano: m, codo: [d[0], d[1], 0.35] } };
  },
  equipo(k, p, J, v) {
    const P = [190, 500, 0], m = v.m(J.mano.c, J.mano.l, 0.5), a = v.u(v.r(P, m)), nudo = v.s(m, v.k(a, 42));
    k.suelo(-230, k.vista === 'lado' ? 345 : 100, { ancho: 330 }); k.tabla([-60, 7, 0], [48, 7, 0], 130, 12, { color: k.C.acero, capa: -900 });
    if (k.vista === 'lado') { k.torre(290, 0, 500, 12 + v.l(v.r(P, m)) - 130); k.tubo([290, 506, 0], [190, 506, 0], 6); }
    k.cable([P, nudo], { capa: 60 }); for (const L of ['c', 'l']) { k.cable([nudo, J.mano[L]], { color: k.C.madera, grosor: 8 }); const b = v.s(J.mano[L], v.k(a, -20)); k.tubo(J.mano[L], b, 6, { color: k.C.tinta }); }
    k.polea([190, 500, 0]);
  },
  guia: ['codo', 34, 0],
  ritmo: [2, 1, 2.5, 0.5],
  fases: [['De rodillas, espalda larga', 'Cadera encima de las rodillas, manos junto a las sienes.'], ['Enrolla la espalda', 'Suelta el aire. 2 segundos, las costillas van hacia la pelvis.'], ['Para 1 segundo', 'Abdomen apretado. No te sientes en los talones.'], ['Desenróllate despacio', 'Coge aire. De 2 a 3 segundos, sin arquear la espalda.']],
  mide: ['curva', 'codo', 'rodilla'],
});
