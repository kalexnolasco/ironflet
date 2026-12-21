"""El ejercicio en movimiento: WebP animados que viajan dentro de la APK.

- `assets/dibujos/<ficha>-1.webp` y `-2.webp`: los dibujos de la web, en dos vistas y con los músculos en color.
  `scripts/dibujos_app.py` los saca de `web/dibujos/`. `claves.json` dice qué ficha es cada ejercicio (la web lee el
  mismo fichero) y `vistas.json`, cómo se llama y cuánto mide cada vista.
- `assets/movimiento/<slug>.webp`: el muñeco de líneas (`scripts/dibujar_ejercicios.py`), solo para los ejercicios que
  todavía no tienen dibujo.

Todo es nuestro y no se descarga nada. Estas carpetas **no** están en `app.exclude`.

Se pintan en base64: es lo que está verificado que Android dibuja (una URL relativa a assets no se resuelve en la APK,
trampa 10). Flutter anima el WebP solo.
"""

from __future__ import annotations

import base64
import json
from functools import lru_cache
from pathlib import Path
from typing import NamedTuple

from exercise_images import EXERCISE_IMAGE

DIR = Path(__file__).resolve().parent / "assets" / "movimiento"
DIBUJOS = DIR.parent / "dibujos"

#: Nombre canónico en inglés → ficha del dibujo.
CLAVES: dict[str, str] = json.loads((DIBUJOS / "claves.json").read_text(encoding="utf-8"))
_VISTAS: dict[str, list] = json.loads((DIBUJOS / "vistas.json").read_text(encoding="utf-8"))
# «Dips» y «Parallel Bar Dips» son el mismo movimiento con dos nombres: comparten slug, y por él, el dibujo.
_POR_SLUG = {EXERCISE_IMAGE[k]: f for k, f in reversed(CLAVES.items()) if k in EXERCISE_IMAGE}


class Vista(NamedTuple):
    ruta: Path
    nombre: str
    ancho: int
    alto: int


def ficha_de(key: str) -> str | None:
    """La ficha del dibujo de `key`, o None si no tiene."""
    return CLAVES.get(key) or _POR_SLUG.get(EXERCISE_IMAGE.get(key, ""))


def vistas_de(key: str) -> list[Vista]:
    """Las vistas dibujadas de `key`, la principal primero; vacía si no tiene dibujo."""
    ficha = ficha_de(key)
    return [
        Vista(DIBUJOS / f"{ficha}-{n}.webp", *v) for n, v in enumerate(_VISTAS.get(ficha, []), 1)
    ]


def ruta_clip(key: str) -> Path | None:
    """El clip principal de `key` (nombre canónico en inglés): su dibujo o, si no hay, el muñeco de líneas."""
    vistas = vistas_de(key)
    slug = EXERCISE_IMAGE.get(key)
    p = vistas[0].ruta if vistas else DIR / f"{slug}.webp" if slug else None
    return p if p and p.is_file() else None


@lru_cache(maxsize=8)
def _b64(ruta: str) -> str:
    return base64.b64encode(Path(ruta).read_bytes()).decode("ascii")


def props_de(ruta: Path) -> dict:
    """kwargs de `ft.Image` para un clip."""
    return {"src_base64": _b64(str(ruta))}


def clip_props(key: str) -> dict:
    """kwargs de `ft.Image` para el clip principal de `key`, o `{}` si no hay clip."""
    p = ruta_clip(key)
    return props_de(p) if p else {}
