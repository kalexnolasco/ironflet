Dibujo.registra('contractor_de_pecho', {
  vistas: ['frente', 'arriba'],
  pose(p, { RAD }) { // las asas giran alrededor del hombro; el codo se queda doblado 25°
    const a = 88 - 90 * p, c = 25, cae = 10 * RAD, hacia = (g) => { const x = Math.cos(cae) * Math.cos(g * RAD), y = -Math.sin(cae), z = Math.cos(cae) * Math.sin(g * RAD); return [Math.atan2(x, -y) / RAD, Math.asin(z) / RAD]; };
    return { cadera: [0, 165], tronco: -2, brazo: { sup: hacia(a), ante: hacia(a - c) }, pierna: { pie: [143, 20, 34], punta: 0, rodilla: [0.3, 1, 0] } };
  },
  equipo(k, p, J) {
    const arr = k.vista === 'arriba', baja = { capa: arr ? 40 : undefined };
    k.suelo(-190, 220, { ancho: 560 });
    k.tubo([-95, 8, -180], [-95, 8, 120], 7); k.tubo([-95, 8, 0], [60, 8, 0], 7);
    k.torre(-130, -150, 440, 70 * p, { capa: arr ? -50 : -220 });
    k.tabla([-52, 150, 0], [-60, 385, 0], 110, 20, { capa: arr ? 60 : undefined }); k.tabla([-50, 126, 0], [78, 126, 0], 100, 20, arr ? { capa: -60 } : {}); k.tubo([8, 112, 0], [8, 8, 0], 7);
    for (const L of ['c', 'l']) { const s = L === 'c' ? 1 : -1, h = J.mano[L], e = [J.hombro[L][0], 232, 74 * s]; // palanca que gira debajo del hombro, con el asa vertical
      k.tubo([-95, 232, 74 * s], e, 6, baja); k.tubo([-95, 232, 74 * s], [-95, 8, 74 * s], 6, { capa: arr ? -70 : -210 });
      k.tubo(e, [h[0], 232, h[2]], 6, { color: k.C.acero, ...baja }); k.disco(e, [0, 1, 0], 13, 12, { color: k.C.amarillo, capa: arr ? 42 : undefined });
      k.tubo([h[0], 232, h[2]], [h[0], h[1] + 30, h[2]], 6, { color: k.C.tinta, capa: arr ? undefined : h[0] - 2 }); }
  },
  guia: ['mano', 0, 0],
  ritmo: [1.5, 1, 3, 0.4],
  fases: [['Brazos abiertos a los lados', 'Manos a la altura del pecho, nunca detrás del hombro.'], ['Cierra en arco', 'Suelta el aire. El codo no cambia.'], ['Junta las asas y para', '1 segundo, con los hombros abajo.'], ['Abre despacio', 'Coge aire. 3 segundos, espalda en el respaldo.']],
  mide: ['codo', 'brazo'],
});
