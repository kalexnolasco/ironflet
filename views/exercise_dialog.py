"""Shared exercise detail dialog — used by Plan and Browse views.

This is the dialog with the most text in the app: three chips, two muscle lines
and a numbered how-to that runs to eight steps for a squat. It was also the one
pinned hardest — a 340 px box with a 320 px paragraph inside it and a 600 px
height — so on any phone narrower than the 420 px it was designed for, the
instructions were cut off mid-word and the Close button sat below the fold.

Nothing here carries a width any more. The box comes from
`shared_ui.dialog_width/height`, which read the real window, and every line
inside takes whatever the box has.
"""

from __future__ import annotations

import flet as ft

from exercise_details import ES_META as _ES_META
from exercise_details import ES_MUSCULO as _ES_MUSCULO
from exercise_details import details_for
from movimiento import Vista, clip_props, props_de, vistas_de
from nombres_es import ejercicio as nombre_es
from tecnica import tecnica_de
from theme import DIBUJO_AYUDA, DIBUJO_FONDO, DIBUJO_PRINCIPAL, DIBUJO_TEXTO, PAPEL, C
from views.shared_ui import dialog_height, dialog_width

#: El equipo que se ve en el dibujo, cuando la base (que va por slug) dice otro.
_EQUIPO = {
    "Cable Lateral Raises": "cable",
    "Incline Barbell Bench Press": "barbell",
    "Machine Lateral Raises": "machine",
    "Machine Row": "machine",
    "Standing Calf Raise": "machine",
}

#: Ceiling for the body, not a size: `dialog_height` cuts it to the window.
_PREFERRED_H = 560
#: The photo's height. Width is the parent's, whatever that turns out to be.
_IMAGE_H = 180


# Presentación en español de los metadatos del Free Exercise DB. Solo capa de
# pantalla: las claves de los datos siguen en inglés (vienen del catálogo), y
# un valor que no esté aquí se muestra tal cual en vez de romper nada. Las dos
# tablas viven en `exercise_details.py`, junto al vocabulario que traducen,
# porque `substitutions.py` escribe las mismas palabras en sus frases y es
# lógica pura: no puede importar de `views/`.


def _media(props: dict, en_movimiento: bool) -> ft.Control:
    """El dibujo en movimiento, con su etiqueta."""
    if not props:
        return ft.Container()
    imagen = ft.Image(
        **props,
        # CONTAIN: el dibujo entero, sin recortar; el papel del dibujo rellena el resto.
        fit=ft.ImageFit.CONTAIN,
        # `float("inf")` is Flet's "fill the parent", which is the opposite of
        # a pinned width: the photo follows the dialog.
        width=float("inf"),
        height=_IMAGE_H,
        # DECODE SMALL: the source is an 850×567 photo and `height` only scales
        # the drawing. No `cache_width`: the width is the dialog's.
        cache_height=_IMAGE_H * 2,
        gapless_playback=True,
        error_content=ft.Icon(ft.Icons.FITNESS_CENTER, color=C.text_muted, size=28),
    )
    capas: list[ft.Control] = [imagen]
    if en_movimiento:
        capas.append(
            ft.Container(
                content=ft.Text(
                    "EN MOVIMIENTO", size=9, weight=ft.FontWeight.W_800, color=C.on_accent
                ),
                bgcolor=C.accent,
                border_radius=999,
                padding=ft.padding.symmetric(horizontal=8, vertical=3),
                left=8,
                bottom=8,
            )
        )
    return ft.Container(
        content=ft.Stack(capas, height=_IMAGE_H),
        bgcolor=PAPEL.bg_page,  # el papel del dibujo, también en el tema oscuro
        border_radius=10,
        clip_behavior=ft.ClipBehavior.ANTI_ALIAS,
    )


def _vista(v: Vista, alto: int) -> ft.Control:
    """Una vista del dibujo, con su nombre («De lado», «De frente»…)."""
    return ft.Container(
        content=ft.Column(
            [
                ft.Image(
                    **props_de(v.ruta),
                    fit=ft.ImageFit.CONTAIN,
                    width=float("inf"),
                    height=alto,
                    gapless_playback=True,
                    error_content=ft.Icon(ft.Icons.FITNESS_CENTER, color=C.text_muted, size=28),
                ),
                ft.Text(v.nombre, size=11, weight=ft.FontWeight.W_700, color=DIBUJO_TEXTO),
            ],
            spacing=2,
            tight=True,
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
        ),
        bgcolor=DIBUJO_FONDO,
        padding=ft.padding.only(left=4, right=4, top=4, bottom=6),
        border_radius=10,
        clip_behavior=ft.ClipBehavior.ANTI_ALIAS,
    )


def _dibujo(vistas: list[Vista]) -> ft.Control:
    """Las dos vistas: juntas si son altas; una debajo de otra si alguna es ancha (tumbado en un banco)."""
    if len(vistas) > 1 and all(v.alto > v.ancho for v in vistas):
        piezas = [_vista(v, 210) for v in vistas]
        for p in piezas:
            p.expand = True
        piezas = [ft.Row(piezas, spacing=6)]
    else:
        piezas = [_vista(v, 190) for v in vistas]
    return ft.Column([*piezas, _leyenda()], spacing=6, tight=True)


def _leyenda() -> ft.Control:
    """Qué quieren decir los dos colores de los músculos."""

    def color(tono: str, dice: str) -> ft.Control:
        return ft.Row(
            [
                ft.Container(width=11, height=11, border_radius=6, bgcolor=tono),
                ft.Text(dice, size=11, color=C.text_secondary, weight=ft.FontWeight.W_600),
            ],
            spacing=5,
            tight=True,
        )

    return ft.Row(
        [color(DIBUJO_PRINCIPAL, "Trabaja más"), color(DIBUJO_AYUDA, "Ayuda")], spacing=14
    )


def _bloque_tecnica(tecnica: tuple[str, list[str]] | None) -> list[ft.Control]:
    """«La clave»: la frase y las tres claves numeradas, en español (tecnica.py)."""
    if not tecnica:
        return []
    frase, claves = tecnica
    filas: list[ft.Control] = []
    for i, c in enumerate(claves, 1):
        filas.append(
            ft.Row(
                [
                    ft.Container(
                        content=ft.Text(
                            str(i), size=10, weight=ft.FontWeight.W_900, color=C.on_accent
                        ),
                        width=20,
                        height=20,
                        border_radius=10,
                        bgcolor=C.accent,
                        alignment=ft.alignment.center,
                    ),
                    # expand: el texto se parte dentro de la fila (trampa 27).
                    ft.Text(c, size=12, weight=ft.FontWeight.W_700, color=C.text, expand=True),
                ],
                spacing=8,
                vertical_alignment=ft.CrossAxisAlignment.CENTER,
            )
        )
    return [
        ft.Container(height=12),
        ft.Text("La clave", size=12, color=C.accent, weight=ft.FontWeight.W_800),
        ft.Container(height=4),
        ft.Text(frase, size=12, color=C.text, weight=ft.FontWeight.W_600),
        ft.Container(height=6),
        *filas,
    ]


def build_exercise_detail(page, key: str) -> ft.AlertDialog | None:
    """The dialog for `key`, or None when there is nothing to show.

    Split out from `open_exercise_detail` so it can be built and measured
    without a running app — the same shape `views/help_dialog.py` uses.
    """
    det = details_for(key)
    if not det:
        return None
    # El dibujo en movimiento, dentro de la APK (movimiento.py): no depende de
    # ninguna descarga.
    vistas = vistas_de(key)
    equipo = _EQUIPO.get(key, det["equipment"])
    clip = {} if vistas else clip_props(key)
    tecnica = tecnica_de(key)

    def chip_item(label: str, value: str) -> ft.Control:
        return ft.Container(
            content=ft.Column(
                [
                    ft.Text(label.upper(), size=9, color=C.text_muted, weight=ft.FontWeight.W_700),
                    ft.Text(value, size=12, color=C.text, weight=ft.FontWeight.W_700),
                ],
                spacing=1,
                tight=True,
            ),
            bgcolor=C.bg_page,
            border=ft.border.all(1, C.border_strong),
            border_radius=8,
            padding=ft.padding.symmetric(horizontal=10, vertical=6),
        )

    muscles_primary = ", ".join(_ES_MUSCULO.get(m, m) for m in det["primary"]) or "—"
    muscles_secondary = ", ".join(_ES_MUSCULO.get(m, m) for m in det["secondary"]) or "—"

    chips_row = ft.Row(
        [
            chip_item("Equipo", _ES_META.get(equipo, equipo) or "—"),
            chip_item("Nivel", _ES_META.get(det["level"], det["level"]) or "—"),
            chip_item("Tipo", _ES_META.get(det["mechanic"], det["mechanic"]) or "—"),
        ],
        spacing=6,
        wrap=True,
        run_spacing=6,
    )

    # El paso a paso del Free Exercise DB está en inglés. Con «La clave» en
    # español (todos los ejercicios de las rutinas) sobra; sin ella, es lo
    # único que hay y se avisa del idioma.
    instructions_list = [] if tecnica else (det.get("instructions") or [])
    pasos: list[ft.Control] = []
    if instructions_list:
        pasos = [
            ft.Container(height=12),
            ft.Text("Paso a paso (en inglés)", size=12, color=C.accent, weight=ft.FontWeight.W_800),
            ft.Container(height=6),
            # Sin ancho fijo: es el texto más largo de la app y uno fijo lo cortaba.
            ft.Text(
                "\n\n".join(f"{i + 1}.  {s}" for i, s in enumerate(instructions_list)),
                size=11,
                color=C.text,
            ),
        ]

    body = ft.Column(
        [
            _dibujo(vistas) if vistas else _media(clip, en_movimiento=bool(clip)),
            *_bloque_tecnica(tecnica),
            ft.Container(height=12),
            ft.Text(
                "Principal: ",
                size=11,
                color=C.accent,
                weight=ft.FontWeight.W_700,
                spans=[
                    ft.TextSpan(
                        muscles_primary, ft.TextStyle(color=C.text, weight=ft.FontWeight.W_400)
                    )
                ],
            ),
            ft.Text(
                "Secundario: ",
                size=11,
                color=C.text_secondary,
                weight=ft.FontWeight.W_700,
                spans=[
                    ft.TextSpan(
                        muscles_secondary,
                        ft.TextStyle(color=C.text_secondary, weight=ft.FontWeight.W_400),
                    )
                ],
            ),
            ft.Container(height=10),
            chips_row,
            *pasos,
            ft.Container(height=6),
        ],
        scroll=ft.ScrollMode.AUTO,
        spacing=4,
        horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
    )

    dialog = ft.AlertDialog(
        modal=False,
        bgcolor=C.bg_surface,
        # Trampa 34: el título es lo que se lee, en español; la clave inglesa
        # (la del historial) queda debajo, pequeña, para quien la busque.
        title=ft.Column(
            [
                ft.Text(nombre_es(key), size=16, weight=ft.FontWeight.W_900, color=C.text),
                ft.Text(key, size=10, color=C.text_muted, weight=ft.FontWeight.W_600),
            ],
            spacing=2,
            tight=True,
        ),
        content=ft.Container(
            content=body,
            width=dialog_width(page),
            height=dialog_height(page, _PREFERRED_H),
            alignment=ft.alignment.top_left,
        ),
        actions=[
            ft.TextButton(
                "Cerrar",
                on_click=lambda _: page.close(dialog),
                style=ft.ButtonStyle(color=C.accent),
            ),
        ],
        actions_alignment=ft.MainAxisAlignment.END,
    )
    return dialog


def open_exercise_detail(page: ft.Page, key: str) -> None:
    dialog = build_exercise_detail(page, key)
    if dialog is not None:
        page.open(dialog)
