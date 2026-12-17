(() => {
  const cuerpo = { cadera: [0, 152], tronco: -60, cabeza: 0, hombros: [-14, -2], pierna: { pie: [124, 20, 56], punta: 0, fuera: 14, rodilla: [0.5, 1, 0.15] } };
  Dibujo.registra('press_inclinado_con_barra', {
    vistas: ['lado', 'planta'],
    pose: [
      { ...cuerpo, brazo: { mano: [-146, 404, 106], codo: [0.6, -0.9, 0.9] } },
      { ...cuerpo, brazo: { mano: [-98, 271, 106], codo: [0.6, -0.9, 0.9] } },
    ],
    equipo(k, p, J) {
      const lado = k.vista === 'lado';
      k.suelo(-285, 205, { ancho: 470 });
      // respaldo a 30° sobre la horizontal, asiento un poco levantado por delante
      const u = [-0.866, 0.5], n = [0.5, 0.866], q = (a, b) => [a * u[0] + b * n[0], 152 + a * u[1] + b * n[1], 0];
      k.tabla(q(8, -50), q(250, -50), 88, 22);
      k.tabla([-6, 106, 0], [72, 120, 0], 88, 22);
      k.tubo([-12, 92, 0], [-12, 8, 0], 7); k.tubo([-150, 162, 0], [-96, 10, 0], 6); k.tubo([-190, 8, 0], [50, 8, 0], 7);
      // jaula: postes con ganchos y barras de seguridad un poco por debajo del pecho
      for (const z of [-152, 152]) {
        const o = { opaco: z > 0 && lado ? 0 : 1 };
        k.tubo([-232, 0, z], [-232, 430, z], 7, o); k.tubo([-232, 368, z], [-204, 368, z], 5, { ...o, color: k.C.amarillo }); k.tubo([-204, 368, z], [-204, 384, z], 5, { ...o, color: k.C.amarillo });
        k.tubo([-232, 250, z], [-30, 250, z], 6, { ...o, color: k.C.acero }); k.tubo([-30, 250, z], [-30, 0, z], 6, o);
      }
      k.barra(J.mano.c, { medio: 215 });
    },
    guia: ['mano', 0, 0],
    ritmo: [3, 0.4, 1.5, 0.5],
    fases: [['Brazos casi rectos', 'La barra, encima de los hombros.'], ['Baja despacio', 'Coge aire. 3 segundos.'], ['Roza el pecho alto', 'Debajo de las clavículas, sin rebotar.'], ['Empuja hacia arriba', 'Suelta el aire. De 1 a 2 segundos.']],
    mide: ['codo', 'brazo'],
  });
})();
