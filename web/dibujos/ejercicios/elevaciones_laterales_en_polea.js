(() => {
  // El brazo sube en un plano 25° por delante del cuerpo, con el codo siempre igual de doblado (18°).
  const PLANO = 25, CODO = 18, POLEA = [30, 34, -176];
  Dibujo.registra('elevaciones_laterales_en_polea', {
    vistas: ['frente', 'arriba'], soloLado: 'c',
    pose(p, { RAD }) {
      const t = (3 + 82 * p) * RAD, a = PLANO * RAD, c = CODO * RAD, ang = (d) => [Math.atan2(d[0], -d[1]) / RAD, Math.asin(d[2]) / RAD];
      const s = [Math.sin(t) * Math.sin(a), -Math.cos(t), Math.sin(t) * Math.cos(a)], m = [Math.cos(a), 0, -Math.sin(a)];
      return {
        cadera: [0, 303], tronco: 2, pierna: { pie: [4, 20, 40], punta: 0, fuera: 10 },
        brazos: { c: { sup: ang(s), ante: ang(s.map((x, i) => x * Math.cos(c) + m[i] * Math.sin(c))) }, l: { mano: [16, 405, 180], codo: [-0.4, -1, 0.3] } },
      };
    },
    equipo(k, p, J) {
      const h = J.mano.c, largo = (q) => Math.hypot(q[0] - POLEA[0], q[1] - POLEA[1], q[2] - POLEA[2]);
      k.suelo(-120, 140, { ancho: 560 });
      const sube = Math.max(0, largo(h) - 328);
      for (const z of [-186, -262]) k.caja([0, 250, z], [20, 500, 12]);
      k.caja([0, 504, -224], [26, 14, 96]); k.pila(0, -224, sube * 0.5, { n: 6, m: 1, fondo: 58 });
      k.cable([[0, 170 + sube * 0.5, -224], [0, 498, -224]]);
      k.tubo([0, POLEA[1], -186], POLEA, 5);
      k.polea(POLEA, { eje: [1, 0, 0] });
      k.cable([POLEA, h], { capa: 70, grosor: 4 });
      k.tubo([h[0], h[1], h[2]], [h[0] + 1, h[1], h[2]], 6);
    },
    guia: ['mano'],
    ritmo: [2, 0.5, 3, 0.5],
    fases: [['Mano delante del muslo', 'El cable cruza por delante del cuerpo.'], ['Sube hacia fuera', 'Suelta el aire. Guía con el codo.'], ['Para a la altura del hombro', 'Sin encoger el cuello ni ladearte.'], ['Baja despacio', 'Coge aire. 3 segundos.']],
    mide: ['brazo', 'codo'],
  });
})();
