Dibujo.registra('remo_con_mancuerna', {
  vistas: ['lado', 'arriba'], soloLado: 'c',
  pose: (p, { mezcla }) => ({
    cadera: [0, 299], tronco: 77, cabeza: 0,
    brazos: { c: { sup: [mezcla(0, -93, p), mezcla(1, 3, p)], ante: [mezcla(4, 1, p), mezcla(1, -2, p)] }, l: { mano: [162, 151, 45], codo: [-1, 0, 0.5] } },
    piernas: { c: { pie: [-6, 20, 72], punta: 0, fuera: 6, rodilla: [1, 0.1, 0.2] }, l: { pie: [-142, 152, 30], punta: 188, rodilla: [1, -1, 0] } },
  }),
  equipo(k, p, J) {
    k.suelo(-260, 250, { ancho: 300 });
    k.tabla([-212, 126, -36], [215, 126, -36], 80, 22, { capa: k.vista === 'lado' ? -90 : undefined });
    for (const x of [-172, 178]) { k.tubo([x, 112, -36], [x, 6, -36], 7, { capa: k.vista === 'lado' ? -92 : undefined }); k.tubo([x, 6, -70], [x, 6, -2], 6, { capa: k.vista === 'lado' ? -92 : undefined }); }
    k.mancuerna(J.mano.c, [1, 0, 0]);
  },
  guia: ['mano'],
  ritmo: [1.5, 1, 2.5, 0.5],
  fases: [['Brazo estirado, espalda recta', 'Mano y rodilla en el banco. El hombro no cae.'], ['Sube el codo pegado al cuerpo', 'Suelta el aire. Lleva el codo hacia la cadera.'], ['Para junto a las costillas', 'Sin girar el tronco. 1 segundo.'], ['Baja despacio', 'Coge aire. De 2 a 3 segundos.']],
  mide: ['codo', ['Rodilla del banco', 'rodilla_lejos'], ['Tronco sobre el suelo', (J) => 90 - Math.abs(J.bisagra)]],
});
