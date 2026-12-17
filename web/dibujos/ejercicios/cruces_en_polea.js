Dibujo.registra('cruces_en_polea', {
  vistas: ['frente', 'arriba'],
  pose(p, { RAD }) { // solo gira el hombro: el codo se queda doblado 25°
    const a = 88 - 90 * p, c = 25, cae = (12 + 3 * p) * RAD, hacia = (g) => { const x = Math.cos(cae) * Math.cos(g * RAD), y = -Math.sin(cae), z = Math.cos(cae) * Math.sin(g * RAD); return [Math.atan2(x, -y) / RAD, Math.asin(z) / RAD]; };
    return { cadera: [0, 294], tronco: 3, brazo: { sup: hacia(a), ante: hacia(a - c) }, piernas: { c: { pie: [48, 20, 32], punta: 0, fuera: 8, rodilla: [1, 0, 0.1] }, l: { pie: [-52, 20, 32], punta: 0, fuera: 8, rodilla: [1, 0, 0.1] } } };
  },
  equipo(k, p, J, v) {
    const arr = k.vista === 'arriba', y = J.hombro.c[1];
    k.suelo(-120, 240, { ancho: 760 });
    for (const L of ['c', 'l']) { const s = L === 'c' ? 1 : -1, z = 330 * s, h = J.mano[L], q = [-20, y, 300 * s];
      k.torre(-20, z, 520, 75 * p, { fondo: 44, capa: arr ? undefined : -90 });
      k.caja([-20, y, z - 14 * s], [30, 34, 34], { color: k.C.acero, capa: arr ? 540 : -80 }); k.polea(q, { eje: arr ? [0, 1, 0] : [1, 0, 0], capa: arr ? 545 : -75 });
      const u = v.u(v.r(q, h)), w = v.s(h, v.k(u, 34)); // cable de la polea al asa, y el asa en la mano
      k.cable([q, w], { capa: arr ? 380 : h[0] - 6 }); for (const d of [-16, 16]) k.cable([w, [h[0], h[1] + d, h[2]]], { color: k.C.tinta, grosor: 4, capa: arr ? 381 : h[0] - 5 });
      k.tubo([h[0], h[1] - 20, h[2]], [h[0], h[1] + 20, h[2]], 5, { color: k.C.tinta }); }
  },
  guia: ['mano', 0, 0],
  ritmo: [1.5, 1, 3, 0.4],
  fases: [['Brazos abiertos a los lados', 'Poleas a la altura del hombro y tronco recto.'], ['Junta las manos en arco', 'Suelta el aire. El codo no cambia.'], ['Manos juntas delante del pecho', '1 segundo, sin cruzarlas y con los hombros abajo.'], ['Abre despacio', 'Coge aire. 3 segundos, sin pasar detrás del cuerpo.']],
  mide: ['codo', 'brazo', 'tronco'],
});
