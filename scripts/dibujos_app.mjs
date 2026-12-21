// node dibujos_app.mjs carpeta id [id…] → por ejercicio y vista: <id>-<n>.html (todos los cuadros en una rejilla) y <id>.json
import fs from 'node:fs'; import path from 'node:path'; import { fileURLToPath, pathToFileURL } from 'node:url';
const WEB = path.join(path.dirname(fileURLToPath(import.meta.url)), '..', 'web'), LADOS = [380, 300], COLUMNAS = 6, CUADRO = 0.12; // lado mayor de cada vista en píxeles; segundos por cuadro
await import(pathToFileURL(path.join(WEB, 'dibujos', 'motor.js'))); const D = globalThis.Dibujo, [carpeta, ...ids] = process.argv.slice(2);
const datos = Object.fromEntries(JSON.parse(fs.readFileSync(path.join(WEB, 'ejercicios.json'))).ejercicios.map((x) => [x.id, x]));
for (const id of ids) {
  await import(pathToFileURL(path.join(WEB, 'dibujos', 'ejercicios', id + '.js'))); const f = D.FICHAS[id], color = D.colores(datos[id].vista);
  let puntos, orden; // orden: [índice del cuadro, milisegundos]
  if (f.ciclo) {
    const n = Math.max(12, Math.min(40, Math.round(f.ciclo / 0.08))); puntos = Array.from({ length: n }, (_, i) => i / n); orden = puntos.map((_, i) => [i, Math.round(f.ciclo * 1000 / n)]);
  } else {
    const [ida, arriba, vuelta, abajo] = f.ritmo || [1.5, 0.5, 3, 0.5]; puntos = []; orden = [];
    const tramo = (seg, pausa, de, a) => { // un tramo del recorrido, con su pausa en el primer cuadro
      const n = Math.max(4, Math.round(seg / CUADRO)), ms = Math.round(seg * 1000 / n);
      for (let i = 0; i < n; i++) { orden.push([puntos.length, ms + (i ? 0 : Math.round(pausa * 1000))]); puntos.push(de + (a - de) * (1 - Math.cos(Math.PI * i / n)) / 2); }
    };
    tramo(ida, abajo, 0, 1); tramo(vuelta, arriba, 1, 0);
  }
  const vistas = D.vistasDe(f).map((V, n) => {
    const caja = D.encuadre(f, V, color), k = LADOS[n] / Math.max(caja[2], caja[3]), w = Math.round(caja[2] * k), h = Math.round(caja[3] * k);
    const svgs = puntos.map((p) => `<svg width="${w}" height="${h}" viewBox="${caja.join(' ')}" preserveAspectRatio="none">${D.cuadro(f, V, p, color, caja, n === 0)}</svg>`).join('');
    fs.writeFileSync(path.join(carpeta, `${id}-${n + 1}.html`), `<!doctype html><meta charset=utf-8><style>body{margin:0;background:${D.C.fondo};display:grid;grid-template-columns:repeat(${COLUMNAS},${w}px)}svg{display:block;overflow:hidden}</style>${svgs}`);
    return { nombre: D.NOMBRE[V], w, h };
  });
  fs.writeFileSync(path.join(carpeta, id + '.json'), JSON.stringify({ vistas, orden, cuadros: puntos.length, columnas: COLUMNAS }));
}
