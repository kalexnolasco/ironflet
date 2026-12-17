(() => {
  // Solo gira el tobillo: el cuerpo entero sube en vertical sobre la base de los dedos, que no se mueve del borde (BASE).
  const R = Math.PI / 180, BASE = [44, 62], LARGO = 286 * Math.cos(2.5 * R);
  Dibujo.registra('gemelo_de_pie', {
    vistas: ['lado', 'detras'],
    pose(p) {
      const g = 9 - 42 * p, c = Math.cos(g * R), s = Math.sin(g * R), t = [BASE[0] - 46 * c - 19 * s, BASE[1] - 46 * s + 19 * c], x = 22, y = t[1] + Math.sqrt(LARGO * LARGO - (x - t[0]) * (x - t[0]));
      return { cadera: [x, y], tronco: 1, brazo: { mano: [x + 88, y + 143, 62], codo: [-0.2, -1, 0.25] }, pierna: { pie: [t[0], t[1], 29], punta: g, rodilla: [1, 0, 0] } };
    },
    equipo(k, p, J) {
      const lado = k.vista === 'lado', S = J.hombro.c, y = S[1] + 29, o = lado ? {} : { capa: -300 };
      k.suelo(-90, 290, { ancho: 330 });
      if (lado) k.torre(225, 0, 560, 44 * p); k.tubo([70, 8, 0], [225, 8, 0], 7, o);
      k.caja([78, BASE[1] / 2, 0], [100, BASE[1], 150], { color: k.C.acero, capa: -80 }); // plataforma: el talón queda fuera
      // almohadillas sobre los hombros, unidas a la palanca que gira en la torre
      for (const L of ['c', 'l']) {
        const s = L === 'c' ? 1 : -1, z = s * 54, h = J.mano[L], f = lado ? { capa: L === 'c' ? 66 : -90 } : { capa: -120 };
        k.caja([S[0] - 2, y, z], [78, 18, 40], lado ? { capa: L === 'c' ? 92 : -70 } : { capa: 60 });
        k.tubo([S[0] + 30, y + 12, z], [190, 520, s * 30], 6, f); k.tubo([h[0], h[1] - 18, h[2]], [h[0], y + 12 + (508 - y) * (h[0] - S[0] - 30) / (160 - S[0]), h[2]], 5, { color: k.C.tinta, capa: lado ? (L === 'c' ? 64 : -80) : -110 });
      }
      if (lado) k.polea([190, 520, 0]);
    },
    guia: ['tobillo', -90, 0],
    ritmo: [1.5, 1, 2.5, 1],
    fases: [['Talones por debajo del borde', 'Para 1 segundo, sin rebotar. Rodillas casi rectas.'], ['Sube los talones', 'Suelta el aire. De 1 a 2 segundos.'], ['Arriba del todo', 'Aguanta 1 segundo. Empuja con el dedo gordo.'], ['Baja despacio', 'Coge aire. De 2 a 3 segundos.']],
    mide: [['Tobillo (0° = recto)', (J) => { const f = J.eje.pc, t = J.eje.ec.t; return 90 - Math.acos(f[0] * t[0] + f[1] * t[1] + f[2] * t[2]) / R; }], 'rodilla'],
  });
})();
