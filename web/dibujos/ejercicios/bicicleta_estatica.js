(() => {
  const R = 57, O = [0, 92], pedal = (p, L) => { const t = 2 * Math.PI * p + (L === 'c' ? Math.PI : 0); return [O[0] + R * Math.sin(t), O[1] + R * Math.cos(t)]; }; // por arriba va hacia delante
  Dibujo.registra('bicicleta_estatica', {
    vistas: ['lado', 'frente'],
    pose(p) {
      const pierna = (L) => { const q = pedal(p, L); return { pie: [q[0] - 45, q[1] + 26, 30], punta: 0, rodilla: [1, 0.4, 0] }; };
      return { cadera: [-108, 331], tronco: 25, cabeza: -18, brazo: { mano: [117, 373, 70], codo: [-0.2, -1, 0.5] }, piernas: { c: pierna('c'), l: pierna('l') } };
    },
    equipo(k, p) {
      const lado = k.vista === 'lado', z0 = { capa: -2 }; k.suelo(-230, 250, { ancho: 300 });
      for (const x of lado ? [-160, 190] : [-160]) k.tubo([x, 10, -80], [x, 10, 80], 9, { capa: -500 });
      if (lado) {
        k.tubo([-160, 12, 0], [190, 12, 0], 8, { capa: -400 }); k.tubo([150, 12, 0], [150, 100, 0], 8, { capa: -400 }); k.disco([150, 110, 0], [0, 0, 1], 80, 24, { color: k.C.acero, capa: -120 }); k.disco([150, 110, 0], [0, 0, 1], 52, 26, { color: k.C.amarillo, capa: -119 }); k.disco([150, 110, 0], [0, 0, 1], 10, 28, { capa: -118 });
        k.tubo([0, 92, 0], [150, 110, 0], 12, { capa: -110 }); k.tubo([-20, 14, 0], [0, 92, 0], 10, { capa: -110 }); k.tubo([0, 92, 0], [-85, 277, 0], 10, { capa: -110 }); k.tubo([0, 92, 0], [82, 330, 0], 10, { capa: -110 });
        k.tubo([-85, 277, 0], [-91, 303, 0], 6, { color: k.C.plata, capa: -109 });
        k.tubo([82, 330, 0], [117, 373, 0], 6, { capa: -108 }); k.tabla([96, 396, 0], [136, 428, 0], 60, 14, { capa: -107 }); k.tubo([100, 360, 0], [112, 398, 0], 4, { capa: -108 });
      } else { k.tubo([117, 373, 0], [117, 290, 0], 6, { capa: 100 }); k.tubo([O[0], O[1], -14], [O[0], O[1], 14], 13, { capa: 20 }); k.tubo([0, 92, 0], [0, 14, 0], 10, { capa: -90 }); }
      k.bulto([[-143, 311, -32], [-143, 311, 32], [-147, 295, -30], [-147, 295, 30], [-45, 309, -9], [-45, 309, 9], [-51, 297, -8], [-51, 297, 8]], { capa: -100, ancho: 5 });
      k.tubo([117, 373, -84], [117, 373, 84], 6, { color: k.C.tinta, capa: lado ? -20 : 120 });
      for (const L of ['l', 'c']) { const z = L === 'c' ? 1 : -1, q = pedal(p, L); k.tubo([O[0], O[1], 12 * z], [q[0], q[1], 12 * z], 6, { color: k.C.plata, capa: lado ? 12 * z - 10 : 10 }); k.caja([q[0], q[1], 30 * z], [44, 11, 34], { color: k.C.hierro, capa: lado ? 30 * z - 5 : 25 }); }
      if (lado) k.disco([O[0], O[1], 14], [0, 0, 1], 14, 6, { color: k.C.acero, capa: 4 });
    },
    ciclo: 2.4,
    fases: [['Pedal abajo: rodilla algo doblada', 'A cámara lenta. Respira seguido, espalda recta.'], ['Pedalea redondo', 'Rodillas al frente y pelvis quieta en el sillín.']],
    mide: ['rodilla', 'rodilla_lejos', 'tronco', 'codo'],
  });
})();
