Dibujo.registra('oblicuos_en_el_suelo', {
  vistas: ['lado', 'planta'], mano: 'abierta',
  pose(p) { // tumbado sobre el lado derecho, con el pecho hacia quien mira; solo se dobla la cintura
    const q = { cadera: [0, 63], tronco: -81, rueda: -90, inclina: 4 - 22 * p, cabeza: 0,
      piernas: { c: { muslo: [88, 45], espinilla: [87, -45] }, l: { muslo: [82, -45], espinilla: [83, 45] } } };
    const { v } = Dibujo, J = Dibujo.cuerpo(q), C = J.cabeza, m = v.s(C.p, v.s(v.k(C.l, -31), v.s(v.k(C.n, 8), v.k(C.u, 2))));
    return { ...q, brazos: { c: { mano: [-118, 30, 170], absoluta: true, codo: [1, 0.2, 0] }, l: { mano: m, absoluta: true, codo: [0.25, 1, 0] } } };
  },
  equipo(k) {
    k.suelo(-320, 280, { ancho: 460 }); k.tabla([-300, 5, 30], [250, 5, 30], 300, 9, { color: k.C.acero, capa: -900 });
    for (let i = 0; i < 3; i++) k.tabla([-272, 17 + i * 16, 0], [-196, 17 + i * 16, 0], 90, 15, { color: i % 2 ? k.C.plata : k.C.piel, capa: -300 + i, ancho: 3 });
  },
  guia: ['cabeza', -62, 0],
  ritmo: [2, 1, 2.5, 0.5],
  fases: [['Túmbate de lado', 'Caderas y rodillas una encima de otra, cabeza apoyada.'], ['Costillas hacia la cadera', 'Suelta el aire. 2 segundos, sin girar el cuerpo.'], ['Para 1 segundo', 'Bastan unos centímetros. Los dedos solo rozan la sien.'], ['Baja despacio', 'Coge aire. De 2 a 3 segundos. Luego, el otro lado.']],
  mide: [['Cintura doblada de lado', (J, p) => 22 * p], 'rodilla'],
});
