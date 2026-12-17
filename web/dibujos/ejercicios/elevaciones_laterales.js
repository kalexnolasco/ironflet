(() => {
  const { v } = Dibujo, G = 180 / Math.PI, alado = (a, t) => v.u(v.r(a, v.k(t, v.p(a, t))));
  const ang = (d) => [Math.atan2(d[0], -d[1]) * G, Math.asin(Math.max(-1, Math.min(1, d[2]))) * G];
  const dobla = (d, hacia, g) => v.s(v.k(d, Math.cos(g / G)), v.k(alado(hacia, d), Math.sin(g / G)));
  Dibujo.registra('elevaciones_laterales', {
    vistas: ['frente', 'lado'],
    pose(p) {
      const t = (8 + 77 * p) / G, az = (10 + 15 * p) / G, d = [Math.sin(t) * Math.sin(az), -Math.cos(t), Math.sin(t) * Math.cos(az)]; // 25° por delante del cuerpo
      return { cadera: [0, 305], tronco: 0, brazo: { sup: ang(d), ante: ang(dobla(d, [1, -0.15 * p, 0], 20)) }, pierna: { pie: [2, 20, 38], punta: 0, fuera: 10, rodilla: [1, 0, 0.15] } };
    },
    equipo(k, p, J) { k.suelo(-120, 150, { ancho: 430 }); for (const L of ['c', 'l']) k.mancuerna(J.mano[L], alado([1, 0.25 * p, 0], J.eje['a' + L].t), { medio: 20, r: 17 }); },
    guia: ['mano'],
    ritmo: [2, 0.5, 3, 0.4],
    fases: [['Mancuernas junto a los muslos', 'Codos un poco doblados, hombros abajo.'], ['Sube guiando con los codos', 'Suelta el aire. Brazos algo por delante.'], ['Para a la altura del hombro', 'Nunca más alto y sin encoger el cuello.'], ['Baja despacio', 'Coge aire. 3 segundos, sin apoyar en los muslos.']],
    mide: ['brazo', 'codo'],
  });
})();
