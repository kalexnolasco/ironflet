Dibujo.registra('peso_muerto_rumano', {
  vistas: ['lado', 'detras'],
  // la cadera va atrás, los brazos cuelgan estirados y la barra baja pegada a las piernas
  pose: (p, { mezcla, RAD }) => {
    const t = mezcla(0, 60.5, p), g = t * RAD, f = mezcla(7, 18, p) * RAD, d = 286 * Math.cos(f / 2), cx = mezcla(2, -76, p), cy = 20 + Math.sqrt(d * d - cx * cx - 9), ad = mezcla(0, 15, p), z = 74;
    const S = [cx + 163 * Math.sin(g) + ad * Math.cos(g), cy + 163 * Math.cos(g) - ad * Math.sin(g)], bx = mezcla(32, 13, p) - 11 * Math.sin(Math.PI * p);
    return { cadera: [cx, cy], tronco: t, hombros: [ad, 0], brazo: { mano: [bx, S[1] - Math.sqrt(189.7 * 189.7 - (S[0] - bx) ** 2 - 144), z], codo: [-1, 0, 0.3] }, pierna: { pie: [0, 20, 30], punta: 0, rodilla: [1, 0.1, 0.02] } };
  },
  equipo(k, p, J) {
    k.suelo(-210, 200, { ancho: 470 }); k.barra(J.mano.c, { medio: 205, r: 62 });
    // con el tronco inclinado, de frente o por detrás se ve la espalda en escorzo: une pecho y cadera
    if (k.vista !== 'lado' && Math.abs(J.bisagra) > 45) { const P = []; for (const [s, w] of [[-0.02, 34], [0.4, 38], [0.74, 44]]) { const e = J.espina(s); for (const l of [-w, w]) for (const n of [-24, 24]) P.push(e.p.map((x, i) => x + e.l[i] * l + e.n[i] * n)); } k.bulto(P, { color: k.C.piel, capa: -30 }); }
  },
  guia: ['mano'],
  ritmo: [3, 0.3, 2, 0.6],
  fases: [['De pie, barra en los muslos', 'Coge aire. Abdomen firme, hombros atrás.'], ['Lleva la cadera atrás', 'La barra baja rozando las piernas. 3 segundos.'], ['Para a la altura de las rodillas', 'Espalda recta, tirantez detrás del muslo.'], ['Sube empujando la cadera', 'Suelta el aire. 2 segundos.']],
  mide: ['cadera', 'rodilla', ['Tronco sobre el suelo', (J) => 90 - Math.abs(J.bisagra)]],
});
