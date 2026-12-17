// Fallos que se pueden medir. Sin argumentos, mira todos y exige que no falte ninguno.
import fs from 'node:fs'; import path from 'node:path'; import { fileURLToPath, pathToFileURL } from 'node:url';
const RAIZ = path.dirname(path.dirname(fileURLToPath(import.meta.url))); await import(pathToFileURL(path.join(RAIZ, 'motor.js'))); const D = globalThis.Dibujo, v = D.v;
const todas = JSON.parse(fs.readFileSync(path.join(RAIZ, '..', 'ejercicios.json'))).ejercicios, F = Object.fromEntries(todas.map((x) => [x.id, x])); const ids = process.argv.length > 2 ? process.argv.slice(2) : todas.map((x) => x.id);
let malos = 0; const mal = (id, t) => { malos++; console.log(`${id}: ${t}`); };
for (const id of ids) {
  const r = path.join(RAIZ, 'ejercicios', id + '.js'); if (!F[id]) { mal(id, 'no está en ejercicios.json'); continue; } if (!fs.existsSync(r)) { mal(id, 'falta el dibujo'); continue; }
  try {
    await import(pathToFileURL(r)); const f = D.FICHAS[id]; if (!f) { mal(id, 'el fichero registra otro id'); continue; }
    if (!f.ciclo && f.fases.length !== 4) mal(id, 'tienen que ser 4 fases'); if (D.vistasDe(f).length !== 2) mal(id, 'faltan las dos vistas'); for (const [a, b] of f.fases) if (!a || !b || a.length > 38 || b.length > 70) mal(id, `texto de fase vacío o largo: «${a}» «${b}»`);
    if (!(f.mide || []).length) mal(id, 'no mide ningún ángulo'); const col = D.colores(F[id].vista); let antes = null, peor = 0;
    for (let i = 0; i <= 40; i++) {
      const p = i / 40, J = D.cuerpo(D.poseDe(f, p)); peor = Math.max(peor, J.falta); const P = []; for (const n of ['mano', 'codo', 'hombro', 'rodilla', 'tobillo', 'punta']) for (const L of ['c', 'l']) { P.push(J[n][L]); const s = n === 'punta' ? 0 : n === 'mano' ? 8 : 12; if (J[n][L][1] < s) mal(id, `${n} ${L} atraviesa el suelo en p=${p} (y=${J[n][L][1].toFixed(0)})`); }
      if (P.flat().some((x) => !Number.isFinite(x))) mal(id, `número roto en p=${p}`); if (antes) { const d = Math.max(...P.map((q, j) => v.l(v.r(q, antes[j])))); if (d > 45) mal(id, `salto de ${d.toFixed(0)} en p=${p}`); } antes = P;
      for (const L of ['c', 'l']) { if (J['codoG' + L] > 152) mal(id, `codo ${L} demasiado doblado (${J['codoG' + L].toFixed(0)}°) en p=${p}`); if (J['rodillaG' + L] > 150) mal(id, `rodilla ${L} demasiado doblada en p=${p}`); }
    }
    if (f.ciclo) { const a = D.cuerpo(D.poseDe(f, 0)), b = D.cuerpo(D.poseDe(f, 1)); if (v.l(v.r(a.tobillo.c, b.tobillo.c)) > 3 || v.l(v.r(a.mano.c, b.mano.c)) > 3) mal(id, 'el ciclo no cierra'); }
    if (peor > 3) mal(id, `una mano o un pie no llega a su sitio (${peor.toFixed(0)})`); for (const V of D.vistasDe(f)) for (const p of [0, 0.5, 1]) if (/NaN|undefined/.test(D.svg(f, V, p, col))) mal(id, `dibujo roto en ${V}`);
  } catch (e) { mal(id, 'error: ' + e.message); }
}
console.log(malos ? `${malos} fallos` : `${ids.length} dibujos bien`); process.exit(malos ? 1 : 0);
