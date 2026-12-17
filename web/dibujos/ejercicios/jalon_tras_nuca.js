Dibujo.registra('jalon_tras_nuca', {
  vistas: ['lado', 'detras'],
  pose: [
    { cadera: [0, 165], tronco: 7, cabeza: 0, hombros: [0, 6], brazo: { mano: [-27, 512, 114], codo: [0.3, -1, 0.9] }, pierna: { pie: [143, 20, 36], punta: 0 } },
    { cadera: [0, 165], tronco: 7, cabeza: 0, hombros: [-2, -2], brazo: { mano: [-27, 397, 114], codo: [0, -1, 0.5] }, pierna: { pie: [143, 20, 36], punta: 0 } },
  ],
  equipo(k, p, J) {
    const h = J.mano.c, alto = 585, lado = k.vista === 'lado';
    k.suelo(-100, 320, { ancho: 330 });
    if (lado) { k.torre(262, -10, alto, 115 * p); k.tubo([300, alto + 4, 0], [h[0], alto + 4, 0], 7); } else { k.tubo([262, 4, 0], [262, alto, 0], 9, { capa: -600 }); k.tubo([262, alto + 4, -60], [262, alto + 4, 60], 7, { capa: -600 }); }
    k.cable([[h[0], alto - 8, 0], [h[0], h[1] + 4, 0]]); k.polea([h[0], alto - 8, 0]);
    k.tabla([-46, 126, 0], [62, 126, 0], 100, 20); k.tubo([10, 112, 0], [10, 4, 0], 7);
    if (lado) k.tubo([226, 208, 0], [92, 208, 0], 5);
    for (const z of [-40, 40]) k.rodillo([92, 206, z], 52, 15, { color: k.C.hierro, capa: lado ? (z > 0 ? 60 : -40) : -120 });
    k.tubo([h[0], h[1], -125], [h[0], h[1], 125], 5, { color: k.C.plata }); for (const s of [-1, 1]) k.tubo([h[0], h[1], s * 125], [h[0], h[1] - 20, s * 165], 5, { color: k.C.plata });
  },
  guia: ['mano', -34, 0],
  ritmo: [3, 0.2, 3, 0.5],
  fases: [['Desaconsejado: mejor al pecho', 'Fuerza el hombro y el cuello. Si lo haces, muy ligero.'], ['Baja la barra por detrás', 'Suelta el aire. Cabeza quieta. 3 segundos.'], ['Para a la altura de las orejas', 'No toques la cabeza ni el cuello.'], ['Deja subir despacio', 'Coge aire. 3 segundos.']],
  mide: ['codo', 'tronco'],
});
