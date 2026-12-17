Dibujo.registra('crunch_en_el_suelo', {
  vistas: ['lado', 'planta'], mano: 'abierta',
  pose(p) { // se despega solo la espalda alta; los dedos acompañan a la cabeza
    const q = { cadera: [0, 52], tronco: -90 - 4 * p, curva: 34 * p, cabeza: -9 + 12 * p, pierna: { pie: [192, 28, 30], punta: 0, rodilla: [0, 1, 0] } };
    const { v } = Dibujo, J = Dibujo.cuerpo(q), C = J.cabeza, m = v.s(C.p, v.s(v.k(C.n, -16), v.k(C.u, -4))), d = v.s(v.k(J.marco.u, 0.35), v.k(J.marco.n, 0.1));
    return { ...q, brazo: { mano: [m[0], m[1], 42], codo: [d[0], d[1], 1] } };
  },
  equipo(k) { k.suelo(-320, 300, { ancho: 360 }); k.tabla([-305, 5, 0], [130, 5, 0], 230, 9, { color: k.C.acero, capa: -900 }); },
  guia: ['cabeza', 0, -62],
  ritmo: [2, 1, 2.5, 0.5],
  fases: [['Túmbate boca arriba', 'Pies planos, rodillas a 90° y dedos detrás de las orejas.'], ['Despega cabeza y hombros', 'Suelta el aire. 2 segundos, costillas hacia la pelvis.'], ['Para 1 segundo', 'La zona lumbar sigue apoyada. Codos abiertos.'], ['Baja despacio', 'Coge aire. De 2 a 3 segundos, hasta apoyar la cabeza.']],
  mide: [['Espalda alta sube', (J) => 90 - Math.acos(Math.min(1, J.marco.u[1])) * 180 / Math.PI], 'rodilla'],
});
