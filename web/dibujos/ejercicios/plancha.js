Dibujo.registra('plancha', {
  vistas: ['lado', 'planta'], mano: 'abierta',
  pose(p, { RAD }) { // una tabla recta y quieta sobre los antebrazos y las puntas de los pies
    const g = 7.2, f = -78, T = [-268 - 60 * Math.cos(f * RAD), 9 - 60 * Math.sin(f * RAD)], c = Math.cos(g * RAD), s = Math.sin(g * RAD), S = T[0] + 448.5 * c;
    return { cadera: [T[0] + 285.5 * c, T[1] + 285.5 * s], tronco: 90 - g, cabeza: 0, brazo: { mano: [S + 90, 25, 66], codo: [-0.4, -1, 0.06] }, pierna: { pie: [T[0], T[1], 27], punta: f, rodilla: [0, -1, 0] } };
  },
  equipo(k, p) {
    k.suelo(-330, 320, { ancho: 320 }); k.tabla([-310, 5, 0], [300, 5, 0], 230, 9, { color: k.C.acero, capa: -900 });
    if (k.vista !== 'lado') return; // reloj: 10 segundos de aguante
    const c = [-200, -205], R = 46, a = Math.min(0.9999, p) * 2 * Math.PI, f = (n) => n.toFixed(1); k.cuenta(c, R + 8);
    k.pon(-500, `<circle cx="${c[0]}" cy="${c[1]}" r="${R}" fill="${k.C.piel}" stroke="${k.C.tinta}" stroke-width="5"/><path d="M${c[0]} ${c[1]} L${c[0]} ${c[1] - R + 5} A${R - 5} ${R - 5} 0 ${a > Math.PI ? 1 : 0} 1 ${f(c[0] + (R - 5) * Math.sin(a))} ${f(c[1] - (R - 5) * Math.cos(a))} Z" fill="${k.C.amarillo}"/><text x="${c[0]}" y="${c[1] + 12}" text-anchor="middle" font-size="34" font-weight="700" font-family="sans-serif" fill="${k.C.tinta}">${Math.min(10, Math.floor(p * 10 + 0.001))}s</text>`);
  },
  ciclo: 10,
  fases: [['Codos bajo los hombros', 'Antebrazos paralelos, palmas en el suelo.'], ['Cuerpo en línea recta', 'Aprieta abdomen y glúteos. Rodillas estiradas.'], ['Respira seguido y con calma', 'No aguantes el aire. Mira al suelo, entre las manos.'], ['Para a los 10 segundos', 'O antes, si la cadera se hunde o sube. De 4 a 6 veces.']],
  mide: ['codo', 'brazo', 'cadera'],
});
