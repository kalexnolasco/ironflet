(() => {
  const PISA = 0.36, B = 34, V = 550; // parte del ciclo con el pie apoyado, altura de la banda y lo que corre en un ciclo
  const suelo = (t) => { // apoyado: la almohadilla del pie viaja con la banda y el talón se levanta al final
    const s = Math.max(0, (t - 0.15) / (PISA - 0.15)), g = -50 * s * s * (3 - 2 * s), c = Math.cos(g * Math.PI / 180), e = Math.sin(g * Math.PI / 180);
    return [87 - V * t - 45 * c - 19 * e, B - 45 * e + 19 * c, g];
  };
  const K = [[PISA, ...suelo(PISA)], [0.5, -138, 146, -62], [0.65, -62, 133, -38], [0.79, 24, 106, -8], [0.9, 62, 74, 4], [1, 42, B + 19, 0]];
  const pend = (i, j) => (i === 0 ? [-330, 420, -120][j] : i === K.length - 1 ? [-V, -60, 0][j] : (K[i + 1][j + 1] - K[i - 1][j + 1]) / (K[i + 1][0] - K[i - 1][0]));
  const pie = (t) => {
    t = ((t % 1) + 1) % 1; if (t <= PISA) return suelo(t);
    let i = 0; while (t > K[i + 1][0]) i++; const h = K[i + 1][0] - K[i][0], s = (t - K[i][0]) / h;
    return [0, 1, 2].map((j) => K[i][j + 1] * (1 + 2 * s) * (1 - s) ** 2 + pend(i, j) * h * s * (1 - s) ** 2 + K[i + 1][j + 1] * s * s * (3 - 2 * s) + pend(i + 1, j) * h * s * s * (s - 1));
  };
  Dibujo.registra('cinta_de_correr', {
    vistas: ['lado', 'detras'],
    pose(p) {
      const w = Math.cos(2 * Math.PI * p), y = 328 - 8 * Math.cos(4 * Math.PI * (p - 0.16));
      const pierna = (t) => { const [a, b, g] = pie(t); return { pie: [a, b, 18], punta: g, rodilla: [1, 0.1, 0.05] }; }, brazo = (s) => ({ sup: [-10 + 32 * s, 9], ante: [78 + 34 * s, -10] });
      return { cadera: [0, y], tronco: 5, giro: -6 * w, cabeza: -3, piernas: { c: pierna(p), l: pierna(p + 0.5) }, brazos: { c: brazo(-w), l: brazo(w) } };
    },
    equipo(k, p, J) {
      const lado = k.vista === 'lado'; k.suelo(-310, 290, { ancho: 320 });
      k.caja([0, 17, 0], [490, 18, 190], { capa: -950 }); k.tabla([-225, B - 5, 0], [205, B - 5, 0], 130, 10, { color: k.C.acero, capa: -900 });
      if (lado) for (let i = 0; i < 4; i++) { const x = 205 - ((i * 110 + V * p) % 440); if (x > -218 && x < 198) k.tubo([x - 8, B - 5, 0], [x + 8, B - 5, 0], 2, { color: k.C.amarillo, capa: -899 }); }
      for (const z of [-92, 92]) if (!lado || z < 0) { k.tubo([215, 20, z], [190, 400, z], 8, { capa: -800 }); k.tubo([192, 318, z], [60, 318, z], 7, { capa: lado ? -800 : -700, color: k.C.acero }); }
      k.caja([195, 412, 0], [26, 74, 190], { capa: -790 }); if (lado) { k.tubo([181, 392, 0], [181, 400, 0], 5, { color: k.C.rojo, capa: -780 }); k.cable([[30, J.cadera[1] + 8, 0], [105, 340, 0], [181, 396, 0]], { color: k.C.amarillo, capa: -60 }); }
    },
    ciclo: 2.4,
    fases: [['Pisa debajo del cuerpo', 'A cámara lenta. Rodilla algo doblada y tronco alto.'], ['Brazo contrario a la pierna', 'Mira al frente y respira seguido. Pasos cortos y rápidos.']],
    mide: ['rodilla', 'rodilla_lejos', 'codo', 'tronco'],
  });
})();
