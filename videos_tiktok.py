"""Los vídeos de las rutinas en TikTok (@alex.nolasc): un vídeo por día de rutina.

Se apuntan a mano cuando se publican (la fuente es tiktok/rutinas/publicados.json del generador de vídeos). Un día
sin vídeo propio enlaza al perfil, donde están las colecciones por rutina. Solo enlaces: la app no habla con TikTok.
"""

from __future__ import annotations

TIKTOK_HANDLE = "@alex.nolasc"
TIKTOK_URL = "https://www.tiktok.com/@alex.nolasc"

#: (id de rutina, id de fase, número de día empezando en 1) → enlace del vídeo.
VIDEOS: dict[tuple[str, int, int], str] = {
    ("cambiatufisico", 1, 1): "https://vm.tiktok.com/ZN8X1Jjd4/",
}


def video_de(rutina: str, fase: int, dia: int) -> str | None:
    """El enlace del vídeo de ese día, o None si aún no está publicado."""
    return VIDEOS.get((rutina, fase, dia))
