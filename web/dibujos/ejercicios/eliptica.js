(() => { // máquina de verdad: la barra del pedal va de la manivela de atrás a la palanca del brazo, que gira en su eje
  const C = [-232, 98], R = 80, LB = 330, EJE = [123, 312], LP = 266, F = 0.35;
  const barra = (p, L) => {
    const f = -2 * Math.PI * p + (L === 'c' ? 0 : Math.PI), B = [C[0] + R * Math.cos(f), C[1] + R * Math.sin(f)];
    const dx = EJE[0] - B[0], dy = EJE[1] - B[1], d = Math.hypot(dx, dy), a = (d * d + LB * LB - LP * LP) / (2 * d), h = Math.sqrt(Math.max(0, LB * LB - a * a));
    const A = [B[0] + (dx * a + dy * h) / d, B[1] + (dy * a - dx * h) / d], g = Math.atan2(EJE[0] - A[0], EJE[1] - A[1]); // g: lo que se inclina la palanca
    const H = [EJE[0] + 128 * Math.sin(g + 0.235), EJE[1] + 128 * Math.cos(g + 0.235)];
    return { B, A, H, P: [A[0] + (B[0] - A[0]) * F, A[1] + (B[1] - A[1]) * F] };
  };
  Dibujo.registra('eliptica', {
    vistas: ['lado', 'detras'],
    pose(p) {
      const pierna = (L) => { const b = barra(p, L); return { pie: [b.P[0] - 18, b.P[1] + 29, 32], punta: 0, rodilla: [1, 0.1, 0.05] }; }, brazo = (L) => { const b = barra(p, L); return { mano: [b.H[0], b.H[1], 74], codo: [-0.5, -1, 0.35] }; };
      return { cadera: [14, 344], tronco: 5, giro: -7 * Math.cos(2 * Math.PI * p), cabeza: -3, piernas: { c: pierna('c'), l: pierna('l') }, brazos: { c: brazo('c'), l: brazo('l') } };
    },
    equipo(k, p) {
      const lado = k.vista === 'lado'; k.suelo(-350, 260, { ancho: 320 });
      k.tubo([-320, 10, 0], [190, 10, 0], 9, { capa: -500 }); if (lado) for (const x of [-315, 185]) k.tubo([x, 10, -70], [x, 10, 70], 9, { capa: -499 });
      k.tubo([150, 12, 0], [120, 400, 0], 10, { capa: lado ? -300 : -400 }); k.tubo([EJE[0], EJE[1], -62], [EJE[0], EJE[1], 62], 8, { capa: lado ? -299 : -390 });
      k.tabla([104, 418, 0], [136, 458, 0], 90, 16, { capa: lado ? -298 : -380 });
      if (lado) { k.tubo([120, 372, 0], [84, 392, 0], 6, { color: k.C.tinta, capa: -297 }); k.tubo([C[0], 12, 0], [C[0], C[1], 0], 10, { capa: -300 }); k.disco([C[0], C[1], 0], [0, 0, 1], 92, 20, { color: k.C.acero, capa: -290 }); k.disco([C[0], C[1], 0], [0, 0, 1], 58, 22, { color: k.C.amarillo, capa: -289 }); }
      for (const L of ['l', 'c']) {
        const z = L === 'c' ? 1 : -1, b = barra(p, L), q = (a, w) => [a[0], a[1], w * z], cz = lado ? (z > 0 ? 0 : -120) : null, o = (n, c) => ({ color: c, ...(lado ? { capa: cz + n } : { capa: -200 + n }) });
        if (lado) k.tubo([C[0], C[1], 14 * z], q(b.B, 14), 7, o(1, k.C.plata)); k.tubo(q(b.B, 32), q(b.A, 32), 7, o(2)); k.tubo(q(b.A, 32), q(b.A, 62), 6, o(2));
        k.tubo(q(b.A, 62), q(EJE, 62), 7, o(3, k.C.acero)); k.tubo(q(EJE, 62), q(b.H, 74), 7, o(3, k.C.acero)); const u = [(b.H[0] - EJE[0]) / 128, (b.H[1] - EJE[1]) / 128];
        k.tubo(q([b.H[0] - u[0] * 26, b.H[1] - u[1] * 26], 74), q([b.H[0] + u[0] * 26, b.H[1] + u[1] * 26], 74), 7, o(5, k.C.tinta));
        k.caja([b.P[0] + 2, b.P[1] + 4, 32 * z], [104, 10, 44], lado ? { capa: cz + 6 } : { capa: -100 });
      }
    },
    ciclo: 2.4,
    fases: [['Un pie delante, el otro detrás', 'A cámara lenta. Pies enteros en los pedales; respira seguido.'], ['Empuja y tira con los brazos', 'Brazo contrario a la pierna, tronco alto y rodillas sueltas.']],
    mide: ['rodilla', 'rodilla_lejos', 'codo', 'codo_lejos'],
  });
})();
