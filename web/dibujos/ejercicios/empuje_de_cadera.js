(() => {
  // La espalda gira sobre el borde del banco (C): el punto de apoyo no resbala. Grados del tronco bajo la horizontal: 47 abajo, 0 arriba.
  const C = [-119, 131], PIE = [143, 20, 40];
  const cadera = (g) => { const s = Math.sin(g), c = Math.cos(g); return [C[0] + 38 * s + 119 * c, C[1] + 38 * c - 119 * s]; };
  // La barra va en el pliegue de la cadera, entre el tronco y el muslo, sin hundirse en ninguno.
  const barra = (g) => {
    const h = cadera(g), d = [PIE[0] - h[0], PIE[1] - h[1]], n = Math.hypot(d[0], d[1]), a = Math.sqrt(143 * 143 - n * n / 4);
    const muslo = Math.atan2(d[1] / 2 + (a * d[0]) / n, d[0] / 2 - (a * d[1]) / n), tronco = Math.PI - g, m = (muslo + tronco) / 2, r = 46 / Math.sin((tronco - muslo) / 2);
    return [h[0] + r * Math.cos(m), h[1] + r * Math.sin(m)];
  };
  Dibujo.registra('empuje_de_cadera', {
    vistas: ['lado', 'frente'],
    pose(p, { RAD }) {
      const g = 47 * (1 - p), b = barra(g * RAD);
      return { cadera: cadera(g * RAD), tronco: -90 + g, cabeza: 14 + 18 * p, brazo: { mano: [b[0], b[1], 96], codo: [-0.4, -0.5, 1] }, pierna: { pie: PIE, punta: 0, fuera: 10, rodilla: [0.3, 1, 0.12] } };
    },
    equipo(k, p, J) {
      k.suelo(-270, 235, { ancho: 470 });
      const o = { capa: -300 };
      k.tabla([-222, 119, 0], [-121, 119, 0], 330, 22, o);
      for (const z of [-120, 120]) { k.tubo([-171, 106, z], [-171, 12, z], 6, o); k.tubo([-212, 8, z], [-130, 8, z], 6, o); }
      const b = J.mano.c, c = [b[0], b[1], 0];
      k.rodillo(c, 110, 13, { color: k.C.acero, capa: 45 });
      k.barra(c, { medio: 215, r: 75, capa: k.vista === 'frente' ? undefined : 44 });
    },
    guia: ['mano', 0, 0],
    ritmo: [1.5, 1, 2.5, 0.5],
    fases: [['Cadera abajo, sin sentarte', 'Espalda en el borde del banco. Coge aire.'], ['Empuja con los talones', 'Suelta el aire y sube la cadera.'], ['Cuerpo recto como una mesa', 'Aprieta el glúteo. Costillas abajo.'], ['Baja despacio', 'Coge aire. De 2 a 3 segundos.']],
    mide: ['rodilla', 'cadera'],
  });
})();
