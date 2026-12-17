(() => {
  const PASO = 300, suave = (t) => { t = Math.max(0, Math.min(1, t)); return t * t * (3 - 2 * t); };
  // El pie de atrás gira sobre la parte delantera de la planta, que no se mueve del sitio.
  const atras = (g, RAD) => { const c = Math.cos(g * RAD), s = Math.sin(g * RAD); return [55 - 55 * c + 19 * s, 1 + 55 * s + 19 * c, 34]; };
  // La barra descansa en la parte alta de la espalda, por debajo del cuello.
  const barra = (c, g) => [c[0] + 163 * Math.sin(g) - 43 * Math.cos(g), c[1] + 163 * Math.cos(g) + 43 * Math.sin(g)];
  Dibujo.registra('zancadas_con_barra', {
    vistas: ['lado', 'frente'],
    pose(p, { RAD }) {
      const paso = suave(p / 0.5), baja = suave((p - 0.4) / 0.6), talon = 22 * suave((p - 0.15) / 0.35) + 28 * baja;
      const aire = Math.sin(Math.PI * Math.min(1, p / 0.5));
      const cadera = [125 * suave(p / 0.55) + 62 * baja, 303 - 52 * suave(p / 0.5) - 78 * baja], tronco = 3 + 5 * baja, b = barra(cadera, tronco * RAD);
      return {
        cadera, tronco, cabeza: -3 - 4 * baja, brazo: { mano: [b[0], b[1], 118], codo: [-0.5, -1, 0.4] },
        piernas: {
          c: { pie: [PASO * paso, 20 + 34 * aire, 34], punta: 14 * aire, fuera: 4, rodilla: [1, 0.1, 0.06] },
          l: { pie: atras(talon, RAD), punta: -talon, fuera: 4, rodilla: [1, -0.4, 0.06] },
        },
      };
    },
    equipo(k, p, J) {
      k.suelo(-95, 395, { ancho: 470 });
      k.barra(J.mano.c, { medio: 215, r: 62, capa: k.vista === 'frente' ? J.cadera[0] - 40 : undefined });
    },
    guia: ['cadera', -80, 0],
    ritmo: [2, 0.5, 1.5, 1],
    fases: [['De pie, pies paralelos', 'La barra en la espalda alta, no en el cuello.'], ['Paso largo y baja', 'Coge aire. Apoya el talón y baja recto.'], ['Rodilla cerca del suelo', 'Sin tocarlo. El pie de delante, plano.'], ['Empuja y vuelve', 'Suelta el aire. El mismo pie vuelve.']],
    mide: ['rodilla', 'rodilla_lejos', 'tronco'],
  });
})();
