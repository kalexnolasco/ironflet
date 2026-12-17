Dibujo.registra('press_declinado', {
  vistas: ['lado', 'planta'],
  pose(p) {
    const s = Math.sin(Math.PI * p) * 10, m = (a, b) => a + (b - a) * p;
    return { cadera: [0, 205], tronco: -107, brazo: { mano: [m(-156, -95), m(346.4, 219), m(74, 141) + s], codo: [m(0.25, 0.4), m(-0.4, -0.85), m(0.9, 0.35)] }, pierna: { pie: [243, 163, 34], rodilla: [0.2, 1, 0] } };
  },
  equipo(k, p, J, v) {
    const lado = k.vista === 'lado', a = lado ? {} : { capa: -300 }, T = J.tobillo.c, R = J.rodilla.c;
    k.suelo(-310, 330, { ancho: 420 });
    k.tubo([-235, 8, -70], [-235, 8, 70], 7); k.tubo([120, 8, -70], [120, 8, 70], 7); k.tubo([-235, 8, 0], [215, 8, 0], 7);
    k.tubo([-220, 85, 0], [-220, 8, 0], 7); k.tubo([75, 165, 0], [75, 8, 0], 7);
    k.tabla([-272, 70, 0], [96, 183, 0], 84, 20, a);
    k.tubo([96, 175, 0], [196, 112, 0], 6, a); k.tubo([196, 112, 0], [263, 198, 0], 5, a); k.tubo([196, 112, 0], [196, 8, 0], 6, a);
    const t = v.u(v.r(T, R)), n = [-t[1], t[0], 0]; // delante de la espinilla: rodillo sobre el empeine; detrás, otro bajo la pantorrilla
    const q = v.s(T, v.s(v.k(n, 30), v.k(t, -12))), b = v.s(T, v.s(v.k(n, -34), v.k(t, -48)));
    k.rodillo([b[0], b[1], 0], 130, 15, { color: k.C.acero, capa: -80 }); k.rodillo([q[0], q[1], 0], 130, 15, { color: k.C.acero, capa: lado ? 90 : 260 });
    for (const L of ['c', 'l']) k.mancuerna(J.mano[L], [0, 0, 1]);
  },
  guia: ['mano', 0, 0],
  ritmo: [3, 0.4, 1.5, 0.5],
  fases: [['Manos encima de los hombros', 'Banco a 15-20° y pies bien sujetos bajo los rodillos.'], ['Baja y abre un poco', 'Coge aire. 3 segundos, nunca hacia la cara.'], ['Para al lado del pecho bajo', 'Codos debajo de las manos, sin bajar más.'], ['Empuja hacia arriba', 'Suelta el aire. Las dos a la vez.']],
  mide: ['codo', 'brazo'],
});
