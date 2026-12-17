Dibujo.registra('peso_muerto', {
  vistas: ['lado', 'frente'],
  // los brazos cuelgan estirados: la rodilla y el tronco mandan, y la barra sube en vertical pegada a las piernas
  pose: (p, { mezcla, RAD }) => {
    const t = 60 * (1 - Math.pow(p, 1.7)), f = (3 + 77 * Math.pow(1 - p, 1.4)) * RAD, g = t * RAD, ad = mezcla(22, 0, p), bx = 28 - 13 * Math.sin(Math.PI * Math.pow(p, 1.4)), sx = mezcla(30, 1, Math.pow(p, 5)), z = 70;
    const d = 286 * Math.cos(f / 2), cx = sx - 163 * Math.sin(g) - ad * Math.cos(g), cy = 20 + Math.sqrt(d * d - cx * cx - 81), sy = cy + 163 * Math.cos(g) - ad * Math.sin(g);
    return { cadera: [cx, cy], tronco: t, hombros: [ad, 0], brazo: { mano: [bx, sy - Math.sqrt(189.7 * 189.7 - (sx - bx) ** 2 - 64), z], codo: [-1, 0, 0.3] }, pierna: { pie: [0, 20, 36], punta: 0, fuera: 12, rodilla: [1, 0.15, 0.15] } };
  },
  equipo(k, p, J) {
    k.suelo(-210, 200, { ancho: 470 }); k.barra(J.mano.c, { medio: 215, r: 77 });
    // con el tronco inclinado, de frente o por detrás se ve la espalda en escorzo: une pecho y cadera
    if (k.vista !== 'lado' && Math.abs(J.bisagra) > 45) { const P = []; for (const [s, w] of [[-0.02, 34], [0.4, 38], [0.74, 44]]) { const e = J.espina(s); for (const l of [-w, w]) for (const n of [-24, 24]) P.push(e.p.map((x, i) => x + e.l[i] * l + e.n[i] * n)); } k.bulto(P, { color: k.C.piel, capa: -90 }); }
  },
  guia: ['mano'],
  ritmo: [2, 1, 2.5, 1],
  fases: [['Barra sobre el centro del pie', 'Espalda recta. Coge aire y aprieta el abdomen.'], ['Empuja el suelo', 'Cadera y hombros suben a la vez, barra pegada.'], ['De pie y recto', 'Suelta el aire. No te eches atrás.'], ['Baja con la cadera atrás', 'Coge aire antes. De 2 a 3 segundos.']],
  mide: ['rodilla', ['Tronco sobre el suelo', (J) => 90 - Math.abs(J.bisagra)]],
});
