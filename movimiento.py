"""El ejercicio en movimiento: un WebP animado por ejercicio, dentro de la APK.

Los 70 ejercicios de las rutinas incluidas tienen un clip corto (ida y vuelta = una repetición): un muñeco de
líneas dibujado por nosotros con `scripts/dibujar_ejercicios.py`, en la tinta y el verde de la app. No hay fotos de
terceros. Pesan unos 2 MB en total (300 × 210 px), viajan en `assets/movimiento/<slug>.webp` (esta carpeta **no**
está en `app.exclude`) y no se descarga nada.

Se pintan en base64, igual que las fotos en la APK: es lo que está verificado que Android dibuja (una URL relativa
a assets no se resuelve en la APK, trampa 10). Flutter anima el WebP solo.
"""

from __future__ import annotations

import base64
from functools import lru_cache
from pathlib import Path

DIR = Path(__file__).resolve().parent / "assets" / "movimiento"


def ruta_clip(key: str) -> Path | None:
    """El fichero del clip del ejercicio `key` (nombre canónico en inglés), o None si no tiene."""
    from exercise_images import EXERCISE_IMAGE

    slug = EXERCISE_IMAGE.get(key)
    if not slug:
        return None
    p = DIR / f"{slug}.webp"
    return p if p.is_file() else None


@lru_cache(maxsize=8)
def _b64(ruta: str) -> str:
    return base64.b64encode(Path(ruta).read_bytes()).decode("ascii")


def clip_props(key: str) -> dict:
    """kwargs de `ft.Image` para el clip de `key` (`{"src_base64": ...}`), o `{}` si no hay clip."""
    p = ruta_clip(key)
    return {"src_base64": _b64(str(p))} if p else {}
