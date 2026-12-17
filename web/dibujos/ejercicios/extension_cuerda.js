Dibujo.registra('extension_cuerda', {
  vistas: ['lado', 'frente'],
  pose: [
    { cadera: [0, 304.6], tronco: 8, hombros: [0, 0], cabeza: -6, brazo: { sup: [2, 0], ante: [101, -20] }, pierna: { pie: [0, 20, 32], punta: 0, fuera: 6 } },
    { cadera: [0, 304.6], tronco: 8, hombros: [0, 0], cabeza: -6, brazo: { sup: [2, 0], ante: [7, 0] }, pierna: { pie: [0, 20, 32], punta: 0, fuera: 6 } },
  ],
  equipo(k, p, J, v) {
    const Q = [150, 622, 0], lado = k.vista === 'lado';
    k.suelo(-110, lado ? 300 : 150, { ancho: 300 });
    const h = J.mano.c, c = [h[0], h[1], 0], u = v.u(v.r(Q, c)), n = v.s(c, v.k(u, Math.sqrt(112 * 112 - h[2] * h[2]))), d = v.l(v.r(Q, n)); // n: centro de la cuerda
    if (lado) { k.torre(245, -10, 640, Math.max(8, d - 120)); k.tubo([150, 640, 0], [245, 640, 0], 7); k.tubo([150, 640, 0], Q, 6); }
    else k.tubo([150, 650, 0], Q, 6);
    const capa = lado ? -20 : 120;
    k.cable([v.s(n, v.k(u, 14)), Q], { grosor: 4, capa, color: lado ? k.C.plata : k.C.acero }); k.polea(Q, { eje: lado ? [0, 0, 1] : [1, 0, 0.01] });
    for (const L of ['l', 'c']) { // cada mano, en su extremo, justo por encima del tope de goma
      const m = J.mano[L], w = v.u(v.r(m, n)), z = lado ? m[2] - 2 : m[0] + 6;
      k.tubo(n, v.s(m, v.k(w, 20)), 4.5, { color: k.C.madera, capa: z }); k.tubo(v.s(m, v.k(w, 20)), v.s(m, v.k(w, 27)), 8, { color: k.C.hierro, capa: z + 0.5 });
    }
    k.tubo(n, v.s(n, v.k(u, 16)), 5, { color: k.C.acero, capa: lado ? 70 : 130 });
  },
  guia: ['mano', 0, 0],
  ritmo: [2, 1, 3, 0.4],
  fases: [
    ['Codos pegados a las costillas', 'Palmas mirándose, antebrazos algo sobre la horizontal.'],
    ['Estira solo los codos', 'Suelta el aire. Empuja en 2 segundos.'],
    ['Separa un poco los extremos', 'Uno a cada lado de los muslos. Aguanta 1 segundo.'],
    ['Deja subir la cuerda despacio', 'Coge aire. 3 segundos, sin adelantar los codos.'],
  ],
  mide: ['codo', 'brazo'],
});
