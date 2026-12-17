Dibujo.registra('aperturas_inclinadas_con_mancuernas', {
  vistas: ['planta', 'frente'],
  pose(p, { RAD }) { // solo gira el hombro: el codo se queda doblado 25°
    const a = 1 + 87 * p, c = 25, hacia = (g) => { const s = Math.sin(a * RAD), x = 0.13 * Math.max(0, s), y = Math.cos(g * RAD), z = Math.sin(g * RAD), n = Math.hypot(x, y, z); return [Math.atan2(x, -y) / RAD, Math.asin(z / n) / RAD]; };
    return { cadera: [0, 160], tronco: -60, cabeza: -4, brazo: { sup: hacia(a), ante: hacia(a - c) }, pierna: { pie: [146, 20, 52], punta: 0, fuera: 10, rodilla: [0.3, 1, 0.1] } };
  },
  equipo(k, p, J) {
    const a = k.vista === 'planta' ? { capa: -300 } : { capa: -270 };
    k.suelo(-270, 225, { ancho: 520 });
    k.tubo([-205, 8, 0], [70, 8, 0], 7); k.tubo([-28, 110, 0], [-28, 8, 0], 7); k.tubo([-150, 165, 0], [-60, 8, 0], 5);
    k.tabla([-38, 126, 0], [-234, 239, 0], 84, 20, a); k.tabla([-12, 115, 0], [92, 126, 0], 84, 20, a);
    for (const L of ['c', 'l']) k.mancuerna(J.mano[L], [1, 0, 0], { r: 16, medio: 20 });
  },
  guia: ['mano', 0, 0],
  ritmo: [3, 0.4, 2, 0.5],
  fases: [['Palmas enfrentadas arriba', 'Codos un poco doblados y mancuernas ligeras.'], ['Abre los brazos en arco', 'Coge aire. 3 segundos, sin cambiar el codo.'], ['Para a la altura del pecho', 'Los codos no bajan del hombro.'], ['Cierra por el mismo arco', 'Suelta el aire. 2 segundos.']],
  mide: ['codo', 'brazo'],
});
