(() => {
  // La barra va apoyada en la espalda alta (no en el cuello) y baja en vertical sobre el centro del pie; la cadera se calcula desde ella.
  const ALTO = 158, ATRAS = 43, LADO = 106;
  const ejes = (t) => { const g = t * Math.PI / 180; return { u: [Math.sin(g), Math.cos(g)], n: [Math.cos(g), -Math.sin(g)] }; };
  const barra = (h, t) => { const { u, n } = ejes(t); return [h[0] + u[0] * ALTO - n[0] * ATRAS, h[1] + u[1] * ALTO - n[1] * ATRAS]; };
  Dibujo.registra('sentadilla', {
    vistas: ['lado', 'frente'],
    pose(p) {
      const t = 3 + 37 * Math.pow(p, 0.7), y = 302.6 - 155.6 * p, x = -8 + 8 * p - barra([0, 0], t)[0], b = barra([x, y], t), { u, n } = ejes(t);
      return {
        cadera: [x, y], tronco: t, cabeza: -3 - 13 * p,
        brazo: { mano: [b[0], b[1], LADO], codo: [-u[0] - n[0] * 0.25, -u[1] - n[1] * 0.25, 0.35] },
        pierna: { pie: [0, 20, 56], punta: 0, fuera: 10, rodilla: [1, 0.1, 0.3] },
      };
    },
    equipo(k, p, J) {
      k.suelo(-200, 200, { ancho: 480 });
      const b = J.mano.c, frente = k.vista === 'frente', o = { capa: -600 };
      // jaula: de lado solo el lateral de detrás, para no tapar a la persona
      for (const z of frente ? [-146, 146] : [-146]) {
        for (const x of [-125, 125]) k.caja([x, 235, z], [14, 470, 14], o);
        k.caja([0, 470, z], [264, 14, 14], o); k.caja([0, 278, z], [264, 12, 18], { color: k.C.amarillo, capa: -590 });
      }
      if (frente) k.caja([-125, 470, 0], [14, 14, 306], o);
      k.barra([b[0], b[1], 0], { medio: 225, r: 72, capa: frente ? -40 : undefined });
    },
    guia: ['mano', -78, 0],
    ritmo: [2.5, 0.5, 1.5, 0.8],
    fases: [['De pie, barra en la espalda alta', 'Nunca en el cuello. Coge aire y pon firme el abdomen.'], ['Baja cadera y rodillas a la vez', 'De 2 a 3 segundos. Las rodillas siguen a los pies.'], ['Muslos paralelos al suelo', 'Talones apoyados y espalda recta, sin rebotar.'], ['Empuja con todo el pie', 'Suelta el aire. Pecho y cadera suben a la vez.']],
    mide: ['rodilla', 'cadera', 'tronco'],
  });
})();
