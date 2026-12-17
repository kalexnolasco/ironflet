Dibujo.registra('dominadas', {
  vistas: ['detras', 'lado'],
  pose: [
    { cadera: [-4, 341], tronco: 0, cabeza: 0, brazo: { mano: [14, 690, 102], codo: [0.4, -0.3, 1] }, pierna: { muslo: [8, 1], espinilla: [-18, 1], punta: -50 } },
    { cadera: [-24, 494], tronco: -8, cabeza: 6, hombros: [-3, -3], brazo: { mano: [14, 690, 102], codo: [-0.1, -1, 0.5] }, pierna: { muslo: [8, 1], espinilla: [-18, 1], punta: -50 } },
  ],
  equipo(k, p, J) {
    k.suelo(-120, 120, { ancho: 420 }); k.tubo([14, 690, -170], [14, 690, 170], 6, { color: k.C.plata });
    for (const z of [-170, 170]) if (k.vista !== 'lado' || z < 0) { k.tubo([14, 4, z], [14, 715, z], 8); if (k.vista === 'lado') k.tubo([-70, 8, z], [98, 8, z], 8); }
  },
  guia: ['cadera', 82, 0],
  ritmo: [1.5, 0.3, 3, 0.6],
  fases: [['Cuelga con los brazos rectos', 'Hombros lejos de las orejas, abdomen firme.'], ['Sube sin balancearte', 'Suelta el aire. Codos hacia el suelo.'], ['Barbilla a la altura de la barra', 'Sin estirar el cuello.'], ['Baja despacio', 'Coge aire. 3 segundos.']],
  mide: ['codo', 'rodilla'],
});
