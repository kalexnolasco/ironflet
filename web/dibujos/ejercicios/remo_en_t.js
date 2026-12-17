Dibujo.registra('remo_en_t', {
  vistas: ['lado', 'arriba'],
  // la barra gira sobre su anclaje, detrás de la persona: las manos siguen ese arco
  pose: (p, { mezcla, RAD }) => { const a = mezcla(20.6, 29.1, p) * RAD, r = 569.9; return {
    cadera: [-85, 284.5], tronco: 45.4, hombros: [mezcla(0, -4, p), 0],
    brazo: { mano: [-480 + r * Math.cos(a), 15 + r * Math.sin(a), 17], codo: [-1, mezcla(0.2, 1, p), mezcla(0.5, 0.35, p)] },
    pierna: { pie: [0, 20, 56], punta: 0, fuera: 8, rodilla: [1, 0.15, 0.15] },
  }; },
  equipo(k, p, J, v) {
    const A = [-480, 15, 0], m = [J.mano.c[0], J.mano.c[1], 0], u = v.u(v.r(m, A)), en = (t, dy = 0) => { const q = v.s(m, v.k(u, t)); return [q[0], q[1] + dy, 0]; }, lado = k.vista === 'lado';
    k.suelo(lado ? -520 : -230, lado ? 200 : 170, { ancho: 300 });
    if (lado) { k.caja([-480, 8, 0], [70, 14, 60]); k.disco(A, [0, 0, 1], 17, 30, { color: k.C.amarillo }); }
    k.tubo(lado ? A : en(-240), en(92), 5, { color: k.C.plata }); k.tubo(en(36), en(96), 8, { color: k.C.acero });
    k.disco(en(50), u, 36, 14); k.disco(en(66), u, 36, 14); k.disco(en(80), u, 13, 10, { color: k.C.amarillo });
    for (const L of ['c', 'l']) { const h = J.mano[L]; k.tubo(v.s(h, v.k(u, -20)), v.s(h, v.k(u, 20)), 5, { color: k.C.acero }); }
    k.tubo(v.s(J.mano.c, v.k(u, 20)), v.s(J.mano.l, v.k(u, 20)), 5, { color: k.C.acero });
  },
  guia: ['mano'],
  ritmo: [1.5, 1, 2.5, 0.5],
  fases: [['Brazos estirados, tronco a 45°', 'Espalda recta y discos en el aire.'], ['Sube el agarre al abdomen', 'Suelta el aire. Codos pegados al cuerpo.'], ['Junta los omóplatos', 'Los discos no tocan el cuerpo. 1 segundo.'], ['Baja despacio', 'Coge aire. De 2 a 3 segundos.']],
  mide: ['codo', 'rodilla', ['Tronco sobre el suelo', (J) => 90 - Math.abs(J.bisagra)]],
});
