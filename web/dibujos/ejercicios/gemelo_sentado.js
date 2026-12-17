(() => {
  // Solo gira el tobillo: los talones empujan las rodillas y la almohadilla hacia arriba. BASE = base de los dedos, quieta.
  const R = Math.PI / 180, BASE = [192, 55], Y = 203;
  const pie = (p) => { const g = 13 - 37 * p, c = Math.cos(g * R), s = Math.sin(g * R); return { g, t: [BASE[0] - 46 * c - 19 * s, BASE[1] - 46 * s + 19 * c] }; };
  const rodilla = (t) => { const d = [t[0], t[1] - Y], n = Math.hypot(d[0], d[1]), h = Math.sqrt(143 * 143 - n * n / 4); return [d[0] / 2 - (d[1] / n) * h, Y + d[1] / 2 + (d[0] / n) * h]; };
  // almohadilla: apoyada en el muslo, 4 cm por encima de la rótula
  const pad = (K) => { const u = [K[0] / 143, (K[1] - Y) / 143], n = [-u[1], u[0]]; return { u, n, c: [u[0] * 93 + n[0] * 36, Y + u[1] * 93 + n[1] * 36] }; };
  Dibujo.registra('gemelo_sentado', {
    vistas: ['lado', 'detras'],
    pose(p) {
      const { g, t } = pie(p), q = pad(rodilla(t));
      return { cadera: [0, Y], tronco: 0, brazo: { mano: [q.c[0] + q.n[0] * 30, q.c[1] + q.n[1] * 30, 34], codo: [-0.4, -1, 0.7] }, pierna: { pie: [t[0], t[1], 29], punta: g, rodilla: [1, 1, 0] } };
    },
    equipo(k, p, J) {
      const lado = k.vista === 'lado', K = J.rodilla.c, { u, n, c } = pad(K), o = lado ? {} : { capa: -300 }, PIV = [292, 150];
      k.suelo(-110, 340, { ancho: 320 });
      k.tabla([-52, Y - 40, 0], [58, Y - 40, 0], 110, 20, lado ? {} : { capa: 40 }); k.tubo([0, Y - 50, 0], [0, 8, 0], 7, { capa: lado ? undefined : -60 }); k.tubo([-50, 8, 0], [300, 8, 0], 7, o);
      k.caja([226, BASE[1] / 2, 0], [100, BASE[1], 140], { color: k.C.acero, capa: -80 });
      // palanca con los discos: gira delante y empuja la almohadilla contra el muslo
      const a = [c[0] + n[0] * 14, c[1] + n[1] * 14], b = [214, a[1] + 14];
      k.tubo([PIV[0], PIV[1], 0], [PIV[0], 8, 0], 7, o); k.tubo([PIV[0], PIV[1], 0], [b[0], b[1], 0], 6, { color: k.C.acero, ...o }); k.tubo([b[0], b[1], 0], [a[0], a[1], 0], 6, { color: k.C.acero, ...o });
      k.polea([PIV[0], PIV[1], 0], o); if (lado) { k.disco([b[0], b[1], 30], [0, 0, 1], 42, 18); k.disco([b[0], b[1], 42], [0, 0, 1], 8, 14, { color: k.C.plata }); }
      k.tabla([c[0] - u[0] * 24, c[1] - u[1] * 24, 0], [c[0] + u[0] * 24, c[1] + u[1] * 24, 0], 116, 24, { capa: lado ? 45 : -100 });
      for (const L of ['c', 'l']) { const h = J.mano[L]; k.tubo([c[0], c[1], h[2]], [h[0] + n[0] * 16, h[1] + n[1] * 16, h[2]], 5, { color: k.C.tinta, capa: lado ? (L === 'c' ? 44 : -60) : -110 }); }
    },
    guia: ['tobillo', -95, 0],
    ritmo: [1.5, 1, 2.5, 1],
    fases: [['Talones por debajo del borde', 'Para 1 segundo, sin rebotar. Espalda recta.'], ['Sube los talones', 'Suelta el aire. De 1 a 2 segundos, sin tirar.'], ['Arriba del todo', 'Aguanta 1 segundo. El tronco no ayuda.'], ['Baja despacio', 'Coge aire. De 2 a 3 segundos.']],
    mide: [['Tobillo (0° = recto)', (J) => { const f = J.eje.pc, t = J.eje.ec.t; return 90 - Math.acos(f[0] * t[0] + f[1] * t[1] + f[2] * t[2]) / R; }], 'rodilla'],
  });
})();
