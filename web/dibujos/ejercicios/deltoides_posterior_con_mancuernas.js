(() => {
  const { v } = Dibujo, G = 180 / Math.PI, alado = (a, t) => v.u(v.r(a, v.k(t, v.p(a, t))));
  const ang = (d) => [Math.atan2(d[0], -d[1]) * G, Math.asin(Math.max(-1, Math.min(1, d[2]))) * G];
  const dobla = (d, hacia, g) => v.s(v.k(d, Math.cos(g / G)), v.k(alado(hacia, d), Math.sin(g / G)));
  const D0 = v.u([-0.12, -1, 0.03]), D1 = v.u([0.1, -0.2, 0.97]);
  Dibujo.registra('deltoides_posterior_con_mancuernas', {
    vistas: ['detras', 'lado'],
    pose(p) {
      const w = Math.acos(v.p(D0, D1)), d = v.u(v.s(v.k(D0, Math.sin((1 - p) * w)), v.k(D1, Math.sin(p * w)))); // arco
      return { cadera: [0, 175], tronco: 44.5, cabeza: 0, hombros: [-8 * p, 0], brazo: { sup: ang(d), ante: ang(dobla(d, [1, 0, 0], 20)) }, pierna: { pie: [45, 20, 130], punta: 0, fuera: 40, rodilla: [0.7, 0.5, 1.3] } };
    },
    equipo(k, p, J) {
      k.suelo(-120, 270, { ancho: 430 });
      const e = (s, n) => { const a = 44.5 / G; return [Math.sin(a) * s + Math.cos(a) * n, 175 + Math.cos(a) * s - Math.sin(a) * n, 0]; };
      const o = { capa: -100 };
      k.tabla(e(14, 52), e(160, 52), 56, 20, o); k.tabla([-62, 134, 0], [38, 134, 0], 56, 20, o); // respaldo a 45° y asiento
      k.tubo([-10, 122, 0], [-10, 10, 0], 8, o); k.tubo([-60, 8, 0], [150, 8, 0], 7, o); k.tubo(e(95, 64), [135, 10, 0], 6, { ...o, color: k.C.acero });
      for (const x of [-60, 150]) k.tubo([x, 8, -48], [x, 8, 48], 7, o);
      for (const L of ['c', 'l']) k.mancuerna(J.mano[L], alado([1, 0, 0], J.eje['a' + L].t), { r: 15, medio: 19 });
    },
    guia: ['mano'],
    ritmo: [1.5, 1, 3, 0.4],
    fases: [['Pecho en el respaldo a 45°', 'Brazos colgando y codos un poco doblados.'], ['Abre los brazos a los lados', 'Suelta el aire. El pecho no se despega.'], ['Para casi a la altura del hombro', 'Junta las escápulas 1 segundo.'], ['Baja despacio', 'Coge aire. 3 segundos, mirando al suelo.']],
    mide: ['codo', 'brazo'],
  });
})();
