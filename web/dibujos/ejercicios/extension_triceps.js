Dibujo.registra('extension_triceps', {
  vistas: ['lado', 'frente'],
  pose: [
    { cadera: [0, 304.6], tronco: 8, hombros: [0, 0], cabeza: -6, brazo: { sup: [3, 0], ante: [101, 0] }, pierna: { pie: [0, 20, 32], punta: 0, fuera: 6 } },
    { cadera: [0, 304.6], tronco: 8, hombros: [0, 0], cabeza: -6, brazo: { sup: [3, 0], ante: [8, 0] }, pierna: { pie: [0, 20, 32], punta: 0, fuera: 6 } },
  ],
  equipo(k, p, J, v) {
    const Q = [150, 622, 0], lado = k.vista === 'lado';
    k.suelo(-110, lado ? 300 : 150, { ancho: 300 });
    const h = J.mano.c, c = [h[0], h[1], 0], d = v.r(Q, c), u = v.u(d);
    if (lado) { k.torre(245, -10, 640, Math.max(8, v.l(d) - 222)); k.tubo([150, 640, 0], [245, 640, 0], 7); k.tubo([150, 640, 0], Q, 6); }
    else k.tubo([150, 650, 0], Q, 6);
    const capa = lado ? -20 : 120; // el cable pasa por delante del cuerpo
    k.cable([v.s(c, v.k(u, 22)), Q], { grosor: 4, capa, color: lado ? k.C.plata : k.C.acero }); k.polea(Q, { eje: lado ? [0, 0, 1] : [1, 0, 0.01] });
    k.tubo(c, v.s(c, v.k(u, 24)), 4, { color: k.C.acero, capa });
    k.barra(h, { medio: 92, r: 0 });
    // palmas hacia abajo: los pulgares rodean la barra por dentro
    if (!lado) for (const [L, s] of [['c', 1], ['l', -1]]) { const m = J.mano[L], t = J.eje['a' + L].t; k.tubo(v.s(m, v.s(v.k(t, -4), [0, 0, -14 * s])), v.s(m, v.s(v.k(t, 10), [0, 0, -8 * s])), 3.5, { color: k.C.piel, capa: m[0] + 12 }); }
  },
  guia: ['mano', 0, 0],
  ritmo: [2, 1, 3, 0.4],
  fases: [
    ['Codos pegados a las costillas', 'Palmas hacia abajo, antebrazos algo sobre la horizontal.'],
    ['Estira solo los codos', 'Suelta el aire. Empuja en 2 segundos.'],
    ['Barra delante de los muslos', 'Aguanta 1 segundo, con las muñecas rectas.'],
    ['Deja subir la barra despacio', 'Coge aire. 3 segundos, sin mover los codos.'],
  ],
  mide: ['codo', 'brazo'],
});
