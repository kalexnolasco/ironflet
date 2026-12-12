"""El contraste es corrección, no gusto: cada pareja texto/fondo pasa WCAG AA.

Y el estilo es el de los vídeos de @alex.nolasc: hoja `#f3f4f1`, tinta
`#0b0f0c`, verde `#0b7a3e`, amarillo señal `#f7c948`. Si alguien «mejora» un
tono, estos tests dicen si se sigue leyendo en el gimnasio.
"""

from __future__ import annotations

import re
from pathlib import Path

import pytest

import theme
from theme import PAPEL, TINTA, C, Palette, palette_for, set_palette

MIN_TEXTO = 4.5
MIN_GRANDE = 3.0
RAIZ = Path(__file__).resolve().parent.parent


def luminancia(hex_color: str) -> float:
    h = hex_color.lstrip("#")

    def canal(v: str) -> float:
        x = int(v, 16) / 255
        return x / 12.92 if x <= 0.03928 else ((x + 0.055) / 1.055) ** 2.4

    r, g, b = canal(h[0:2]), canal(h[2:4]), canal(h[4:6])
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contraste(a: str, b: str) -> float:
    la, lb = luminancia(a), luminancia(b)
    return (max(la, lb) + 0.05) / (min(la, lb) + 0.05)


def pares(p: Palette):
    out = []
    for fondo_n, fondo in (
        ("page", p.bg_page),
        ("surface", p.bg_surface),
        ("sunken", p.bg_sunken),
        ("nav", p.bg_nav),
    ):
        for txt_n, txt in (
            ("text", p.text),
            ("secondary", p.text_secondary),
            ("muted", p.text_muted),
        ):
            out.append((f"{txt_n} sobre {fondo_n}", txt, fondo, MIN_TEXTO))
    for fondo_n, fondo in (("page", p.bg_page), ("surface", p.bg_surface)):
        out.append((f"accent sobre {fondo_n}", p.accent, fondo, MIN_TEXTO))
        out.append((f"danger sobre {fondo_n}", p.danger, fondo, MIN_TEXTO))
    out += [
        ("on_accent sobre accent", p.on_accent, p.accent, MIN_TEXTO),
        ("on_signal sobre signal", p.on_signal, p.signal, MIN_TEXTO),
        ("on_danger sobre danger", p.on_danger, p.danger, MIN_TEXTO),
        ("text sobre accent_soft", p.text, p.accent_soft, MIN_TEXTO),
        ("marco sobre page", p.border_strong, p.bg_page, MIN_GRANDE),
        ("marco sobre surface", p.border_strong, p.bg_surface, MIN_GRANDE),
    ]
    return out


@pytest.mark.parametrize("paleta", [PAPEL, TINTA], ids=lambda p: p.name)
def test_todo_el_texto_cumple_aa(paleta):
    malos = [
        f"{n}: {contraste(a, b):.2f} < {m}" for n, a, b, m in pares(paleta) if contraste(a, b) < m
    ]
    assert not malos, malos


def test_los_colores_son_los_de_los_videos():
    assert PAPEL.bg_page.lower() == "#f3f4f1"
    assert PAPEL.text.lower() == "#0b0f0c"
    assert PAPEL.accent.lower() == "#0b7a3e"
    assert PAPEL.signal.lower() == "#f7c948"


def test_el_claro_es_el_de_siempre():
    assert theme.DEFAULT_PALETTE is PAPEL
    assert luminancia(PAPEL.bg_page) > 0.8
    assert luminancia(TINTA.bg_page) < 0.05


def test_el_proxy_sigue_a_la_paleta_activa():
    set_palette(TINTA)
    try:
        assert C.bg_page == TINTA.bg_page
    finally:
        set_palette(PAPEL)
    assert C.bg_page == PAPEL.bg_page


def test_un_nombre_desconocido_no_revienta():
    assert palette_for(None) is PAPEL
    assert palette_for("symmetry") is PAPEL
    assert palette_for(" TINTA ") is TINTA


def test_los_helpers_resuelven_el_color_al_llamarlos():
    set_palette(TINTA)
    try:
        b = theme.boton("x")
        assert b.bgcolor == TINTA.accent
        assert theme.card(theme.texto("x")).bgcolor == TINTA.bg_surface
    finally:
        set_palette(PAPEL)


def test_las_fuentes_existen():
    for ruta in theme.FUENTES.values():
        assert (RAIZ / "assets" / ruta).is_file(), ruta


def test_ninguna_pantalla_escribe_un_color():
    """Todo color pasa por `C`; un hex en una pantalla se salta el modo oscuro."""
    for f in list((RAIZ / "pantallas").glob("*.py")) + [RAIZ / "main.py"]:
        assert not re.findall(r"#[0-9A-Fa-f]{6}\b", f.read_text(encoding="utf-8")), f.name
