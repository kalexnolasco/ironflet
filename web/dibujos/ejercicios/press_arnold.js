(() => {
  const giro = (p) => 180 * (1 - Math.pow(1 - p, 1.6)); // palma: 0 = hacia la cara, 180 = al frente; repartido por todo el recorrido
  Dibujo.registra('press_arnold', {
    vistas: ['frente', 'lado'],
    pose(p) {
      const S = [-20, 327, 62], s = p * p * (3 - 2 * p);
      const a = [S[0] + 82, S[1] + 31, 68], c = [S[0] + 46, S[1] + 102, 138], b = [S[0] + 8, S[1] + 197, 55]; // delante del hombro, abierto, arriba
      const H = a.map((x, i) => (1 - p) * (1 - p) * x + 2 * p * (1 - p) * (2 * c[i] - (a[i] + b[i]) / 2) + p * p * b[i]);
      const t = Math.min(1, p / 0.45), codo = [0.81 + (0.48 - 0.81) * t, -0.58 + 0.32 * t, 0.06 + 0.78 * t];
      return { cadera: [0, 165], tronco: -7, cabeza: 5, hombros: [0, 8 * s], brazo: { mano: H, codo }, pierna: { pie: [143, 20, 36], punta: 0, fuera: 6 } };
    },
    equipo(k, p, J, v) {
      k.suelo(-150, 235, { ancho: 400 });
      k.tabla([-48, 152, 0], [-72, 345, 0], 96, 20); k.tabla([-46, 126, 0], [80, 126, 0], 88, 20);
      k.tubo([10, 112, 0], [10, 12, 0], 8); k.tubo([-90, 8, 0], [70, 8, 0], 7); k.tubo([-68, 250, 0], [-84, 20, 0], 6, { color: k.C.acero, capa: -80 });
      for (const x of [-90, 70]) k.tubo([x, 8, -55], [x, 8, 55], 7);
      if (k.vista === 'frente') for (const L of ['c', 'l']) { // deltoides delantero y lateral: de frente se ven enteros
        const S = J.hombro[L], a = k.pr(S), b = k.pr(J.codo[L]), d = [b[0] - a[0], b[1] - a[1]], n = Math.hypot(...d) || 1, w = [-d[1] / n, d[0] / n];
        const P = (t, r) => `${(a[0] + d[0] * t + w[0] * r).toFixed(1)} ${(a[1] + d[1] * t + w[1] * r).toFixed(1)}`;
        if (n > 45) k.pon((S[0] + J.codo[L][0]) / 2 + 7.5, `<path d="M${P(-0.12, 0)} C${P(-0.12, 12)} ${P(0, 18)} ${P(0.14, 16)} C${P(0.3, 14)} ${P(0.42, 8)} ${P(0.5, 0)} C${P(0.42, -8)} ${P(0.3, -14)} ${P(0.14, -16)} C${P(0, -18)} ${P(-0.12, -12)} ${P(-0.12, 0)} Z" fill="${k.C.rojo}" stroke="${k.C.tinta}" stroke-width="1.6"/>`);
      }
      const g = giro(p) * Math.PI / 180;
      for (const L of ['c', 'l']) {
        const z = L === 'c' ? 1 : -1, h = J.mano[L]; k.mancuerna(h, [Math.sin(g), 0, z * Math.cos(g)]);
        const palma = [-Math.cos(g), 0, -z * Math.sin(g)], q = k.pr(palma), n = Math.hypot(q[0], q[1]); // flecha: hacia dónde mira la palma
        if (n > 0.25 && (L === 'c' || k.vista !== 'lado')) { const o = k.pr(h), P = (a, b) => `${(o[0] + q[0] * a - q[1] / n * b).toFixed(1)} ${(o[1] + q[1] * a + q[0] / n * b).toFixed(1)}`, d = `M${P(20, 0)} L${P(50, 0)} M${P(40, -9)} L${P(50, 0)} L${P(40, 9)}`; k.pon(950, `<path d="${d}" fill="none" stroke="${k.C.tinta}" stroke-width="9"/><path d="${d}" fill="none" stroke="${k.C.amarillo}" stroke-width="5"/>`); }
      }
    },
    guia: ['mano'],
    ritmo: [2, 0.5, 3, 0.4],
    fases: [['Palmas hacia la cara', 'Codos por delante. La flecha marca hacia dónde mira la palma.'], ['Sube, abre los codos y gira', 'Suelta el aire. Gira las palmas poco a poco.'], ['Arriba, palmas al frente', 'Brazos casi rectos, sin forzar más el giro.'], ['Baja por el mismo camino', 'Coge aire. 3 segundos, girando hacia ti.']],
    mide: ['codo', ['Palma girada', (J, p) => giro(p)]],
  });
})();
