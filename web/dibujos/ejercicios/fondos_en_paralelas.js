Dibujo.registra('fondos_en_paralelas', {
  vistas: ['lado', 'detras'],
  // las manos no se mueven de las barras; se coloca el hombro y de ahí sale la cadera
  pose: (p) => {
    const R = Math.PI / 180, t = 7 + 11 * p, hx = 8 + 67 * p, hy = 310 + 189.6 - 76 * p, n = -2;
    return {
      cadera: [hx - 165 * Math.sin(t * R), hy - (163 - 4) * Math.cos(t * R)], tronco: t, cabeza: -t, hombros: [0, n - 2],
      brazo: { mano: [0, 310, 70], codo: [-1, 0.25, 0.1] }, pierna: { muslo: [-4, 0], espinilla: [-94, -4], punta: -165 },
    };
  },
  equipo(k, p, J) {
    const lado = k.vista === 'lado', y = J.mano.c[1], X = 205;
    k.suelo(-230, 260, { ancho: 300 });
    for (const z of [-70, 70]) {
      k.tubo([X, y, z], [X, 6, z], 8, { capa: lado ? z : -300 }); k.tubo([X, y, z], [-62, y, z], 7, { capa: lado ? z - 1 : -299, color: k.C.acero });
      k.tubo([X - 90, 6, z], [X + 40, 6, z], 7, { capa: lado ? z - 2 : -301 }); k.tubo([X - 80, 8, z], [X, 110, z], 5, { capa: lado ? z - 3 : -302 });
    }
    k.caja([125, 24, 0], [70, 46, 100], { color: k.C.madera, capa: lado ? -110 : -310 }); // escalón para subir y bajar
    k.tubo([X, 60, -70], [X, 60, 70], 7, { capa: lado ? -100 : -303 });
    if (!lado) for (const L of ['c', 'l']) k.disco([-62, y, J.mano[L][2]], [1, 0, 0], 9, 6, { color: k.C.acero, capa: 40 });
  },
  guia: ['cabeza', 100, 0],
  ritmo: [3, 0.4, 2, 0.5],
  fases: [
    ['Brazos estirados', 'Hombros lejos de las orejas, tronco casi vertical.'],
    ['Baja con los codos hacia atrás', 'Coge aire. 3 segundos, sin balancearte.'],
    ['Codos a 90 grados, no más', 'El hombro queda un poco más alto que el codo.'],
    ['Empuja las barras', 'Suelta el aire. Sube en 2 segundos.'],
  ],
  mide: ['codo', 'tronco'],
});
