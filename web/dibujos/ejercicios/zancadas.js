(() => {
  const PASO = 295, suave = (t) => { t = Math.max(0, Math.min(1, t)); return t * t * (3 - 2 * t); };
  // El pie de atrás se queda en su sitio: solo se levanta el talón, girando sobre la base de los dedos.
  const atras = (g, R) => { const c = Math.cos(g * R), s = Math.sin(g * R); return [50 - 50 * c + 19 * s, 2 + 50 * s + 19 * c, 34]; };
  Dibujo.registra('zancadas', {
    vistas: ['lado', 'frente'], mano: 'abierta',
    pose(p, { RAD }) {
      const paso = suave(p / 0.5), baja = suave((p - 0.4) / 0.6), talon = 24 * suave((p - 0.15) / 0.35) + 36 * baja, aire = Math.sin(Math.PI * Math.min(1, p / 0.5));
      const t = 2 + 5 * baja, h = [180 * suave(p / 0.8), 304.5 - 130.5 * suave(p)], s = Math.sin(t * RAD), c = Math.cos(t * RAD);
      return {
        cadera: h, tronco: t, cabeza: -t,
        brazo: { mano: [h[0] + s * 44 + c * 4, h[1] + c * 44 - s * 4, 56], codo: [-0.45, 0, 1] },
        piernas: {
          c: { pie: [PASO * paso, 20 + 34 * aire, 34], punta: 14 * aire, rodilla: [1, 0.1, 0.03] },
          l: { pie: atras(talon, RAD), punta: -talon, rodilla: [1, -0.4, 0.03] },
        },
      };
    },
    equipo(k) { k.suelo(-95, 390, { ancho: 300 }); k.cuenta([0, -615]); },
    guia: ['cabeza', 0, -62],
    ritmo: [2, 0.5, 1.5, 1],
    fases: [['De pie, manos en la cintura', 'Pies separados como las caderas. Espalda recta.'], ['Da un paso largo y baja', 'Coge aire. El pie de atrás no cambia de sitio.'], ['Las dos rodillas, cerca de 90°', 'La de atrás, cerca del suelo, sin tocarlo.'], ['Empuja y vuelve', 'Suelta el aire. Vuelve con el mismo pie, de un empujón.']],
    mide: ['rodilla', 'rodilla_lejos', 'tronco'],
  });
})();
