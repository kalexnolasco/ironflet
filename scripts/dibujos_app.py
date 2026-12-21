"""Pasa los dibujos animados de la web (`web/dibujos/`) a clips para la app.

    .venv/bin/python scripts/dibujos_app.py            # todos
    .venv/bin/python scripts/dibujos_app.py sentadilla # solo unos

Escribe `assets/dibujos/<id>-1.webp` (la vista principal), `-2.webp` (la segunda) y sus nombres y medidas en `vistas.json`. La app no puede ejecutar el motor
de la web, así que cada clip es una repetición entera con el ritmo de la ficha. Hace falta `node` y Google Chrome.
"""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from PIL import Image

RAIZ = Path(__file__).resolve().parent.parent
DESTINO = RAIZ / "assets" / "dibujos"
VISTAS = DESTINO / "vistas.json"
CALIDAD = 35


def clip(tmp: Path, id_: str, n: int, datos: dict) -> None:
    vista = datos["vistas"][n - 1]
    w, h, columnas = vista["w"], vista["h"], datos["columnas"]
    filas = -(-datos["cuadros"] // columnas)
    hoja = tmp / f"{id_}-{n}.png"
    subprocess.run(
        [
            "google-chrome",
            "--headless=new",
            "--disable-gpu",
            "--hide-scrollbars",
            f"--user-data-dir={tmp}/perfil-{id_}-{n}",
            f"--window-size={max(w * columnas, 500)},{h * filas}",
            f"--screenshot={hoja}",
            f"file://{tmp}/{id_}-{n}.html",
        ],
        check=True,
        capture_output=True,
        timeout=120,
    )
    with Image.open(hoja) as im:
        entera = im.convert("RGB")
    cuadros = [
        entera.crop((x := i % columnas * w, y := i // columnas * h, x + w, y + h))
        for i in range(datos["cuadros"])
    ]
    serie = [cuadros[i] for i, _ in datos["orden"]]
    serie[0].save(
        DESTINO / f"{id_}-{n}.webp",
        save_all=True,
        append_images=serie[1:],
        duration=[ms for _, ms in datos["orden"]],
        loop=0,
        quality=CALIDAD,
        method=6,
    )


def main(ids: list[str]) -> None:
    ids = ids or sorted(p.stem for p in (RAIZ / "web" / "dibujos" / "ejercicios").glob("*.js"))
    DESTINO.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as t, ThreadPoolExecutor(6) as hilos:
        tmp = Path(t)
        subprocess.run(["node", str(RAIZ / "scripts" / "dibujos_app.mjs"), t, *ids], check=True)
        trabajos = []
        medidas = json.loads(VISTAS.read_text(encoding="utf-8")) if VISTAS.exists() else {}
        for id_ in ids:
            datos = json.loads((tmp / f"{id_}.json").read_text())
            medidas[id_] = [[v["nombre"], v["w"], v["h"]] for v in datos["vistas"]]
            trabajos += [
                hilos.submit(clip, tmp, id_, n, datos) for n in range(1, len(datos["vistas"]) + 1)
            ]
        for tr in trabajos:
            tr.result()
    VISTAS.write_text(
        json.dumps(dict(sorted(medidas.items())), ensure_ascii=False, indent=1) + "\n",
        encoding="utf-8",
    )
    total = sum(p.stat().st_size for p in DESTINO.glob("*.webp"))
    print(f"{len(trabajos)} clips; la carpeta pesa {total / 1e6:.1f} MB")


if __name__ == "__main__":
    main(sys.argv[1:])
