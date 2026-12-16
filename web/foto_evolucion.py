"""Prepara una foto para la sección «Mi evolución»: la gira bien, la deja en 1080 px y le quita los metadatos
(las del móvil llevan el sitio exacto donde se hicieron).

    .venv/bin/python web/foto_evolucion.py <foto> <nombre-de-salida>     ->  web/evolucion/<nombre>.webp
"""

import sys
from pathlib import Path

from PIL import Image, ImageOps


def prepara(origen: Path, destino: Path) -> None:
    with Image.open(origen) as im:
        limpia = ImageOps.exif_transpose(im).convert("RGB")
    limpia.thumbnail((1080, 1080))
    # Imagen nueva: solo los píxeles, sin EXIF, XMP ni perfil
    sin_datos = Image.new("RGB", limpia.size)
    sin_datos.paste(limpia)
    destino.parent.mkdir(parents=True, exist_ok=True)
    sin_datos.save(destino, "WEBP", quality=82)


if __name__ == "__main__":
    salida = Path(__file__).resolve().parent / "evolucion" / f"{Path(sys.argv[2]).stem}.webp"
    prepara(Path(sys.argv[1]), salida)
    print(salida)
