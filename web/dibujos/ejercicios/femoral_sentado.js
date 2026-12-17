(() => {
  // La rodilla coincide con el eje; la almohadilla sujeta los muslos por arriba, sin tocar la rótula.
  const Y = 205, EJE = [143, Y], q = (g) => ({ cadera: [0, Y], tronco: -5, brazo: { mano: [104, 266, 50], codo: [-0.3, -1, 0.6] }, pierna: { muslo: [90, 0], espinilla: [90 - g, 0] } });
  Dibujo.registra('femoral_sentado', {
    vistas: ['lado', 'frente'],
    pose: [q(8), q(95)],
    equipo(k, p, J) {
      const lado = k.vista === 'lado', e = J.eje.ec, K = J.rodilla.c, en = (a, f, z) => [K[0] + e.t[0] * a + e.F[0] * f, K[1] + e.t[1] * a + e.F[1] * f, z];
      k.suelo(-190, 310, { ancho: 330 });
      if (lado) { k.torre(-128, -10, 420, 62 * p); k.tubo([-128, 8, 0], [60, 8, 0], 7); }
      k.tubo([20, 160, 0], [20, 8, 0], 7); if (lado) k.tubo([20, 150, -56], [EJE[0], EJE[1] - 4, -56], 6, { capa: -70 });
      k.tabla([-49, 186, 0], [-67, 400, 0], 120, 20); k.tabla([-46, Y - 38, 0], [104, Y - 34, 0], 112, 18);
      // palanca con el rodillo detrás del tercio bajo de la pantorrilla
      for (const z of lado ? [-52] : [-70, 70]) k.tubo([EJE[0], EJE[1], z], en(108, -29, z), 6, { color: k.C.acero, capa: lado ? -55 : undefined });
      k.rodillo(en(108, -29, 0), 128, 15, lado ? { capa: -30 } : {});
      if (lado) k.disco([EJE[0], EJE[1], 50], [0, 0, 1], 9, 8, { color: k.C.amarillo, capa: 60 }); else for (const z of [-70, 70]) k.disco([EJE[0], EJE[1], z], [0, 0, 1], 12, 12, { color: k.C.amarillo });
      // almohadilla de los muslos y agarres
      k.tubo([98, 246, -62], [150, 208, -62], 6, { capa: -58 }); if (!lado) k.tubo([98, 246, 62], [150, 208, 62], 6);
      k.rodillo([98, 243, 0], 124, 15, { capa: lado ? 52 : 110 });
      for (const L of ['c', 'l']) { const h = J.mano[L]; k.tubo([98, 250, h[2]], [106, 288, h[2]], 5, { color: k.C.tinta, capa: lado ? (L === 'c' ? 54 : -50) : 108 }); }
    },
    guia: ['tobillo', 0, 0],
    ritmo: [1.5, 1, 2.5, 0.5],
    fases: [['Piernas casi rectas', 'Rodilla en el eje, muslos bien sujetos.'], ['Dobla las rodillas', 'Suelta el aire. El rodillo va abajo y atrás.'], ['Un poco más de 90°', 'Aprieta 1 segundo. Espalda y glúteos pegados.'], ['Vuelve frenando el peso', 'Coge aire. De 2 a 3 segundos, sin golpe.']],
    mide: ['rodilla', 'cadera'],
  });
})();
