Dibujo.registra('remo_con_barra', {
  vistas: ['lado', 'arriba'],
  pose: [
    { cadera: [-85, 288], tronco: 45.4, brazo: { mano: [0, 214, 88], codo: [-1, 0.3, 0.9] }, pierna: { pie: [0, 20, 46], punta: 0, fuera: 8, rodilla: [1, 0.15, 0.12] } },
    { cadera: [-85, 288], tronco: 45.4, hombros: [-4, 0], brazo: { mano: [-16, 292, 88], codo: [-1, 0.7, 0.75] }, pierna: { pie: [0, 20, 46], punta: 0, fuera: 8, rodilla: [1, 0.15, 0.12] } },
  ],
  equipo(k, p, J) { k.suelo(-190, 190, { ancho: 430 }); k.barra(J.mano.c, { medio: 205, r: 62 }); },
  guia: ['mano'],
  ritmo: [1.5, 1, 2.5, 0.5],
  fases: [['Espalda recta, tronco a 45°', 'Coge aire. Rodillas algo dobladas y quietas.'], ['Sube la barra al abdomen', 'Suelta el aire. Codos hacia atrás.'], ['Junta los omóplatos', 'El tronco no se levanta. 1 segundo.'], ['Baja despacio', 'Coge aire. De 2 a 3 segundos.']],
  mide: ['codo', 'rodilla', ['Tronco sobre el suelo', (J) => 90 - Math.abs(J.bisagra)]],
});
