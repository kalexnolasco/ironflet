Dibujo.registra('remo_polea', {
  vistas: ['lado', 'detras'],
  pose: [
    { cadera: [0, 150], tronco: 0, hombros: [8, 0], brazo: { mano: [167, 214, 18], codo: [0, -1, 0.5] }, pierna: { pie: [274, 100, 34], punta: 78 } },
    { cadera: [0, 150], tronco: 0, hombros: [-5, 0], brazo: { mano: [56, 205, 18], codo: [-1, -0.55, 0.12] }, pierna: { pie: [274, 100, 34], punta: 78 } },
  ],
  equipo(k, p, J) {
    const h = J.mano.c, lado = k.vista === 'lado', t = [h[0] + 46, h[1] - 8, 0], P = [350, 140, 0];
    k.suelo(-100, lado ? 470 : 100, { ancho: 280 });
    if (lado) { k.torre(415, -10, 345, 110 * p); k.tubo([-30, 12, 0], [380, 12, 0], 7); k.tubo([350, 12, 0], P, 6); }
    k.tabla([-58, 111, 0], [110, 111, 0], 90, 20); for (const x of [-30, 84]) k.tubo([x, 98, 0], [x, 12, 0], 7);
    if (lado) for (const z of [-34, 34]) { k.tubo([310, 12, z], [300, 92, z], 5); k.tabla([293, 64, z], [313, 160, z], 56, 12); }
    if (lado) { k.cable([t, P]); k.polea(P); }
    for (const L of ['c', 'l']) { const m = J.mano[L], o = { color: k.C.plata }; k.tubo([m[0] - 4, m[1] - 20, m[2]], [m[0] + 4, m[1] + 20, m[2]], 5, o); for (const s of [-1, 1]) k.tubo([m[0] + 4 * s, m[1] + 20 * s, m[2]], t, 3.5, o); }
  },
  guia: ['mano', 0, -40],
  ritmo: [2, 1, 2.5, 0.5],
  fases: [['Brazos estirados, tronco recto', 'Rodillas algo dobladas, hombros bajos.'], ['Tira hacia el ombligo', 'Suelta el aire. Codos pegados al cuerpo.'], ['Junta los omóplatos', 'Sin echarte atrás. 1 segundo.'], ['Vuelve despacio', 'Coge aire. De 2 a 3 segundos.']],
  mide: ['codo', 'rodilla', 'tronco'],
});
