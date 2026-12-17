Dibujo.registra('press_inclinado_mancuernas', {
  vistas: ['lado', 'planta'],
  pose(p) { // la mano baja y se abre en un arco suave
    const s = Math.sin(Math.PI * p) * 10, m = (a, b) => a + (b - a) * p;
    return { cadera: [0, 160], tronco: -60, cabeza: -4, brazo: { mano: [m(-141, -97), m(430.8, 319), m(74, 142) + s], codo: [m(0.25, 0.43), m(-0.4, -0.78), m(0.9, 0.46)] }, pierna: { pie: [146, 20, 52], punta: 0, fuera: 10, rodilla: [0.3, 1, 0.1] } };
  },
  equipo(k, p, J) {
    const lado = k.vista === 'lado', a = lado ? {} : { capa: -300 };
    k.suelo(-270, 225, { ancho: 420 });
    k.tubo([-205, 8, 0], [70, 8, 0], 7); k.tubo([-28, 110, 0], [-28, 8, 0], 7); k.tubo([-150, 165, 0], [-60, 8, 0], 5);
    k.tabla([-38, 126, 0], [-234, 239, 0], 84, 20, a); k.tabla([-12, 115, 0], [92, 126, 0], 84, 20, a);
    for (const L of ['c', 'l']) k.mancuerna(J.mano[L], [0, 0, 1]);
  },
  guia: ['mano', 0, 0],
  ritmo: [3, 0.4, 1.5, 0.5],
  fases: [['Manos encima de los hombros', 'Respaldo a 30°, espalda y glúteos apoyados.'], ['Baja y abre un poco', 'Coge aire. 3 segundos, las dos a la vez.'], ['Para al lado del pecho alto', 'Codos debajo de las manos, sin bajar más.'], ['Empuja hacia arriba', 'Suelta el aire. Sin chocar las mancuernas.']],
  mide: ['codo', 'brazo'],
});
