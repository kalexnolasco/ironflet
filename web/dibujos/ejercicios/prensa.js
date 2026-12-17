(() => {
  // Prensa a 45°: la plataforma solo se desliza por los raíles (D). CAD es la cadera, que no se mueve.
  const R = Math.PI / 180, CAD = [0, 108], D = [Math.SQRT1_2, Math.SQRT1_2], W = [-Math.SQRT1_2, Math.SQRT1_2], ALTO = 40, TRONCO = -67, PLACA = 125;
  const N = [Math.sin(PLACA * R), -Math.cos(PLACA * R)], F = [Math.cos(PLACA * R), Math.sin(PLACA * R)];
  const pie = (p) => { const s = 281.5 - 84 * p; return [CAD[0] + D[0] * s + W[0] * ALTO, CAD[1] + D[1] * s + W[1] * ALTO]; };
  Dibujo.registra('prensa', {
    vistas: ['lado', 'frente'],
    pose(p) {
      const t = pie(p);
      return { cadera: CAD, tronco: TRONCO, cabeza: 0, brazo: { mano: [14, 92, 84], codo: [-0.2, -1, 0.5] }, pierna: { pie: [t[0], t[1], 38], punta: PLACA, fuera: -12, rodilla: [-1, 1, 0.12] } };
    },
    equipo(k, p, J) {
      const lado = k.vista === 'lado', t = J.tobillo.c, u = J.marco.u, n = J.marco.n;
      const en = (s, w) => [CAD[0] + D[0] * s + W[0] * w, CAD[1] + D[1] * s + W[1] * w], z3 = (q, z) => [q[0], q[1], z];
      const at = (a, b) => [CAD[0] + u[0] * a + n[0] * b, CAD[1] + u[1] * a + n[1] * b, 0];
      k.suelo(-285, 390, { ancho: 400 });
      const fondo = { capa: -500 };
      // respaldo, asiento y bastidor
      k.tabla(at(6, -50), at(268, -50), 112, 20, lado ? {} : fondo); k.tabla(at(206, -37), at(262, -37), 70, 12, lado ? {} : fondo); k.tabla([4, 56, 0], [62, 76, 0], 112, 18, lado ? {} : fondo);
      k.tubo([-250, 8, 0], [345, 8, 0], 7, fondo); k.tubo(at(190, -62), [at(190, -62)[0], 8, 0], 7, fondo); k.tubo([10, 46, 0], [10, 8, 0], 7, fondo);
      // raíles y su apoyo
      const a = en(-18, -78), b = en(425, -78);
      for (const z of [-104, 104]) { k.tubo(z3(a, z), z3(b, z), 6, { color: k.C.acero, capa: lado ? (z > 0 ? -70 : -300) : -450 }); k.tubo(z3(b, z), [b[0], 8, z], 6, fondo); }
      // carro: plataforma, brazo hasta el raíl y discos
      const c = [t[0] + N[0] * 28, t[1] + N[1] * 28], g = (m, q = 0) => [c[0] + F[0] * m + N[0] * q, c[1] + F[1] * m + N[1] * q, 0];
      k.tabla(g(-92), g(108), 190, 16, lado ? { color: k.C.acero, capa: -60 } : { color: k.C.plata, cristal: true, capa: 800 });
      const s = 281.5 - 84 * p; // el carro va montado en el raíl
      if (lado) { k.tubo(z3(en(s + 8, -66), 104), z3(en(s + 100, -66), 104), 9, { capa: -61 }); k.tubo(g(70, 6), z3(en(s + 92, -66), 0), 6, { capa: -62 }); k.tubo(g(-84, 6), z3(en(s + 30, -66), 0), 6, { capa: -62 }); k.disco(g(-12, 62), [0, 0, 1], 54, 22, { capa: -50 }); k.disco(g(-12, 62), [0, 0, 1], 9, 30, { color: k.C.plata, capa: -49 }); }
      else for (const z of [-142, 142]) k.disco([g(-12, 62)[0], g(-12, 62)[1], z], [0, 0, 1], 54, 24, { capa: -400 });
      for (const L of ['c', 'l']) { const h = J.mano[L]; k.tubo([h[0] - 10, h[1] - 24, h[2]], [h[0] + 10, h[1] + 24, h[2]], 5, { color: k.C.tinta }); k.tubo([h[0] - 10, h[1] - 24, h[2]], [10, 50, h[2] * 0.6], 5, lado ? { capa: L === 'c' ? 50 : -90 } : fondo); }
    },
    guia: ['tobillo', -118, -40],
    ritmo: [2.5, 0.5, 1.5, 0.5],
    fases: [['Piernas casi estiradas', 'Espalda y cabeza apoyadas. No bloquees la rodilla.'], ['Deja bajar la plataforma', 'Coge aire. De 2 a 3 segundos.'], ['Rodillas a 90°', 'Talones en la plataforma y la cadera sin despegarse.'], ['Empuja con todo el pie', 'Suelta el aire. Rodillas hacia la punta del pie.']],
    mide: ['rodilla', 'cadera'],
  });
})();
