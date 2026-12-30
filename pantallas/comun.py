"""Piezas que comparten las pantallas: avisos, confirmaciones y cabeceras."""

from __future__ import annotations

import contextlib
from collections.abc import Callable
from typing import Any

import flet as ft

from theme import MARCO, C, Radius, boton, mono, texto, titulo
from views.shared_ui import dialog_width


def aviso(page: ft.Page, mensaje: str, *, tipo: str = "info", segundos: float = 2.5) -> None:
    """Un aviso abajo: tinta para lo normal, rojo para un error, verde para lo hecho."""
    fondo, letra = {
        "info": (C.text, C.bg_page),
        "ok": (C.accent, C.on_accent),
        "error": (C.danger, C.on_danger),
        "señal": (C.signal, C.on_signal),
    }.get(tipo, (C.text, C.bg_page))
    barra = ft.SnackBar(
        content=ft.Text(mensaje, color=letra, size=14, font_family="Texto"),
        bgcolor=fondo,
        duration=int(segundos * 1000),
        behavior=ft.SnackBarBehavior.FLOATING,
        shape=ft.RoundedRectangleBorder(radius=Radius.md),
    )
    with contextlib.suppress(Exception):
        page.open(barra)


def confirmar(
    page: ft.Page,
    titulo_txt: str,
    cuerpo: str,
    si: str,
    al_si: Callable[[], Any],
    *,
    peligro: bool = False,
    no: str = "Cancelar",
) -> ft.AlertDialog:
    """Un diálogo de sí/no con los botones de la casa."""

    def cerrar(_=None):
        page.close(dlg)

    def aceptar(_):
        page.close(dlg)
        al_si()

    dlg = ft.AlertDialog(
        modal=True,
        bgcolor=C.bg_surface,
        shape=ft.RoundedRectangleBorder(radius=Radius.md),
        title=titulo(titulo_txt, size=20),
        content=ft.Container(
            texto(cuerpo, size=14, color=C.text_secondary), width=dialog_width(page)
        ),
        actions=[
            ft.Row(
                [
                    boton(no, cerrar, tipo="hueco", expand=True, alto=46),
                    boton(
                        si, aceptar, tipo="peligro" if peligro else "verde", expand=True, alto=46
                    ),
                ],
                spacing=10,
            )
        ],
    )
    page.open(dlg)
    return dlg


def cabecera(
    titulo_txt: str,
    *,
    sub: str | None = None,
    atras: Callable | None = None,
    derecha: ft.Control | None = None,
) -> ft.Control:
    """La cabecera de una pantalla: (atrás) título grande, subtítulo mono, (algo a la derecha)."""
    izq: list[ft.Control] = []
    if atras is not None:
        izq.append(
            ft.Container(
                content=ft.Icon(ft.Icons.ARROW_BACK, size=22, color=C.text),
                width=44,
                height=44,
                border=ft.border.all(MARCO, C.border_strong),
                border_radius=Radius.md,
                bgcolor=C.bg_surface,
                alignment=ft.alignment.center,
                on_click=lambda _: atras(),
                ink=True,
            )
        )
    bloque = ft.Column(
        [titulo(titulo_txt, size=28)] + ([mono(sub, size=11, color=C.text_muted)] if sub else []),
        spacing=0,
        tight=True,
        expand=True,
    )
    fila = izq + [bloque] + ([derecha] if derecha is not None else [])
    return ft.Row(fila, spacing=12, vertical_alignment=ft.CrossAxisAlignment.CENTER)


def vacio(icono: str, titulo_txt: str, cuerpo: str, accion: ft.Control | None = None) -> ft.Control:
    """Lo que se ve cuando todavía no hay nada (historial vacío…)."""
    hijos: list[ft.Control] = [
        ft.Container(
            content=ft.Icon(icono, size=34, color=C.on_signal),
            width=72,
            height=72,
            bgcolor=C.signal,
            border=ft.border.all(MARCO, C.border_strong),
            border_radius=Radius.md,
            alignment=ft.alignment.center,
        ),
        titulo(titulo_txt, size=20, text_align=ft.TextAlign.CENTER),
        texto(cuerpo, size=14, color=C.text_secondary, text_align=ft.TextAlign.CENTER),
    ]
    if accion is not None:
        hijos.append(accion)
    return ft.Container(
        content=ft.Column(hijos, spacing=12, horizontal_alignment=ft.CrossAxisAlignment.CENTER),
        padding=ft.padding.symmetric(vertical=40, horizontal=12),
        alignment=ft.alignment.center,
    )


def separador() -> ft.Control:
    return ft.Container(height=1, bgcolor=C.border)


def barras(valores: list[float], fmt: Callable[[float], str], alto: int = 140) -> ft.Control:
    """Una barra por valor, la última en amarillo. Pone la cifra en la última, la más alta y la más baja."""
    top, bajo = max(valores), min(valores)
    suelo = max(0.0, bajo - (top - bajo) * 0.6 - 1)
    columnas = []
    for k, v in enumerate(valores):
        ultimo = k == len(valores) - 1
        columnas.append(
            ft.Column(
                [
                    mono(fmt(v), size=8, color=C.text_muted, no_wrap=True)
                    if ultimo or v in (top, bajo)
                    else ft.Container(height=10),
                    ft.Container(
                        height=12 + (alto - 12) * ((v - suelo) / max(top - suelo, 0.01)),
                        bgcolor=C.signal if ultimo else C.accent,
                        border=ft.border.all(1.5, C.border_strong),
                        border_radius=ft.border_radius.only(top_left=4, top_right=4),
                    ),
                ],
                spacing=2,
                alignment=ft.MainAxisAlignment.END,
                horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
                width=24,
            )
        )
    return ft.Container(
        content=ft.Row(
            columnas,
            spacing=5,
            vertical_alignment=ft.CrossAxisAlignment.END,
            scroll=ft.ScrollMode.AUTO,
        ),
        height=alto + 16,
    )
