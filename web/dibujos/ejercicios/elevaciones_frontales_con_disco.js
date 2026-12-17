Dibujo.registra('elevaciones_frontales_con_disco', {
  vistas: ['lado', 'frente'],
  pose(p) {
    const g = (17 + 72 * p) * Math.PI / 180, R = 187.3; // arco alrededor del hombro: el codo no cambia
    return { cadera: [0, 305], tronco: 0, brazo: { mano: [R * Math.sin(g), 468 - R * Math.cos(g), 44], codo: [-Math.cos(g), -Math.sin(g), 0.45] }, pierna: { pie: [2, 20, 38], punta: 0, fuera: 10, rodilla: [1, 0, 0.15] } };
  },
  equipo(k, p, J, v) {
    k.suelo(-130, 230, { ancho: 320 });
    const c = v.m(J.mano.c, J.mano.l, 0.5), g = 14 * (1 - p) * Math.PI / 180, n = [Math.cos(g), -Math.sin(g), 0], fr = k.vista === 'frente';
    k.disco(c, n, 44, 12, { capa: fr ? 150 : 40, cristal: fr, ancho: fr ? 6 : 3 }); k.disco(c, n, 9, 16, { color: k.C.plata, capa: fr ? 151 : 41 });
    if (k.vista === 'lado') { // deltoides delantero: de lado, el borde de delante del hombro
      const S = J.hombro.c, a = k.pr(S), b = k.pr(J.codo.c), d = [b[0] - a[0], b[1] - a[1]], m = Math.hypot(...d), w = [d[1] / m, -d[0] / m];
      const P = (t, r) => `${(a[0] + d[0] * t + w[0] * r).toFixed(1)} ${(a[1] + d[1] * t + w[1] * r).toFixed(1)}`;
      k.pon((S[2] + J.codo.c[2]) / 2 + 7.5, `<path d="M${P(-0.12, 6)} C${P(-0.08, 17)} ${P(0.04, 20)} ${P(0.16, 18.5)} C${P(0.3, 18)} ${P(0.42, 16)} ${P(0.5, 12)} C${P(0.4, 4)} ${P(0.24, -1)} ${P(0.1, -1)} C${P(0, -1)} ${P(-0.1, 1)} ${P(-0.12, 6)} Z" fill="${k.C.rojo}" stroke="${k.C.tinta}" stroke-width="1.6"/>`);
    }
  },
  guia: ['mano', 0, 0],
  ritmo: [2, 0.5, 3, 0.4],
  fases: [['Disco delante de los muslos', 'Una mano a cada lado, como un volante.'], ['Sube el disco al frente', 'Suelta el aire. El tronco no se mueve.'], ['Para a la altura del hombro', 'Codos igual de doblados, hombros abajo.'], ['Baja despacio', 'Coge aire. 3 segundos, sin tocar los muslos.']],
  mide: ['brazo', 'codo'],
});
