Dibujo.registra('intervalos_hiit_bicicleta_abdominal', {
  vistas: ['lado', 'planta'], mano: 'abierta',
  pose(p) { // parada, cambio de lado, parada, cambio: s = 1 con la rodilla derecha cerca, -1 con la izquierda
    const c = (x) => Math.cos(Math.PI * x), s = p < 0.25 ? 1 : p < 0.5 ? c((p - 0.25) * 4) : p < 0.75 ? -1 : -c((p - 0.75) * 4);
    const pierna = (m) => ({ muslo: [115 + 80 * m, 0], espinilla: [107 - 7 * m, 0], punta: 55 + 5 * m });
    const q = { cadera: [0, 52], tronco: -94, curva: 34, giro: -27 * s, cabeza: 2, piernas: { c: pierna((1 + s) / 2), l: pierna((1 - s) / 2) } };
    const { v } = Dibujo, J = Dibujo.cuerpo(q), C = J.cabeza, b = (z) => ({ mano: v.s(C.p, v.s(v.k(C.n, -16), v.s(v.k(C.u, -4), v.k(C.l, 40 * z)))), absoluta: true, codo: (() => { const d = v.s(v.s(v.k(J.marco.u, 0.2 + 0.35 * s * z), v.k(J.marco.n, 0.25 - 0.35 * s * z)), v.k(J.marco.l, z)); return [d[0], d[1], d[2] * z]; })() });
    return { ...q, brazos: { c: b(1), l: b(-1) } };
  },
  equipo(k) { k.suelo(-320, 330, { ancho: 360 }); k.tabla([-305, 5, 0], [160, 5, 0], 230, 9, { color: k.C.acero, capa: -900 }); },
  ciclo: 5.6,
  fases: [['Hombro izquierdo a rodilla derecha', 'Suelta el aire al girar. Para 1 segundo.'], ['Cambia despacio', 'Coge aire al pasar por el centro. La espalda baja no se despega.'], ['Hombro derecho a rodilla izquierda', 'Suelta el aire al girar. Codos abiertos, sin tirar del cuello.'], ['Vuelve a cambiar', 'Coge aire. Lento: de 2 a 3 segundos por lado.']],
  mide: ['rodilla', 'rodilla_lejos', ['Giro del tronco', (J) => Math.atan2(Math.abs(J.marco.l[0] * J.pelvis.n[0] + J.marco.l[1] * J.pelvis.n[1]), J.marco.l[2]) * 180 / Math.PI]],
});
