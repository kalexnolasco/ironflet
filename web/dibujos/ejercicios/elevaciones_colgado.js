Dibujo.registra('elevaciones_colgado', {
  vistas: ['lado', 'frente'],
  pose(p) { // hombros y brazos fijos: se doblan la cadera y las rodillas, y al final se enrolla la pelvis
    const e = Math.pow(p, 1.6), q = { cadera: [0, 0], tronco: -3 - 23 * e, curva: 3 + 23 * e, cabeza: 0 };
    const H = Dibujo.cuerpo(q).marco.p, m = 7 + 97 * p; q.cadera = [-H[0], 506 - H[1]];
    return { ...q, brazo: { mano: [6, 692, 84], codo: [-0.2, 0, 1] }, pierna: { muslo: [m, -3], espinilla: [m - 3 - 87 * p, -2], punta: -48 + 30 * p } };
  },
  equipo(k) {
    k.suelo(-190, 190, { ancho: 420 }); k.tubo([6, 692, -170], [6, 692, 170], 6, { color: k.C.plata });
    for (const z of [-170, 170]) if (k.vista !== 'lado' || z < 0) { k.tubo([6, 4, z], [6, 715, z], 8, { capa: -800 }); if (k.vista === 'lado') k.tubo([-80, 8, z], [92, 8, z], 8, { capa: -800 }); }
    if (k.vista === 'lado') k.caja([-135, 32, 0], [80, 64, 100], { color: k.C.madera, capa: -700 });
  },
  guia: ['rodilla', 30, 0],
  ritmo: [2, 1, 2.5, 0.8],
  fases: [['Cuelga quieto', 'Brazos rectos, hombros lejos de las orejas, abdomen firme.'], ['Sube las rodillas', 'Suelta el aire. 2 segundos, sin balancearte.'], ['Enrolla la pelvis', 'Rodillas algo por encima de la cadera. Para 1 segundo.'], ['Baja despacio', 'Coge aire. De 2 a 3 segundos, sin arquear la espalda.']],
  mide: [['Cadera doblada', (J) => { const a = Dibujo.v.u(Dibujo.v.r(J.rodilla.c, J.cad.c)); return Math.acos(Math.max(-1, Math.min(1, -Dibujo.v.p(a, J.marco.u)))) * 180 / Math.PI; }], 'rodilla', 'codo'],
});
