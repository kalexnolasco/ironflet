(() => {
  // La rodilla coincide con el eje de la palanca: muslo quieto, la espinilla y el rodillo giran juntos.
  const Y = 205, EJE = [143, Y];
  Dibujo.registra('extensiones_de_cuadriceps', {
    vistas: ['lado', 'arriba'],
    pose: [
      { cadera: [0, Y], tronco: -5, brazo: { mano: [18, 190, 88], codo: [-1, -0.2, 0.5] }, pierna: { muslo: [90, 0], espinilla: [0, 0] } },
      { cadera: [0, Y], tronco: -5, brazo: { mano: [18, 190, 88], codo: [-1, -0.2, 0.5] }, pierna: { muslo: [90, 0], espinilla: [82, 0] } },
    ],
    equipo(k, p, J) {
      const lado = k.vista === 'lado', e = J.eje.ec, K = J.rodilla.c, en = (a, f, z) => [K[0] + e.t[0] * a + e.F[0] * f, K[1] + e.t[1] * a + e.F[1] * f, z];
      k.suelo(-190, 310, { ancho: 330 });
      if (lado) { k.torre(-128, -10, 420, 62 * p); k.tubo([-128, 8, 0], [143, 8, 0], 7); k.tubo([30, 160, 0], [30, 8, 0], 7); k.tubo([30, 150, -50], [EJE[0], EJE[1] - 4, -50], 6); }
      k.tabla([-49, 186, 0], [-67, 400, 0], 120, 20); k.tabla([-46, Y - 38, 0], [112, Y - 34, 0], 112, 18);
      // palanca y rodillo, en la parte baja de la espinilla
      for (const z of lado ? [-52] : [-64, 64]) k.tubo([EJE[0], EJE[1], z], en(112, 28, z), 6, { color: k.C.acero, capa: lado ? -55 : undefined });
      k.rodillo(en(112, 28, 0), 128, 15, lado ? { capa: 50 } : {});
      if (lado) k.disco([EJE[0], EJE[1], 50], [0, 0, 1], 9, 8, { color: k.C.amarillo, capa: 60 }); else for (const z of [-64, 64]) k.disco([EJE[0], EJE[1], z], [0, 0, 1], 12, 12, { color: k.C.amarillo, capa: 300 });
      for (const L of ['c', 'l']) { const h = J.mano[L], z = Math.sign(h[2]); k.tubo([h[0] - 24, h[1], h[2]], [h[0] + 24, h[1], h[2]], 5, { color: k.C.tinta }); k.tubo([h[0] + 24, h[1], h[2]], [h[0] + 24, 166, z * 56], 5, lado ? { capa: L === 'c' ? 48 : -60 } : {}); }
    },
    guia: ['tobillo', 0, 0],
    ritmo: [1.5, 1, 2.5, 0.5],
    fases: [['Rodillas a 90°, en el eje', 'Espalda pegada. Rodillo encima del tobillo.'], ['Estira las dos rodillas', 'Suelta el aire. De 1 a 2 segundos, sin patada.'], ['Para casi recto', 'Aprieta el muslo 1 segundo, sin bloquear.'], ['Baja frenando el peso', 'Coge aire. De 2 a 3 segundos.']],
    mide: ['rodilla', 'cadera'],
  });
})();
