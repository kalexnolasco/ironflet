(() => {
  // Tumbado boca abajo: la cadera y el muslo no se mueven; la espinilla y el rodillo giran en el eje de la rodilla.
  const Y = 185, MUSLO = -84, q = (g) => ({ cadera: [0, Y], tronco: 94, cabeza: -2, brazo: { mano: [236, 100, 80], codo: [-0.6, -1, 0.3] }, pierna: { muslo: [MUSLO, 0], espinilla: [MUSLO - g, 0] } });
  Dibujo.registra('curl_femoral', {
    vistas: ['lado', 'planta'],
    pose: [q(8), q(100)],
    equipo(k, p, J) {
      const lado = k.vista === 'lado', e = J.eje.ec, K = J.rodilla.c, en = (a, f, z) => [K[0] + e.t[0] * a + e.F[0] * f, K[1] + e.t[1] * a + e.F[1] * f, z];
      k.suelo(-330, 375, { ancho: 320 });
      if (lado) k.torre(330, -60, 300, 55 * p, { capa: -400 });
      const o = lado ? {} : { capa: -300 };
      k.tubo([-120, 8, 0], [lado ? 320 : 240, 8, 0], 7, o); k.tubo([-70, 118, 0], [-70, 8, 0], 7, o); k.tubo([150, 118, 0], [150, 8, 0], 7, o); k.tubo([-135, 122, 0], [200, 122, 0], 6, o);
      k.tabla([6, Y - 51, 0], [262, Y - 69, 0], 104, 18, o); k.tabla([6, Y - 49, 0], [-114, Y - 50, 0], 104, 18, o);
      // eje, palanca y rodillo sobre el tercio bajo de la pantorrilla
      for (const z of lado ? [-52] : [-64, 64]) { k.tubo([-135, 122, z], [K[0], K[1], z], 6, { capa: lado ? -56 : -200 }); k.tubo([K[0], K[1], z], en(108, -28, z), 6, { color: k.C.acero, capa: lado ? -55 : undefined }); }
      k.rodillo(en(108, -28, 0), 128, 15, lado ? { capa: 50 } : {});
      if (lado) k.disco([K[0], K[1], 50], [0, 0, 1], 9, 8, { color: k.C.amarillo, capa: 60 }); else for (const z of [-64, 64]) k.disco([K[0], K[1], z], [0, 0, 1], 12, 12, { color: k.C.amarillo, capa: 190 });
      for (const L of ['c', 'l']) { const h = J.mano[L], s = Math.sign(h[2]); k.tubo([h[0], h[1], h[2] - 20], [h[0], h[1], h[2] + 20], 6, { color: k.C.tinta }); k.tubo([h[0], h[1], h[2] - s * 20], [200, 116, s * 30], 5, lado ? { capa: -40 } : { capa: -290 }); }
    },
    guia: ['tobillo', 0, 0],
    ritmo: [1.5, 1, 2.5, 0.5],
    fases: [['Boca abajo, piernas casi rectas', 'Rodillas fuera del banco, a la altura del eje.'], ['Lleva los talones a los glúteos', 'Suelta el aire. De 1 a 2 segundos, sin tirón.'], ['Algo más de 90°', 'Aprieta 1 segundo. La cadera no se levanta.'], ['Baja despacio', 'Coge aire. De 2 a 3 segundos, sin bloquear.']],
    mide: ['rodilla', 'cadera'],
  });
})();
