Dibujo.registra('curl_alterno_con_mancuernas', {
  vistas: ['lado', 'frente'],
  // 12 s: sube el derecho (2 s), pausa (1 s), baja (3 s) y lo mismo con el izquierdo
  pose(p) {
    const s = (x) => (1 - Math.cos(Math.PI * x)) / 2, sube = (t) => (t <= 0 || t >= 6 ? 0 : t < 2 ? s(t / 2) : t < 3 ? 1 : 1 - s((t - 3) / 3));
    const brazo = (q) => ({ sup: [0, 8], ante: [8 + 117 * q, 12 - 8 * q] });
    return { cadera: [0, 163], tronco: -30, cabeza: -4, brazos: { c: brazo(sube(p * 12)), l: brazo(sube(p * 12 - 6)) }, pierna: { muslo: [90, 9], espinilla: [0, 0], punta: 0, fuera: 9 } };
  },
  equipo(k, p, J, v) {
    k.suelo(-190, 220, { ancho: 330 });
    const e = (s, n) => { const q = J.espina(s); return v.s(q.p, v.k(q.n, n)); }, lado = k.vista === 'lado';
    k.tabla(e(0.02, -47), e(1.62, -47), 84, 20, { capa: lado ? -20 : -150 }); // respaldo a 60°
    k.tabla([-22, 121, 0], [92, 121, 0], 84, 20, { capa: lado ? -20 : 20 });
    if (lado) { k.tubo([50, 108, 0], [50, 8, 0], 7, { capa: -30 }); k.tubo([-25, 108, 0], [-95, 8, 0], 7, { capa: -30 }); k.tubo([-62, 60, 0], e(0.75, -62), 5, { capa: -31 }); k.tubo([-125, 8, 0], [75, 8, 0], 6, { capa: -29 }); }
    else k.tubo([50, 108, 0], [50, 8, 0], 7, { capa: 10 });
    // la palma mira al cuerpo abajo y gira poco a poco hasta mirar al hombro (giro completo con el codo a 90°)
    for (const [L, z] of [['c', 1], ['l', -1]]) { const t = J.eje['a' + L].t, g = Math.min(1, Math.max(0, (J['codoG' + L] - 10) / 80)) * Math.PI / 2; k.mancuerna(J.mano[L], v.s(v.k([-t[1], t[0], 0], Math.cos(g)), [0, 0, z * Math.sin(g)]), { r: 20, medio: 17 }); }
    if (lado) { // recorrido de la mano (dibujado aquí: la guía del motor sale quebrada en un ciclo con pausas)
      const E = J.codo.c, w = (a, r) => k.pr([E[0] + r * Math.sin(a * Math.PI / 180), E[1] - r * Math.cos(a * Math.PI / 180), 0]).map((x) => x.toFixed(1)).join(' ');
      k.pon(2000, `<g fill="none" stroke="${k.C.amarillo}"><path d="M${w(8, 89)} A89 89 0 0 0 ${w(125, 89)}" stroke-width="3.5" stroke-dasharray="1 9"/><path d="M${w(8, 80)} L${w(8, 98)} M${w(125, 80)} L${w(125, 98)}" stroke-width="4.5"/></g>`);
    }
  },
  ciclo: 12,
  fases: [
    ['Sube el brazo derecho', 'Suelta el aire y gira la palma hacia arriba.'],
    ['Sube el brazo derecho', 'Suelta el aire y gira la palma hacia arriba.'],
    ['Para bajo el hombro', 'Palma hacia el hombro. Aguanta 1 segundo.'],
    ['Baja despacio el derecho', 'Coge aire. 3 segundos; el otro brazo espera.'],
    ['Baja despacio el derecho', 'Coge aire. 3 segundos; el otro brazo espera.'],
    ['Baja despacio el derecho', 'Coge aire. 3 segundos; el otro brazo espera.'],
    ['Sube el brazo izquierdo', 'Suelta el aire y gira la palma hacia arriba.'],
    ['Sube el brazo izquierdo', 'Suelta el aire y gira la palma hacia arriba.'],
    ['Para bajo el hombro', 'Palma hacia el hombro. Aguanta 1 segundo.'],
    ['Baja despacio el izquierdo', 'Coge aire. 3 segundos; el otro brazo espera.'],
    ['Baja despacio el izquierdo', 'Coge aire. 3 segundos; el otro brazo espera.'],
    ['Baja despacio el izquierdo', 'Coge aire. 3 segundos; el otro brazo espera.'],
  ],
  mide: [['Codo derecho', 'codo'], ['Codo izquierdo', 'codo_lejos']],
});
