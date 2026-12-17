/* Motor de los dibujos animados de IronFlet. Sin dependencias: sirve en el navegador y en node.
   Un cuerpo en 3D (x = hacia delante, y = hacia arriba, z = hacia quien mira de lado) que se dibuja en SVG desde varias
   vistas. 100 unidades = 30 cm; el suelo es y = 0. Cada ejercicio es una ficha corta: ver LEEME.md. */
(function (G) {
  'use strict';
  const RAD = Math.PI / 180;
  const C = { tinta: '#0b0f0c', piel: '#f4f0e6', lejos: '#cfc8b6', rojo: '#d63a2f', naranja: '#f0974a', negro: '#141815', amarillo: '#f7c948',
    hierro: '#2b322d', acero: '#5d645e', plata: '#d3d7d0', raya: '#b9b09b', fondo: '#0b6a37', madera: '#8a5a2b' };
  const MED = { brazo: 100, ante: 90, tronco: 165, muslo: 143, espinilla: 143, hombro: 62, cadera: 27, tobillo: 20 };

  // --- vectores ---
  const v = {
    s: (a, b) => [a[0] + b[0], a[1] + b[1], a[2] + b[2]], r: (a, b) => [a[0] - b[0], a[1] - b[1], a[2] - b[2]],
    k: (a, k) => [a[0] * k, a[1] * k, a[2] * k], p: (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2],
    x: (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]],
    l: (a) => Math.hypot(a[0], a[1], a[2]), u: (a) => { const n = Math.hypot(a[0], a[1], a[2]) || 1; return [a[0] / n, a[1] / n, a[2] / n]; },
    m: (a, b, t) => [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t],
  };
  const perp = (a, t) => v.r(a, v.k(t, v.p(a, t)));
  const gira = (a, eje, g) => { const c = Math.cos(g * RAD), s = Math.sin(g * RAD); return v.s(v.s(v.k(a, c), v.k(v.x(eje, a), s)), v.k(eje, v.p(eje, a) * (1 - c))); };
  // lleva el vector a con el giro más corto que pasa de «de» a «a2»
  const lleva = (a, de, a2) => { const e = v.x(de, a2), s = v.l(e), c = v.p(de, a2); if (s < 1e-5) return a; return gira(a, v.k(e, 1 / s), Math.atan2(s, c) / RAD); };
  // dirección: g grados desde abajo hacia delante (90 = al frente, 180 = arriba, -90 = atrás); ab = cuánto se abre hacia fuera
  const dir = (g, ab = 0) => [Math.sin(g * RAD) * Math.cos(ab * RAD), -Math.cos(g * RAD) * Math.cos(ab * RAD), Math.sin(ab * RAD)];
  const angulo = (a, b) => Math.acos(Math.max(-1, Math.min(1, v.p(v.u(a), v.u(b))))) / RAD;
  const mezcla = (a, b, t) => {
    if (typeof a === 'number' && typeof b === 'number') return a + (b - a) * t;
    if (Array.isArray(a)) return a.map((y, i) => mezcla(y, b[i], t));
    if (a && typeof a === 'object') { const o = {}; for (const k of Object.keys(a)) o[k] = k in (b || {}) ? mezcla(a[k], b[k], t) : a[k]; return o; }
    return a;
  };

  // --- cuerpo ---
  function dos(P, K, A, B, polo) { // articulación intermedia: de P a K con huesos A y B, doblada hacia «polo»
    let d = v.r(K, P), n = v.l(d); const tope = (A + B) * 0.9995, min = Math.abs(A - B) * 1.02 + 1;
    const pedido = n; n = Math.max(min, Math.min(tope, n)); const u = v.u(d);
    const a = (A * A - B * B + n * n) / (2 * n), h = Math.sqrt(Math.max(0, A * A - a * a));
    let w = perp(polo, u); w = v.l(w) < 1e-3 ? perp([0.3, -1, 0.2], u) : w; w = v.u(w);
    return { medio: v.s(P, v.s(v.k(u, a), v.k(w, h))), fin: v.s(P, v.k(u, n)), falta: Math.abs(pedido - n) };
  }
  function cuerpo(q) {
    const J = { falta: 0 };
    const t0 = q.tronco || 0, cur = q.curva || 0, giro = q.giro || 0, inc = q.inclina || 0, rueda = q.rueda || 0;
    const marco = (f) => { // f: 0 en la pelvis, 1 en los hombros
      const g = (t0 + cur * f) * RAD; let u = [Math.sin(g), Math.cos(g), 0], n = [Math.cos(g), -Math.sin(g), 0], l = [0, 0, 1];
      const rr = rueda + giro * f; if (rr) { n = gira(n, u, rr); l = gira(l, u, rr); }
      if (inc) { u = gira(u, n, inc * f); l = gira(l, n, inc * f); }
      return { u, n, l };
    };
    const cad = [q.cadera[0], q.cadera[1], q.cadera[2] || 0], N = 12, col = [cad];
    const f = (s) => Math.max(0, Math.min(1, (s - 0.08) / 0.8));
    for (let i = 0; i < N; i++) col.push(v.s(col[i], v.k(marco(f((i + 0.5) / N)).u, MED.tronco / N)));
    J.espina = (s) => { const m = marco(f(s)); if (s <= 0) return { p: v.s(cad, v.k(m.u, s * MED.tronco)), ...m }; if (s >= 1) return { p: v.s(col[N], v.k(m.u, (s - 1) * MED.tronco)), ...m }; const i = Math.min(N - 1, Math.floor(s * N)); return { p: v.m(col[i], col[i + 1], s * N - i), ...m }; };
    const pe = J.espina(0), hb = J.espina(1), eh = q.hombros || [0, 0];
    J.cadera = cad; J.pecho = v.s(J.espina(0.78).p, v.k(J.espina(0.78).n, 38)); J.alto = hb.p; J.marco = hb; J.pelvis = pe;
    const cg = (q.cabeza || 0); let hu = gira(hb.u, v.k(hb.l, -1), cg), hn = gira(hb.n, v.k(hb.l, -1), cg);
    if (q.giraCabeza) hn = gira(hn, hu, q.giraCabeza);
    J.cabeza = { p: v.s(v.s(hb.p, v.k(hb.u, 24)), v.k(hu, 46)), base: v.s(hb.p, v.k(hb.u, 2)), u: hu, n: hn, l: v.x(hn, hu) };
    J.hombro = {}; J.codo = {}; J.mano = {}; J.cad = {}; J.rodilla = {}; J.tobillo = {}; J.punta = {}; J.eje = {};
    for (const L of ['c', 'l']) {
      const z = L === 'c' ? 1 : -1, sep = (a) => [a[0], a[1], a[2] * z];
      const B = (q.brazos && q.brazos[L]) || q.brazo || { sup: [5, 6], ante: [12, 4] }, hh = (B.hombros || eh);
      const S = v.s(v.s(hb.p, v.k(hb.l, z * MED.hombro)), v.s(v.k(hb.n, hh[0]), v.k(hb.u, hh[1] - 2)));
      let E, H, w;
      if (B.mano) { const r = dos(S, B.absoluta ? B.mano : sep(B.mano), MED.brazo, MED.ante, sep(B.codo || [-0.3, -1, 0.6])); E = r.medio; H = r.fin; J.falta = Math.max(J.falta, r.falta); w = sep(B.codo || [-0.3, -1, 0.6]); }
      else { E = v.s(S, v.k(sep(dir(...B.sup)), MED.brazo)); H = v.s(E, v.k(sep(dir(...B.ante)), MED.ante)); }
      const ts = v.u(v.r(E, S)), ta = v.u(v.r(H, E));
      let F0 = lleva(hb.n, v.k(hb.u, -1), ts); F0 = v.u(perp(F0, ts));
      const dobla = perp(ta, ts); let F = v.s(v.k(dobla, 1), v.k(F0, w ? 0.02 : 0.12)); if (w && v.l(dobla) < 0.05) F = v.k(perp(w, ts), -1); F = v.u(perp(F, ts));
      J.hombro[L] = S; J.codo[L] = E; J.mano[L] = H;
      J.eje['b' + L] = { t: ts, F, L: v.k(v.x(ts, F), z) }; const Fa = v.u(perp(lleva(F, ts, ta), ta)); J.eje['a' + L] = { t: ta, F: Fa, L: v.k(v.x(ta, Fa), z) };
      J['codoG' + L] = angulo(ts, ta); J['brazoG' + L] = angulo(ts, v.k(hb.u, -1));
      const P = (q.piernas && q.piernas[L]) || q.pierna || { muslo: [0, 2], espinilla: [0, 2] };
      const K0 = v.s(cad, v.k(pe.l, z * MED.cadera)); let K, T;
      if (P.pie) { const r = dos(K0, P.absoluta ? P.pie : sep(P.pie), MED.muslo, MED.espinilla, sep(P.rodilla || [1, 0.15, 0.1])); K = r.medio; T = r.fin; J.falta = Math.max(J.falta, r.falta); }
      else { K = v.s(K0, v.k(sep(dir(...P.muslo)), MED.muslo)); T = v.s(K, v.k(sep(dir(...P.espinilla)), MED.espinilla)); }
      const tm = v.u(v.r(K, K0)), te = v.u(v.r(T, K)); let Fm = v.u(perp(lleva(pe.n, v.k(pe.u, -1), tm), tm)); const dr = perp(te, tm);
      if (v.l(dr) > 0.06) Fm = v.u(perp(v.s(v.k(dr, -1), v.k(Fm, 0.08)), tm));
      const Fe = v.u(perp(lleva(Fm, tm, te), te));
      J.cad[L] = K0; J.rodilla[L] = K; J.tobillo[L] = T;
      J.eje['m' + L] = { t: tm, F: Fm, L: v.k(v.x(tm, Fm), z) }; J.eje['e' + L] = { t: te, F: Fe, L: v.k(v.x(te, Fe), z) };
      J['rodillaG' + L] = angulo(tm, te); J['caderaG' + L] = angulo(tm, v.k(pe.u, -1));
      // pie: grados de la punta respecto a la horizontal (0 = plano, negativo = de puntillas); «suelto» = a 90° de la espinilla
      const pa = P.punta; const fd = pa == null ? v.u(v.s(Fe, v.k(te, 0.15))) : sep([Math.cos(pa * RAD) * Math.cos((P.fuera || 0) * RAD), Math.sin(pa * RAD), Math.cos(pa * RAD) * Math.sin((P.fuera || 0) * RAD)]);
      J.eje['p' + L] = fd; J.punta[L] = v.s(T, v.k(fd, 60));
    }
    J.troncoG = Math.abs(t0 + cur); J.bisagra = t0; return J;
  }

  // --- vistas: [eje horizontal, eje vertical, hacia quien mira] ---
  const VISTAS = { lado: [[1, 0, 0], [0, 1, 0], [0, 0, 1]], frente: [[0, 0, -1], [0, 1, 0], [1, 0, 0]], detras: [[0, 0, 1], [0, 1, 0], [-1, 0, 0]],
    arriba: [[0, 0, 1], [1, 0, 0], [0, 1, 0]], planta: [[1, 0, 0], [0, 0, -1], [0, 1, 0]] };
  const NOMBRE = { lado: 'Visto de lado', frente: 'Visto de frente', detras: 'Visto desde atrás', arriba: 'Visto desde arriba', planta: 'Visto desde arriba' };
  const f1 = (n) => (Math.abs(n) < 0.05 ? '0' : n.toFixed(1));
  const xy = (p) => f1(p[0]) + ' ' + f1(p[1]);
  function suave(P, cerrado = true) { // curva que pasa por los puntos
    const n = P.length, g = (i) => (cerrado ? P[(i + n) % n] : P[Math.max(0, Math.min(n - 1, i))]); let s = 'M' + xy(P[0]);
    for (let i = 0; i < (cerrado ? n : n - 1); i++) { const a = g(i - 1), b = g(i), c = g(i + 1), d = g(i + 2); s += ' C' + xy([b[0] + (c[0] - a[0]) / 6, b[1] + (c[1] - a[1]) / 6]) + ' ' + xy([c[0] - (d[0] - b[0]) / 6, c[1] - (d[1] - b[1]) / 6]) + ' ' + xy(c); }
    return s + (cerrado ? ' Z' : '');
  }
  function casco(P) { // contorno convexo
    const Q = P.slice().sort((a, b) => a[0] - b[0] || a[1] - b[1]), o = (a, b, c) => (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0]), h = [];
    for (const k of [1, -1]) { const R = k > 0 ? Q : Q.slice().reverse(), m = h.length; for (const p of R) { while (h.length >= m + 2 && o(h[h.length - 2], h[h.length - 1], p) <= 0) h.pop(); h.push(p); } h.pop(); }
    return h;
  }

  // --- músculos: nombres de «vista» en ejercicios.json ---
  const EN_HUESO = { // [hueso, grados alrededor (0 delante, 90 fuera, 180 detrás), medio ancho, desde, hasta]
    'Hombro delantero': [['b', 12, 40, -0.14, 0.42]], 'Hombro lateral': [['b', 88, 52, -0.16, 0.46]], 'Hombro trasero': [['b', 162, 40, -0.14, 0.4]],
    'Hombro (entero)': [['b', 10, 36, -0.14, 0.42], ['b', 88, 46, -0.16, 0.46], ['b', 168, 36, -0.14, 0.4]],
    'Bíceps': [['b', 8, 68, 0.3, 0.95]], 'Tríceps': [['b', 174, 70, 0.28, 0.94]], 'Braquial y braquiorradial': [['b', 84, 20, 0.66, 1.02], ['a', 48, 34, -0.04, 0.55]], 'Antebrazo': [['a', 0, 70, 0.04, 0.72]],
    'Cuádriceps': [['m', 8, 66, 0.2, 0.95]], 'Femoral (isquiotibiales)': [['m', 180, 56, 0.16, 0.95]], 'Aductores': [['m', -90, 40, 0.06, 0.72]], 'Glúteo': [['m', 172, 62, -0.16, 0.16]],
    'Flexores de la cadera': [['m', 4, 40, -0.06, 0.2]], 'Gemelo': [['e', 180, 64, 0.04, 0.52]], 'Sóleo': [['e', 180, 78, 0.5, 0.82]],
  };
  const LADO = { // en el tronco visto de lado: [altura 0 cadera – 1 hombros, hacia delante]
    'Pecho alto': [[1.06, 2], [1.0, 24], [0.89, 37], [0.84, 30], [0.87, 4]], 'Pecho (entero o medio y bajo)': [[1.05, 4], [0.99, 26], [0.85, 39], [0.71, 35], [0.66, 8], [0.82, -2]],
    'Dorsal': [[0.92, -12], [0.88, -35], [0.66, -33], [0.42, -26], [0.46, -10], [0.72, 0]], 'Trapecio y romboides': [[1.12, -18], [0.98, -37], [0.74, -36], [0.74, -22], [0.96, -14]],
    'Lumbares': [[0.44, -27], [0.26, -31], [0.08, -37], [0.08, -20], [0.42, -13]], 'Abdomen frontal': [[0.66, 33], [0.42, 30], [0.1, 32], [0.1, 15], [0.42, 13], [0.64, 16]],
    'Oblicuos': [[0.62, 8], [0.44, 12], [0.14, 14], [0.12, -14], [0.4, -12], [0.56, -6]], 'Abdomen profundo': [[0.46, 29], [0.16, 31], [0.14, -18], [0.44, -18]],
    'Serrato y manguito': [[0.84, -8], [0.7, 8], [0.58, 6], [0.62, -12], [0.78, -22]], 'Glúteo': [[0.14, -36], [0.0, -45], [-0.14, -36], [-0.14, -10], [0.08, -8]], 'Flexores de la cadera': [[0.14, 31], [-0.04, 31], [-0.06, 10], [0.12, 12]],
  };
  const FRENTE = { // visto de frente, medio cuerpo: [altura, hacia fuera]
    'Pecho alto': [[1.0, 5], [1.02, 40], [0.95, 57], [0.87, 44], [0.85, 5]], 'Pecho (entero o medio y bajo)': [[0.99, 4], [1.0, 38], [0.9, 57], [0.73, 49], [0.66, 24], [0.7, 4]],
    'Abdomen frontal': [[0.63, 3], [0.62, 20], [0.36, 18], [0.08, 13], [0.06, 3]], 'Oblicuos': [[0.6, 25], [0.55, 43], [0.38, 35], [0.14, 41], [0.12, 22], [0.38, 21]],
    'Abdomen profundo': [[0.42, 2], [0.42, 35], [0.16, 40], [0.12, 2]], 'Serrato y manguito': [[0.74, 50], [0.6, 45], [0.56, 33], [0.66, 34]], 'Flexores de la cadera': [[0.12, 14], [0.12, 38], [-0.06, 36], [-0.1, 18]],
    'Trapecio y romboides': [[1.15, 12], [1.06, 34], [1.0, 46], [1.02, 16]],
  };
  const DETRAS = {
    'Dorsal': [[0.88, 52], [0.64, 47], [0.42, 26], [0.34, 5], [0.58, 5], [0.76, 26]], 'Trapecio y romboides': [[1.14, 4], [1.05, 40], [0.94, 36], [0.8, 20], [0.58, 3]], 'Lumbares': [[0.36, 3], [0.36, 17], [0.14, 21], [0.08, 4]],
    'Glúteo': [[0.08, 4], [0.1, 32], [-0.02, 45], [-0.16, 34], [-0.16, 5]], 'Oblicuos': [[0.5, 30], [0.48, 41], [0.36, 36], [0.14, 42], [0.18, 26]], 'Serrato y manguito': [[0.96, 30], [0.92, 52], [0.8, 44], [0.82, 26]],
  };
  const EJE = { // desde arriba, a lo largo de la espalda: [hacia delante, hacia fuera]
    'Pecho alto': [[32, 4], [37, 34], [28, 60], [14, 62], [16, 4]], 'Pecho (entero o medio y bajo)': [[32, 4], [37, 34], [28, 60], [10, 64], [14, 4]], 'Trapecio y romboides': [[-34, 3], [-32, 36], [-16, 40], [-14, 3]],
    'Dorsal': [[-34, 22], [-26, 58], [-10, 60], [-20, 22]], 'Abdomen frontal': [[34, 3], [34, 18], [22, 18], [22, 3]],
  };
  const CONTORNO = {
    lado: [[1.1, -22], [1.07, 8], [0.98, 29], [0.84, 40], [0.68, 36], [0.5, 31], [0.3, 30], [0.08, 33], [-0.1, 28], [-0.16, -20], [-0.04, -42], [0.1, -39], [0.28, -31], [0.44, -27], [0.64, -33], [0.84, -39], [1.0, -36]],
    medio: [[1.1, 13], [1.06, 34], [1.02, 52], [0.93, 60], [0.78, 54], [0.6, 45], [0.4, 36], [0.24, 38], [0.08, 45], [-0.08, 46], [-0.16, 34]],
    eje: [[33, 0], [37, 34], [27, 62], [6, 76], [-18, 66], [-34, 40], [-33, 0]],
  };

  // --- dibujo de una vista ---
  function Vista(nombre, J, color, opciones) {
    const [ex, ey, ev] = VISTAS[nombre], partes = [], caja = [1e9, 1e9, -1e9, -1e9];
    const pr = (p) => [v.p(p, ex), -v.p(p, ey)], hondo = (p) => v.p(p, ev);
    const cuenta = (q, r = 0) => { caja[0] = Math.min(caja[0], q[0] - r); caja[1] = Math.min(caja[1], q[1] - r); caja[2] = Math.max(caja[2], q[0] + r); caja[3] = Math.max(caja[3], q[1] + r); return q; };
    const pon = (d, svg) => partes.push([d, partes.length, svg]);
    const forma = (P, relleno, ancho = 3, mas = '') => `<path d="${P}" fill="${relleno}" stroke="${C.tinta}" stroke-width="${ancho}" ${mas}/>`;
    const k = { vista: nombre, C, J, partes, limites: caja, pr, cuenta, pon, forma };

    // piezas de las máquinas; o = {color, capa, opaco}
    const capa = (pts, o, b = -6) => (o && o.capa != null ? o.capa : pts.reduce((s, p) => s + hondo(p), 0) / pts.length + b);
    const op = (o) => (o && o.opaco != null ? `opacity="${o.opaco}"` : '');
    k.tubo = (a, b, r = 5, o = {}) => { const A = cuenta(pr(a), r + 2), B = cuenta(pr(b), r + 2), d = `M${xy(A)} L${xy(B)}`; pon(capa([a, b], o), `<g ${op(o)}><path d="${d}" stroke="${C.tinta}" stroke-width="${2 * r + 4}" fill="none"/><path d="${d}" stroke="${o.color || C.hierro}" stroke-width="${2 * r}" fill="none"/></g>`); };
    k.cable = (pts, o = {}) => { const Q = pts.map((p) => cuenta(pr(p), 2)); pon(capa(pts, o), `<path d="M${Q.map(xy).join(' L')}" stroke="${o.color || C.plata}" stroke-width="${o.grosor || 3}" fill="none" ${op(o)}/>`); };
    k.bulto = (pts, o = {}) => { const H = casco(pts.map((p) => cuenta(pr(p), 3))); if (H.length < 2) return; pon(capa(pts, o), `<path d="M${H.map(xy).join(' L')} Z" fill="${o.color || C.hierro}" stroke="${o.borde || C.tinta}" stroke-width="${o.ancho || 3}" ${o.cristal ? 'fill-opacity="0.16"' : ''} ${op(o)}/>`); };
    // tabla o almohadilla: de a hasta b (su línea central), con ancho hacia los lados (z) y grosor
    k.tabla = (a, b, ancho = 80, grosor = 18, o = {}) => { const t = v.u(v.r(b, a)), z = o.lado || [0, 0, 1], g = v.u(v.x(t, z)), P = []; for (const p of [a, b]) for (const i of [-1, 1]) for (const j of [-1, 1]) P.push(v.s(p, v.s(v.k(z, i * ancho / 2), v.k(g, j * grosor / 2)))); k.bulto(P, { ancho: 5, ...o }); };
    k.caja = (c, t, o = {}) => { const P = []; for (const i of [-1, 1]) for (const j of [-1, 1]) for (const m of [-1, 1]) P.push([c[0] + i * t[0] / 2, c[1] + j * t[1] / 2, c[2] + m * t[2] / 2]); k.bulto(P, o); };
    k.disco = (c, eje, r = 40, grosor = 12, o = {}) => { const e = v.u(eje), a = v.u(Math.abs(e[1]) > 0.9 ? v.x(e, [1, 0, 0]) : v.x(e, [0, 1, 0])), b = v.x(e, a), P = [], n = o.lados || 28; for (let i = 0; i < n; i++) { const g = (i + 0.5) * 2 * Math.PI / n; for (const s of [-1, 1]) P.push(v.s(c, v.s(v.k(e, s * grosor / 2), v.s(v.k(a, r * Math.cos(g)), v.k(b, r * Math.sin(g)))))); } k.bulto(P, o); };
    k.rodillo = (c, largo = 60, r = 14, o = {}) => k.disco(c, o.eje || [0, 0, 1], r, largo, o);
    k.polea = (c, o = {}) => { k.disco(c, o.eje || [0, 0, 1], o.r || 13, 8, { color: C.amarillo, capa: capa([c], o, -2) }); };
    // mancuerna en la mano h con el mango hacia «eje»
    k.mancuerna = (h, eje = [0, 0, 1], o = {}) => { const e = v.u(eje), r = o.r || 20, m = o.medio || 24, d = hondo(h) - 3; k.tubo(v.s(h, v.k(e, -m)), v.s(h, v.k(e, m)), 5, { color: C.acero, capa: o.capa ?? d }); for (const s of [-1, 1]) { const c = v.s(h, v.k(e, s * (m + 8))); const tapa = s * v.p(e, ev) > 0.7; k.disco(c, e, r, 20, { lados: 6, capa: o.capa ?? (tapa ? hondo(h) + 14 : d + s * v.p(e, ev)), cristal: tapa && o.cristal !== false }); } };
    // barra larga centrada en c (a lo ancho); el disco de este lado va en cristal para no tapar el cuerpo
    k.barra = (c, o = {}) => { const m = o.medio || 190, r = o.r ?? 58, e = o.eje || [0, 0, 1], cc = [c[0], c[1], 0]; k.tubo(v.s(cc, v.k(e, -m)), v.s(cc, v.k(e, m)), 5, { color: C.plata, capa: o.capa ?? hondo(c) - 2 }); if (r) for (const s of [-1, 1]) { const p = v.s(cc, v.k(e, s * (m - 22))), frente = s * v.p(e, ev) > 0.7, atras = s * v.p(e, ev) < -0.7; k.disco(p, e, r, 16, { cristal: frente, capa: frente ? 900 : atras ? -900 : o.capa }); } };
    // pila de placas: pie en x,z; sube = cuánto se levantan las amarillas
    k.pila = (x, z, sube = 0, o = {}) => { const n = o.n || 4, m = o.m || 3, w = o.ancho || 44, fz = o.fondo || 60; for (let i = 0; i < n; i++) k.caja([x, 12 + i * 24, z], [w, 22, fz], { color: '#3a423c', ancho: 2, ...o }); for (let i = 0; i < m; i++) k.caja([x, 14 + (n + i) * 24 + sube, z], [w, 22, fz], { color: C.amarillo, ancho: 2, ...o }); return 14 + (n + m) * 24 + sube - 10; };
    // torre de poleas con su pila dentro; devuelve la altura de la placa de arriba
    k.torre = (x, z, alto = 480, sube = 0, o = {}) => { const w = 34; for (const s of [-1, 1]) k.caja([x + s * w, alto / 2, z], [10, alto, 12], o); k.caja([x, alto + 4, z], [w * 2 + 14, 12, 20], o); const y = k.pila(x, z, sube, o); k.cable([[x, y, z], [x, alto, z]], o); return y; };
    k.suelo = (x0, x1, o = {}) => { const an = o.ancho || 260; if (nombre === 'arriba' || nombre === 'planta') { k.caja([(x0 + x1) / 2, -14, 0], [x1 - x0, 16, an], { color: '#0f7d43', borde: '#0a5a2e', capa: -2000 }); return; } const A = nombre === 'lado' ? [x0, x1] : [-an / 2, an / 2]; cuenta([A[0], 22]); cuenta([A[1], 22]); pon(-2000, `<rect x="${f1(A[0])}" y="0" width="${f1(A[1] - A[0])}" height="20" rx="10" fill="${C.amarillo}" stroke="${C.tinta}" stroke-width="3"/>`); };

    // --- el cuerpo ---
    const nivel = (m) => color[m];
    function hueso(L, tipo, A, B, R, bulto, mas = {}) {
      const ax = J.eje[tipo + L], a = pr(A), b = pr(B), largo = Math.hypot(b[0] - a[0], b[1] - a[1]);
      let e = v.x(ax.t, ev); e = v.l(e) < 0.08 ? perp(ex, ax.t) : e; e = v.u(e); const ep = pr(e), de = [b[0] - a[0], b[1] - a[1]];
      const en = (al, c) => [a[0] + de[0] * al + ep[0] * c, a[1] + de[1] * al + ep[1] * c];
      const dv = v.u(perp(ev, ax.t)), atras = -v.p(ax.F, e);
      const rad = (al) => { const i = Math.max(0, Math.min(1, al)) * (R.length - 1), j = Math.min(R.length - 2, Math.floor(i)); return R[j] + (R[j + 1] - R[j]) * (i - j); };
      const ab = (al, s) => rad(al) + (bulto ? bulto(al) * Math.max(0, s * atras) : 0);
      const pasos = [0, 0.15, 0.3, 0.45, 0.6, 0.75, 0.9, 1], P = [];
      const cap = (c, r, g0) => { for (let i = 1; i < 6; i++) { const g = g0 + (i * Math.PI) / 6; const ux = largo > 1 ? [de[0] / largo, de[1] / largo] : [-ep[1], ep[0]]; const px = [ep[0], ep[1]]; P.push([c[0] + r * (px[0] * Math.cos(g) + ux[0] * Math.sin(g)), c[1] + r * (px[1] * Math.cos(g) + ux[1] * Math.sin(g))]); } };
      for (const al of pasos) P.push(en(al, ab(al, 1))); cap(b, R[R.length - 1], 0); for (const al of pasos.slice().reverse()) P.push(en(al, -ab(al, -1))); cap(a, R[0], Math.PI);
      P.forEach((q) => cuenta(q, 2));
      const lejos = nombre === 'lado' && L === 'l'; let s = forma(suave(P), mas.color || (lejos ? C.lejos : C.piel));
      const parche = (g0, w, d0, d1, col) => { const m = v.s(v.k(ax.F, Math.cos(g0 * RAD)), v.k(ax.L, Math.sin(g0 * RAD))); const c = Math.atan2(v.p(m, e), v.p(m, dv)) / RAD; for (const g of [-360, 0, 360]) { const lo = Math.max(-88, c - w + g), hi = Math.min(88, c + w + g); if (hi - lo > 9) pinta(lo, hi, d0, d1, col); } };
      const pinta = (lo, hi, d0, d1, col) => { const M = (lo + hi) / 2, Q = [], W = []; for (let i = 0; i <= 8; i++) { const t = i / 8, al = d0 + (d1 - d0) * t, en2 = Math.pow(Math.sin(Math.PI * (0.04 + 0.92 * t)), 0.55), rr = (x) => { const c = Math.sin((M + (x - M) * en2) * RAD); return c * ab(al, Math.sign(c) || 1) * 0.95; }; Q.push(en(al, rr(hi))); W.push(en(al, rr(lo))); } s += `<path d="${suave(Q.concat(W.reverse()))}" fill="${col}" stroke="${C.tinta}" stroke-width="1.6"/>`; };
      if (mas.pantalon) { const Q = [], W = []; const tapa = []; for (let i = 1; i < 6; i++) { const g = Math.PI + i * Math.PI / 6, r = R[0] + 1.5, ux = largo > 1 ? [de[0] / largo, de[1] / largo] : [1, 0]; tapa.push([a[0] + r * (ep[0] * Math.cos(g) + ux[0] * Math.sin(g)), a[1] + r * (ep[1] * Math.cos(g) + ux[1] * Math.sin(g))]); } for (let i = 0; i <= 5; i++) { const al = -0.02 + (mas.pantalon + 0.02) * i / 5; Q.push(en(al, ab(al, 1) + 1.5)); W.push(en(al, -ab(al, -1) - 1.5)); } s += `<path d="M${Q.concat(W.reverse(), tapa).map(xy).join(' L')} Z" fill="${C.negro}" stroke="${C.tinta}" stroke-width="3"/>`; }
      if (largo > 14 && !((tipo === 'b' || tipo === 'a') && opciones.soloLado && opciones.soloLado !== L)) for (const [m, trozos] of Object.entries(EN_HUESO).sort((x, y) => (nivel(x[0]) === C.rojo) - (nivel(y[0]) === C.rojo))) if (nivel(m)) for (const t of trozos) if (t[0] === tipo) parche(t[1], t[2], t[3], t[4], nivel(m));
      pon(hondo(v.m(A, B, 0.5)) + (mas.capa || 0), `<g>${s}</g>`);
    }
    function tronco() {
      const m = J.espina(0.5), al = Math.abs(v.p(m.l, ev)), an = Math.abs(v.p(m.n, ev)), au = Math.abs(v.p(m.u, ev)); let s = '', cab;
      const corto = Object.keys(color).some((x) => ['Glúteo', 'Flexores de la cadera'].includes(x));
      const zona = (T, pt, lados) => { let r = ''; for (const [n, P] of Object.entries(T)) if (nivel(n)) for (const z of lados) r += `<path d="${suave(P.map((q) => pt(q[0], q[1] * z)))}" fill="${nivel(n)}" stroke="${C.tinta}" stroke-width="1.8"/>`; return r; };
      const eje = au > al && au > an;
      if (eje) {
        const h = J.espina(0.95), pt = (n, l) => pr(v.s(h.p, v.s(v.k(h.n, n), v.k(h.l, l)))), o = CONTORNO.eje, P = o.map((q) => pt(q[0], q[1])).concat(o.slice(1, -1).reverse().map((q) => pt(q[0], -q[1]))); P.forEach((q) => cuenta(q, 2));
        s += forma(suave(P), C.piel) + zona(EJE, pt, [1, -1]); pon(hondo(h.p) - 12, s);
      } else if (al >= an) {
        const z = Math.sign(v.p(m.l, ev)) || 1, pt = (a, n) => { const e = J.espina(a); return pr(v.s(e.p, v.k(e.n, n))); }; const P = CONTORNO.lado.map((q) => pt(q[0], q[1])); P.forEach((q) => cuenta(q, 2));
        s += forma(suave(P), C.piel); const pa = [[0.17, 33], [0.17, -36], [0.08, -41], [-0.04, -43], [-0.17, -20], [-0.12, 28], [0.06, 34]].map((q) => pt(q[0], q[1]));
        const py = `<path d="${suave(pa)}" fill="${C.negro}" stroke="${C.tinta}" stroke-width="2"/>`; s += py;
        if (!nivel('Abdomen frontal')) s += `<path d="M${xy(pt(0.5, 29))} Q${xy(pt(0.51, 18))} ${xy(pt(0.47, 13))} M${xy(pt(0.36, 28))} Q${xy(pt(0.37, 17))} ${xy(pt(0.33, 13))}" stroke="${C.raya}" stroke-width="2" fill="none"/>`;
        s += zona(LADO, pt, [1]); pon(hondo(m.p), s);
      } else {
        const del = v.p(m.n, ev) > 0, pt = (a, l) => { const e = J.espina(a); return pr(v.s(e.p, v.k(e.l, l))); }, o = CONTORNO.medio; const P = o.map((q) => pt(q[0], q[1])).concat(o.slice().reverse().map((q) => pt(q[0], -q[1]))); P.forEach((q) => cuenta(q, 2));
        s += forma(suave(P), C.piel); const pa = [[0.17, 41], [0.0, 47], [-0.17, 35], [-0.17, -35], [0.0, -47], [0.17, -41]].map((q) => pt(q[0], q[1])); s += `<path d="${suave(pa)}" fill="${C.negro}" stroke="${C.tinta}" stroke-width="2"/>`;
        const raya = (a, b, c, d) => `M${xy(pt(a, b))} L${xy(pt(c, d))} `; s += `<path d="${del ? raya(0.96, 0, 0.22, 0) + [1, -1].map((z) => raya(0.7, 6 * z, 0.68, 40 * z)).join('') + raya(0.48, -13, 0.48, 13) + raya(0.35, -13, 0.35, 13) : raya(1.0, 0, 0.2, 0) + [1, -1].map((z) => raya(0.92, 18 * z, 0.74, 26 * z)).join('')}" stroke="${C.raya}" stroke-width="2" fill="none"/>`;
        s += zona(del ? FRENTE : DETRAS, pt, [1, -1]); pon(hondo(m.p), s);
      }
      // cuello y cabeza
      const H = J.cabeza, hl = Math.abs(v.p(H.l, ev)), hnv = v.p(H.n, ev), hu = Math.abs(v.p(H.u, ev)); const pc = pr(H.p), pb = pr(H.base); cuenta(pc, 40); let c = '';
      if (Math.hypot(pc[0] - pb[0], pc[1] - pb[1]) > 18) { const q = [pb[0] + (pc[0] - pb[0]) * 0.62, pb[1] + (pc[1] - pb[1]) * 0.62]; c += `<path d="M${xy(pb)} L${xy(q)}" stroke="${C.tinta}" stroke-width="37" stroke-linecap="butt"/><path d="M${xy(pb)} L${xy(q)}" stroke="${C.piel}" stroke-width="31" stroke-linecap="butt"/>`; }
      const hp = (a, b, A, B) => pr(v.s(H.p, v.s(v.k(A, a), v.k(B, b))));
      if (hu > 0.8) { const P = []; for (let i = 0; i < 16; i++) { const g = i * Math.PI / 8; P.push(hp(33 * Math.cos(g), 27 * Math.sin(g), H.n, H.l)); } c += `<path d="M${xy(hp(30, -7, H.n, H.l))} L${xy(hp(43, 0, H.n, H.l))} L${xy(hp(30, 7, H.n, H.l))}" fill="${C.piel}" stroke="${C.tinta}" stroke-width="3"/>` + forma(suave(P), C.piel); }
      else if (hl >= Math.abs(hnv)) { const pf = [[-31, 4], [-27, 28], [-4, 39], [18, 35], [29, 20], [29, 8], [37, -6], [30, -10], [29, -22], [20, -36], [4, -34], [-10, -30], [-25, -20]].map((q) => hp(q[0], q[1], H.n, H.u)); c += forma(suave(pf), C.piel) + `<path d="${suave([[-9, 6], [-14, 1], [-12, -8], [-6, -10]].map((q) => hp(q[0], q[1], H.n, H.u)), false)}" stroke="${C.tinta}" stroke-width="2" fill="none"/>`; }
      else { const P = [[0, 39], [19, 32], [27, 10], [24, -14], [11, -34], [-11, -34], [-24, -14], [-27, 10], [-19, 32]].map((q) => hp(q[0], q[1], H.l, H.u)); for (const z of [1, -1]) c += forma(suave([[24 * z, 8], [33 * z, 6], [31 * z, -8], [23 * z, -10]].map((q) => hp(q[0], q[1], H.l, H.u))), C.piel, 2.5); c += forma(suave(P), C.piel); if (hnv > 0) c += `<path d="M${xy(hp(0, 6, H.l, H.u))} L${xy(hp(5, -7, H.l, H.u))} L${xy(hp(-2, -8, H.l, H.u))} M${xy(hp(-8, -19, H.l, H.u))} L${xy(hp(8, -19, H.l, H.u))}" stroke="${C.tinta}" stroke-width="2" fill="none"/>`; }
      pon(Math.max(hondo(H.p), hondo(J.espina(0.9).p)) + 4, c);
    }
    function mano(L) {
      const h = J.mano[L], p = cuenta(pr(h), 18), B = (opciones.mano || 'puño'), lejos = nombre === 'lado' && L === 'l', col = lejos ? C.lejos : C.piel; const t = pr(J.eje['a' + L].t), n = Math.hypot(t[0], t[1]) || 1, u = [t[0] / n, t[1] / n]; let s;
      if (B === 'abierta') { const q = [p[0] + u[0] * 14, p[1] + u[1] * 14]; s = `<path d="M${xy(p)} L${xy(q)}" stroke="${C.tinta}" stroke-width="26"/><path d="M${xy(p)} L${xy(q)}" stroke="${col}" stroke-width="20"/>`; }
      else { s = `<circle cx="${f1(p[0])}" cy="${f1(p[1])}" r="15" fill="${col}" stroke="${C.tinta}" stroke-width="3"/>`; if (n > 0.5) { const w = [-u[1], u[0]]; s += '<path d="' + [-5.5, 0, 5.5].map((j) => `M${xy([p[0] + u[0] * 2 + w[0] * j, p[1] + u[1] * 2 + w[1] * j])} L${xy([p[0] + u[0] * 13 + w[0] * j, p[1] + u[1] * 13 + w[1] * j])}`).join(' ') + `" stroke="${C.tinta}" stroke-width="1.8" fill="none"/>`; } }
      pon(hondo(h) + 10, s);
    }
    function pie(L) {
      const T = J.tobillo[L], f = J.eje['p' + L], l = v.u(v.x(f, v.k(J.eje['e' + L].t, -1))), g = v.u(v.x(l, f)), P = []; const q = (a, b, c) => v.s(T, v.s(v.k(f, a), v.s(v.k(g, b), v.k(l, c))));
      for (const c of [-13, 13]) P.push(q(-20, -19, c), q(-21, 6, c * 0.8), q(14, 9, c * 0.8), q(40, -6, c), q(56, -12, c * 0.8), q(57, -19, c * 0.8)); const H = casco(P.map((x) => cuenta(pr(x), 2)));
      pon(hondo(v.m(T, J.punta[L], 0.3)) - 1, `<path d="M${H.map(xy).join(' L')} Z" fill="${C.negro}" stroke="${C.tinta}" stroke-width="4"/>`);
    }
    k.persona = () => {
      const pinta = Object.keys(color).some((x) => ['Cuádriceps', 'Femoral (isquiotibiales)', 'Aductores', 'Glúteo'].includes(x));
      for (const L of ['l', 'c']) {
        pie(L); hueso(L, 'e', J.rodilla[L], J.tobillo[L], [19, 19, 17, 13, 11], (a) => 9 * Math.exp(-Math.pow((a - 0.28) / 0.2, 2))); hueso(L, 'm', J.cad[L], J.rodilla[L], [28, 29, 27, 24, 20], null, { pantalon: pinta ? 0.2 : 0.6, capa: 2 });
      }
      tronco();
      for (const L of ['l', 'c']) { hueso(L, 'b', J.hombro[L], J.codo[L], [21, 19, 18, 17, 15], null, { capa: 7 }); hueso(L, 'a', J.codo[L], J.mano[L], [15, 16, 14, 12, 10], null, { capa: 8 }); mano(L); }
    };
    k.svg = () => partes.slice().sort((a, b) => a[0] - b[0] || a[1] - b[1]).map((p) => p[2]).join('');
    return k;
  }

  // --- un ejercicio ---
  const FICHAS = {};
  const registra = (id, f) => { FICHAS[id] = f; };
  const poseDe = (f, p) => (typeof f.pose === 'function' ? f.pose(p, { mezcla, dir, RAD }) : mezcla(f.pose[0], f.pose[1], p));
  const MEDIDAS = { codo: ['Codo doblado', (J) => J.codoGc], codo_lejos: ['Otro codo', (J) => J.codoGl], brazo: ['Brazo y tronco', (J) => J.brazoGc], rodilla: ['Rodilla doblada', (J) => J.rodillaGc], rodilla_lejos: ['Otra rodilla', (J) => J.rodillaGl], cadera: ['Cadera doblada', (J) => J.caderaGc], tronco: ['Tronco inclinado', (J) => Math.abs(J.bisagra)], curva: ['Tronco enrollado', (J) => J.curvaG] };
  function escena(f, vista, p, color) {
    const q = poseDe(f, p), J = cuerpo(q); J.curvaG = Math.abs(q.curva || 0); const k = Vista(vista, J, color, f);
    if (f.equipo) f.equipo(k, p, J, v); k.persona(); return k;
  }
  function colores(musculos) { const c = {}; for (const m of (musculos.ayudan || [])) c[m] = C.naranja; for (const m of (musculos.principal || [])) c[m] = C.rojo; return c; }
  const MUESTRAS = [0, 0.125, 0.25, 0.375, 0.5, 0.625, 0.75, 0.875, 1];
  function encuadre(f, vista, color) { const b = [1e9, 1e9, -1e9, -1e9]; for (const p of MUESTRAS) { const c = escena(f, vista, p, color).limites; b[0] = Math.min(b[0], c[0]); b[1] = Math.min(b[1], c[1]); b[2] = Math.max(b[2], c[2]); b[3] = Math.max(b[3], c[3]); } const m = 22; return [b[0] - m, b[1] - m, b[2] - b[0] + 2 * m, b[3] - b[1] + 2 * m]; }
  function guia(f, vista) { // camino que sigue la mano (u otra parte): línea amarilla con sus dos topes
    if (!f.guia) return ''; const [parte, dx = 0, dy = 0] = [].concat(f.guia); const [ex, ey] = VISTAS[vista], P = [];
    for (let i = 0; i <= 16; i++) { const J = cuerpo(poseDe(f, i / 16)), j = parte === 'cabeza' ? J.cabeza.p : parte === 'cadera' ? J.cadera : J[parte].c; P.push([v.p(j, ex) + dx, -v.p(j, ey) + dy]); }
    const tope = (a, b) => { const n = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1, w = [-(b[1] - a[1]) / n * 9, (b[0] - a[0]) / n * 9]; return `M${xy([a[0] - w[0], a[1] - w[1]])} L${xy([a[0] + w[0], a[1] + w[1]])}`; };
    const d = suave(P, false); return `<g fill="none"><path d="${d}" stroke="${C.amarillo}" stroke-width="3.5" stroke-dasharray="1 9"/>${f.ciclo ? '' : `<path d="${tope(P[0], P[1])} ${tope(P[16], P[15])}" stroke="${C.amarillo}" stroke-width="4.5"/>`}</g>`;
  }
  function cuadro(f, vista, p, color, caja, conGuia) { const k = escena(f, vista, p, color); return `<g stroke-linecap="round" stroke-linejoin="round">${k.svg()}${conGuia ? guia(f, vista) : ''}</g>`; }
  const svg = (f, vista, p, color, conGuia = true) => { const c = encuadre(f, vista, color); return `<svg viewBox="${c.map(f1).join(' ')}" xmlns="http://www.w3.org/2000/svg">${cuadro(f, vista, p, color, c, conGuia)}</svg>`; };
  function medidas(f, p) { const q = poseDe(f, p), J = cuerpo(q); J.curvaG = Math.abs(q.curva || 0); return (f.mide || []).map((m) => { const [n, fn] = Array.isArray(m) ? [m[0], typeof m[1] === 'function' ? m[1] : MEDIDAS[m[1]][1]] : MEDIDAS[m]; return [n, Math.round(fn(J, p))]; }); }
  // reloj: en qué punto del recorrido (p) y en qué fase va a los t segundos
  function reloj(f, t) {
    if (f.ciclo) { const p = (t % f.ciclo) / f.ciclo, n = f.fases.length; return { p, fase: f.ciclo < 4 ? Math.floor(t / 3.6) % n : Math.min(n - 1, Math.floor(p * n)) }; } // en los ciclos cortos el texto va aparte, para que dé tiempo a leerlo
    const [a, b, c, d] = f.ritmo || [1.5, 0.5, 3, 0.5], T = a + b + c + d, s = (x) => (1 - Math.cos(Math.PI * x)) / 2; t %= T;
    if (t < a) return { p: s(t / a), fase: 1 }; if (t < a + b) return { p: 1, fase: 2 }; if (t < a + b + c) return { p: 1 - s((t - a - b) / c), fase: 3 }; return { p: 0, fase: 0 };
  }
  const vistasDe = (f) => f.vistas || ['lado', 'frente'];

  // --- reproductor en la página ---
  function monta(el, id, musculos) {
    const f = FICHAS[id], col = colores(musculos), V = vistasDe(f), cajas = V.map((n) => encuadre(f, n, col));
    const ley = (c, t) => (t.length ? `<li><span style="background:${c}"></span>${t.join(', ')}</li>` : '');
    el.innerHTML = `<div class="dib-vista dib-grande"><svg role="img" aria-label="${NOMBRE[V[0]]}"></svg><p>${NOMBRE[V[0]]}</p></div>
<div class="dib-lado"><div class="dib-mandos"><p class="dib-fase"></p><p class="dib-aire"></p><div class="dib-fila"><button type="button"></button><label>Muévelo tú<input type="range" min="0" max="1000" value="0"></label></div><dl></dl></div>
${V[1] ? `<div class="dib-vista dib-chica"><svg role="img" aria-label="${NOMBRE[V[1]]}"></svg><p>${NOMBRE[V[1]]}</p></div>` : ''}</div>
<ul class="dib-leyenda">${ley(C.rojo, musculos.principal || [])}${ley(C.naranja, musculos.ayudan || [])}</ul>`;
    const $ = (s) => el.querySelector(s), svgs = [...el.querySelectorAll('svg')]; svgs.forEach((s, i) => s.setAttribute('viewBox', cajas[i].map(f1).join(' ')));
    let t = 0, anda = false, raf = 0, antes = null, est = reloj(f, 0); if (!f.ciclo) est = { p: 0, fase: 0 };
    const pinta = () => {
      svgs.forEach((s, i) => { s.innerHTML = cuadro(f, V[i], est.p, col, cajas[i], i === 0); });
      const [a, b] = f.fases[est.fase]; if ($('.dib-fase').textContent !== a) { $('.dib-fase').textContent = a; $('.dib-aire').textContent = b; }
      $('input').value = Math.round(est.p * 1000); $('dl').innerHTML = medidas(f, est.p).map(([n, g]) => `<div><dt>${n}</dt><dd>${g}°</dd></div>`).join(''); $('button').textContent = anda ? 'Pausa' : 'Reproducir';
    };
    const paso = (h) => { if (!el.isConnected) return; t += antes == null ? 0 : Math.min(0.05, (h - antes) / 1000); antes = h; est = reloj(f, t); pinta(); raf = requestAnimationFrame(paso); };
    const sigue = () => { if (anda) return; anda = true; antes = null; raf = requestAnimationFrame(paso); pinta(); }, para = () => { anda = false; cancelAnimationFrame(raf); pinta(); };
    let quiere = false, aMano = false; const quieto = matchMedia('(prefers-reduced-motion: reduce)');
    $('button').onclick = () => { aMano = true; quiere = !anda; anda ? para() : sigue(); };
    $('input').oninput = (e) => { aMano = true; quiere = false; para(); const p = e.target.value / 1000; if (f.ciclo) { t = p * f.ciclo * 0.9999; est = { ...reloj(f, t), p }; } else { t = (f.ritmo || [1.5])[0] * Math.acos(1 - 2 * p) / Math.PI; est = { p, fase: p < 0.02 ? 0 : p > 0.98 ? 2 : 1 }; } pinta(); };
    quieto.addEventListener && quieto.addEventListener('change', () => { if (quieto.matches) { quiere = false; para(); } });
    if (G.IntersectionObserver) new IntersectionObserver((x) => { const ve = x[x.length - 1].isIntersecting; if (!ve) { if (anda) para(); } else if (quiere || (!aMano && !quieto.matches)) { quiere = true; sigue(); } }, { threshold: 0.15 }).observe(el);
    pinta();
  }
  // --- miniatura en las listas: solo la vista principal, en marcha mientras se ve ---
  function mini(el, id, musculos) {
    const f = FICHAS[id], col = colores(musculos), V = vistasDe(f)[0]; let caja = null, raf = 0, antes = 0, t = Math.random() * 2;
    const quieto = matchMedia('(prefers-reduced-motion: reduce)');
    const pinta = (p) => { if (!caja) { caja = encuadre(f, V, col); el.innerHTML = `<svg viewBox="${caja.map(f1).join(' ')}" aria-hidden="true"></svg>`; } el.firstChild.innerHTML = cuadro(f, V, p, col, caja, false); };
    const paso = (h) => { raf = requestAnimationFrame(paso); if (h - antes < 45) return; t += Math.min(0.1, (h - antes) / 1000); antes = h; pinta(reloj(f, t).p); };
    new IntersectionObserver((x) => { cancelAnimationFrame(raf); if (!x[x.length - 1].isIntersecting) return; if (quieto.matches) pinta(f.ciclo ? 0.25 : 0.6); else { pinta(reloj(f, t).p); raf = requestAnimationFrame(paso); } }).observe(el);
  }
  function arranca() { // <div data-dibujo="id"> = reproductor; <a data-mini="id"> = miniatura
    for (const el of document.querySelectorAll('[data-dibujo]')) if (FICHAS[el.dataset.dibujo]) monta(el, el.dataset.dibujo, G.Dibujo.MUSCULOS[el.dataset.dibujo]);
    for (const el of document.querySelectorAll('[data-mini]')) if (FICHAS[el.dataset.mini]) mini(el, el.dataset.mini, G.Dibujo.MUSCULOS[el.dataset.mini]);
  }
  G.Dibujo = { mini, arranca, MUSCULOS: {}, registra, FICHAS, monta, svg, cuadro, encuadre, medidas, reloj, colores, cuerpo, poseDe, vistasDe, NOMBRE, MED, C, v, dir };
})(typeof globalThis !== 'undefined' ? globalThis : window);
