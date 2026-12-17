Dibujo.registra('hiperextensiones', {
  vistas: ['lado', 'arriba'], mano: 'abierta',
  pose(p) { // las piernas no se mueven: el tronco recto gira en la cadera
    const q = { cadera: [0, 292], tronco: 46 + 69 * p, cabeza: -2, pierna: { muslo: [-41, 0], espinilla: [-49, 0], punta: -45 } };
    const { v } = Dibujo, H = Dibujo.cuerpo(q).marco, en = (n, u, l) => v.s(H.p, v.s(v.s(v.k(H.n, n), v.k(H.u, u)), v.k(H.l, l))), d = v.s(H.n, v.k(H.u, -0.9));
    return { ...q, brazos: { c: { mano: en(52, -14, -38), absoluta: true, codo: [d[0], d[1], 0.3] }, l: { mano: en(40, -22, 38), absoluta: true, codo: [d[0], d[1], 0.3] } } };
  },
  equipo(k, p, J, v) {
    const t = v.u([-0.656, -0.755, 0]), n = [-t[1], t[0], 0], A = J.cadera, en = (s, o, z = 0) => { const q = v.s(A, v.s(v.k(t, s), v.k(n, o))); return [q[0], q[1], z]; }, T = v.m(J.tobillo.c, J.tobillo.l, 0.5), e = [-0.707, -0.707, 0], f = [0.707, -0.707, 0];
    const pie = (a, b) => v.s(T, v.s(v.k(f, a), v.k(e, b)));
    k.suelo(-300, 290, { ancho: 300 });
    k.tubo([-250, 8, 0], [130, 8, 0], 8, { capa: -300 }); k.tubo(en(66, 50), [70, 10, 0], 8, { capa: -300 }); k.tubo(en(66, 62), pie(50, 30), 7, { capa: -301 }); k.tubo(pie(10, 34), [pie(10, 34)[0], 10, 0], 8, { capa: -300 });
    k.tabla(en(34, 41), en(106, 41), 130, 22, { capa: k.vista === 'lado' ? 60 : -250 });
    k.tabla(pie(-34, 27), pie(74, 27), 130, 12, { capa: -290 });
    const r = v.s(T, v.s(v.k(f, -28), v.k(e, -16))); k.tubo(r, pie(-34, 27), 5, { capa: -295 }); k.rodillo([r[0], r[1], 0], 130, 15, { capa: 70 });
    // desde arriba los brazos cruzados quedan debajo del pecho: piezas 10, 11, 13 y 14 de la persona (antebrazo y mano)
    if (k.vista === 'arriba') { let i = 0; k.partes.push = function (x) { i++; if ([10, 11, 13, 14].includes(i)) x[0] -= 120; this[this.length] = x; return this.length; }; }
  },
  guia: ['hombro', 0, 0],
  ritmo: [3, 0.4, 2, 1],
  fases: [['Cuerpo en línea recta', 'Glúteos firmes. La almohadilla, bajo el pliegue de la cadera.'], ['Dobla solo la cadera', 'Coge aire. Baja en 3 segundos con la espalda recta.'], ['Para con la espalda recta', 'Brazos cruzados sobre el pecho, cuello en línea.'], ['Sube apretando los glúteos', 'Suelta el aire. 2 segundos, sin pasar de la línea recta.']],
  mide: ['cadera', 'rodilla'],
});
