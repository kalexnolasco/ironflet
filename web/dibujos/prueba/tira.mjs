// node tira.mjs salida.png id [id…]  → por ejercicio: las dos vistas en varios puntos del recorrido, y los ángulos
import fs from 'node:fs'; import path from 'node:path'; import os from 'node:os'; import { execFileSync } from 'node:child_process'; import { fileURLToPath, pathToFileURL } from 'node:url';
const AQUI = path.dirname(fileURLToPath(import.meta.url)), RAIZ = path.dirname(AQUI);
await import(pathToFileURL(path.join(RAIZ, 'motor.js'))); const D = globalThis.Dibujo; const [salida, ...ids] = process.argv.slice(2);
const fichas = Object.fromEntries(JSON.parse(fs.readFileSync(path.join(RAIZ, '..', 'ejercicios.json'))).ejercicios.map((x) => [x.id, x]));
let h = '<!doctype html><meta charset=utf-8><style>body{margin:0;background:#f3f4f1;font:15px sans-serif}.f{display:flex;gap:6px;padding:6px}.c{background:#0b6a37;width:300px;height:300px;color:#fff;position:relative}.c svg{width:100%;height:100%}.c b{position:absolute;left:4px;bottom:2px;font-size:12px;font-weight:400}</style>';
for (const id of ids) {
  await import(pathToFileURL(path.join(RAIZ, 'ejercicios', id + '.js'))); const f = D.FICHAS[id], col = D.colores(fichas[id].vista), P = f.ciclo ? [0, 0.25, 0.5, 0.75] : [0, 0.33, 0.67, 1];
  for (const p of [0, 0.25, 0.5, 0.75, 1]) { const J = D.cuerpo(D.poseDe(f, p)); if (J.falta > 3) console.log(`${id}: en p=${p} una mano o un pie no llega a su sitio (faltan ${J.falta.toFixed(0)})`); }
  for (const V of D.vistasDe(f)) h += `<div class=f>${P.map((p) => `<div class=c>${D.svg(f, V, p, col)}<b>${id} · ${V} · ${Math.round(p * 100)}% · ${D.medidas(f, p).map((m) => m.join(' ') + '°').join(' · ')}</b></div>`).join('')}</div>`;
}
const t = fs.mkdtempSync(path.join(os.tmpdir(), 'tira-')), q = path.join(t, 'a.html'); fs.writeFileSync(q, h); const filas = ids.reduce((n, i) => n + D.vistasDe(D.FICHAS[i]).length, 0);
execFileSync('google-chrome', ['--headless=new', '--no-sandbox', '--disable-gpu', '--hide-scrollbars', `--user-data-dir=${t}/perfil`, `--window-size=1230,${filas * 312}`, `--screenshot=${path.resolve(salida)}`, 'file://' + q], { stdio: 'ignore' }); console.log(salida);
