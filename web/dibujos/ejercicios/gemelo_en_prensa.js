(() => {
  // Solo gira el tobillo: la cadera y la flexión de la rodilla son fijas, y la base de los dedos viaja con la plataforma por el raíl de 45°.
  const R = Math.PI / 180, CAD = [0, 108], D = [Math.SQRT1_2, Math.SQRT1_2], W = [-Math.SQRT1_2, Math.SQRT1_2], TRONCO = -67, PLACA = 125;
  const N = [Math.sin(PLACA * R), -Math.cos(PLACA * R)], F = [Math.cos(PLACA * R), Math.sin(PLACA * R)];
  const LARGO = 286 * Math.cos(4 * R), A = 46, B = 19, RADIO = Math.hypot(A, B), DEDOS = [146.5, 370.5], VIAJE = 29; // pierna, base de los dedos, recorrido
  const base = (p) => [DEDOS[0] + D[0] * VIAJE * p, DEDOS[1] + D[1] * VIAJE * p];
  const pie = (p) => { // tobillo: a LARGO de la cadera y a RADIO de la base de los dedos
    const b = base(p), d = [b[0] - CAD[0], b[1] - CAD[1]], n = Math.hypot(d[0], d[1]), a = (LARGO * LARGO - RADIO * RADIO + n * n) / (2 * n), h = Math.sqrt(Math.max(0, LARGO * LARGO - a * a));
    const t = [CAD[0] + (d[0] * a + d[1] * h) / n, CAD[1] + (d[1] * a - d[0] * h) / n];
    return { t, punta: Math.atan2(b[1] - t[1], b[0] - t[0]) / R + Math.atan2(B, A) / R };
  };
  Dibujo.registra('gemelo_en_prensa', {
    vistas: ['lado', 'frente'],
    pose(p) {
      const q = pie(p);
      return { cadera: CAD, tronco: TRONCO, cabeza: 0, brazo: { mano: [14, 92, 84], codo: [-0.2, -1, 0.5] }, pierna: { pie: [q.t[0], q.t[1], 30], punta: q.punta, rodilla: [-1, 1, 0] } };
    },
    equipo(k, p, J) {
      const lado = k.vista === 'lado', u = J.marco.u, n = J.marco.n;
      const en = (s, w) => [CAD[0] + D[0] * s + W[0] * w, CAD[1] + D[1] * s + W[1] * w], z3 = (q, z) => [q[0], q[1], z];
      const at = (a, b) => [CAD[0] + u[0] * a + n[0] * b, CAD[1] + u[1] * a + n[1] * b, 0];
      k.suelo(-285, 390, { ancho: 400 });
      const fondo = { capa: -500 };
      k.tabla(at(6, -50), at(268, -50), 112, 20, lado ? {} : fondo); k.tabla(at(206, -37), at(262, -37), 70, 12, lado ? {} : fondo); k.tabla([4, 56, 0], [62, 76, 0], 112, 18, lado ? {} : fondo);
      k.tubo([-250, 8, 0], [345, 8, 0], 7, fondo); k.tubo(at(190, -62), [at(190, -62)[0], 8, 0], 7, fondo); k.tubo([10, 46, 0], [10, 8, 0], 7, fondo);
      const a = en(-18, -78), b = en(425, -78);
      for (const z of [-104, 104]) { k.tubo(z3(a, z), z3(b, z), 6, { color: k.C.acero, capa: lado ? (z > 0 ? -70 : -300) : -450 }); k.tubo(z3(b, z), [b[0], 8, z], 6, fondo); }
      // la base de los dedos pisa el borde de abajo de la plataforma
      const q = base(p), c = [q[0] + N[0] * 9, q[1] + N[1] * 9], g = (m, r = 0) => [c[0] + F[0] * m + N[0] * r, c[1] + F[1] * m + N[1] * r, 0];
      k.tabla(g(-9), g(150), 190, 16, lado ? { color: k.C.acero, capa: -60 } : { color: k.C.plata, cristal: true, capa: 800 });
      const s = 289 + VIAJE * p; // el carro va montado en el raíl
      if (lado) { k.tubo(z3(en(s + 15, -66), 104), z3(en(s + 100, -66), 104), 9, { capa: -61 }); k.tubo(g(110, 6), z3(en(s + 92, -66), 0), 6, { capa: -62 }); k.tubo(g(44, 8), z3(en(s + 46, -66), 0), 6, { capa: -62 }); k.disco(g(10, 72), [0, 0, 1], 44, 22, { capa: -50 }); k.disco(g(10, 72), [0, 0, 1], 9, 30, { color: k.C.plata, capa: -49 }); }
      for (const L of ['c', 'l']) { const h = J.mano[L]; k.tubo([h[0] - 10, h[1] - 24, h[2]], [h[0] + 10, h[1] + 24, h[2]], 5, { color: k.C.tinta }); k.tubo([h[0] - 10, h[1] - 24, h[2]], [10, 50, h[2] * 0.6], 5, lado ? { capa: L === 'c' ? 50 : -90 } : fondo); }
    },
    guia: ['punta', -62, -30],
    ritmo: [1.5, 1, 2.5, 1],
    fases: [['Puntas hacia ti, talones fuera', 'Nota un estiramiento suave. Para 1 segundo, sin rebotar.'], ['Empuja con la base de los dedos', 'Suelta el aire. Solo se mueve el tobillo.'], ['Tobillos estirados', 'Aguanta 1 segundo. Rodillas casi rectas, sin bloquear.'], ['Vuelve despacio', 'Coge aire. De 2 a 3 segundos.']],
    mide: [['Tobillo (0° = recto)', (J) => { const f = J.eje.pc, t = J.eje.ec.t; return 90 - Math.acos(f[0] * t[0] + f[1] * t[1] + f[2] * t[2]) / R; }], 'rodilla'],
  });
})();
