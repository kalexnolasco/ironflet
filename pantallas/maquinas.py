"""Máquinas: eliges una de la lista y ves todos los ejercicios que se hacen en ella."""

from __future__ import annotations

import contextlib

import flet as ft

import maquinas as M
import nombres_es
import sesion as S
from exercise_details import details_for
from movimiento import clip_props, ficha_de
from pantallas.comun import aviso, cabecera
from theme import (
    DIBUJO_FONDO,
    PAPEL,
    C,
    Radius,
    boton,
    etiqueta,
    icono_boton,
    mono,
    texto,
)
from views.exercise_dialog import open_exercise_detail


class Maquinas:
    def __init__(self, app):
        self.app = app
        #: Desde dónde se abrió, para volver allí. None: por su pestaña, y no hay flecha de atrás.
        self.origen: str | None = None
        self._limpiar()

    def _limpiar(self):
        self.maquina: M.Maquina | None = None
        self.consulta = ""
        self._altura = 0.0  # por dónde iba la lista, para volver al mismo sitio

    # ── entrar y salir ──
    def abrir(self, origen: str):
        """Desde otra pantalla: «atrás» vuelve a ella."""
        self.origen = origen
        self.app.ir("maquinas")

    def al_mostrar(self):
        """Tocar la pestaña, también estando ya dentro, lleva a la lista entera."""
        self._limpiar()

    def al_salir(self):
        self.origen = None
        self._limpiar()

    def atras(self) -> bool:
        if self.maquina is not None:
            self.maquina = None
            self.app.refrescar()
            self._volver_a_su_altura()
            return True
        if self.origen is None:
            return False
        self.app.ir(self.origen)
        return True

    def _al_mover(self, ev):
        self._altura = float(ev.pixels or 0)

    def _volver_a_su_altura(self):
        if self._altura:
            with contextlib.suppress(Exception):
                self.app.zona.content.scroll_to(offset=self._altura, duration=0)

    # ── elegir ──
    def _ver(self, m: M.Maquina):
        self.maquina = m
        self.app.refrescar()

    def _marcar(self, m: M.Maquina, si: bool):
        M.marcar_mia(self.app.store, m.id, si)
        self.app.refrescar()

    def _anadir(self, clave: str):
        ses = self.app.sesion
        if ses is None:
            return
        try:
            k = S.anadir_ejercicio(self.app.store, ses, clave)
        except Exception:
            aviso(self.app.page, "No se pudo añadir el ejercicio.", tipo="error")
            return
        self.app.ir("entreno")
        self.app.pantallas["entreno"]._ir(k)
        aviso(self.app.page, f"Añadido a hoy: {nombres_es.ejercicio(clave)}.", tipo="ok")

    # ── piezas ──
    def _dibujo(self, clave: str | None) -> ft.Control:
        props = clip_props(clave) if clave else {}
        return ft.Container(
            content=ft.Image(**props, fit=ft.ImageFit.CONTAIN)
            if props
            else ft.Icon(ft.Icons.FITNESS_CENTER, color=PAPEL.text_muted),
            width=60,
            height=60,
            bgcolor=DIBUJO_FONDO if clave and ficha_de(clave) else PAPEL.bg_page,
            border=ft.border.all(1.5, C.border_strong),
            border_radius=Radius.sm,
            clip_behavior=ft.ClipBehavior.ANTI_ALIAS,
            alignment=ft.alignment.center,
        )

    def _fila_maquina(self, m: M.Maquina) -> ft.Control:
        con_dibujo = next((e for e in m.ejercicios if ficha_de(e)), None)
        n = len(m.ejercicios)
        return ft.Container(
            content=ft.Row(
                [
                    self._dibujo(con_dibujo),
                    ft.Column(
                        [
                            texto(m.nombre, size=15, weight=ft.FontWeight.W_700, max_lines=2),
                            mono(
                                f"{n} ejercicio{'s' if n > 1 else ''}",
                                size=10,
                                color=C.text_muted,
                            ),
                        ],
                        spacing=2,
                        tight=True,
                        expand=True,
                    ),
                    ft.Icon(ft.Icons.CHEVRON_RIGHT, color=C.text),
                ],
                spacing=12,
            ),
            padding=ft.padding.symmetric(vertical=6),
            on_click=lambda _: self._ver(m),
            ink=True,
        )

    def _fila_ejercicio(self, clave: str) -> ft.Control:
        ficha = bool(details_for(clave))
        fila: list[ft.Control] = [
            self._dibujo(clave),
            ft.Column(
                [
                    texto(
                        nombres_es.ejercicio(clave),
                        size=15,
                        weight=ft.FontWeight.W_700,
                        max_lines=3,
                    ),
                    mono(
                        "Toca para ver cómo se hace" if ficha else "Aún sin dibujo ni técnica",
                        size=10,
                        color=C.text_muted,
                    ),
                ],
                spacing=2,
                tight=True,
                expand=True,
            ),
        ]
        if self.app.sesion is not None:
            fila.append(
                icono_boton(
                    ft.Icons.ADD,
                    lambda _: self._anadir(clave),
                    tooltip="Añadir al entreno de hoy",
                )
            )
        return ft.Container(
            content=ft.Row(fila, spacing=12),
            padding=ft.padding.symmetric(vertical=6),
            on_click=(lambda _: open_exercise_detail(self.app.page, clave)) if ficha else None,
            ink=ficha,
        )

    def _filas(self) -> list[ft.Control]:
        if self.consulta.strip():
            halladas = M.buscar(self.consulta)
            return [self._fila_maquina(m) for m in halladas] or [
                texto("Ninguna máquina con ese nombre.", size=14, color=C.text_secondary)
            ]
        filas: list[ft.Control] = []
        mias = M.mias(self.app.store)
        if mias:
            filas += [etiqueta("En tu gimnasio"), *map(self._fila_maquina, mias)]
        for grupo in M.GRUPOS:
            filas += [etiqueta(grupo)]
            filas += [self._fila_maquina(m) for m in M.MAQUINAS if m.grupo == grupo]
        return filas

    def _buscar(self, texto_buscado: str, lista: ft.Column):
        self.consulta = texto_buscado
        lista.controls = self._filas()
        with contextlib.suppress(Exception):
            lista.update()

    def _detalle(self, m: M.Maquina) -> ft.Control:
        mia = m in M.mias(self.app.store)
        return ft.Column(
            [
                cabecera(m.nombre, sub=m.grupo, atras=self.atras),
                texto(m.pista, size=14, color=C.text_secondary),
                boton(
                    "Está en tu gimnasio" if mia else "Está en mi gimnasio",
                    lambda _: self._marcar(m, not mia),
                    tipo="señal" if mia else "hueco",
                    icon=ft.Icons.CHECK if mia else ft.Icons.ADD_LOCATION_ALT_OUTLINED,
                    alto=44,
                ),
                etiqueta("Qué puedes hacer"),
                *map(self._fila_ejercicio, m.ejercicios),
                ft.Container(height=12),
            ],
            spacing=10,
            scroll=ft.ScrollMode.AUTO,
            expand=True,
        )

    def build(self) -> ft.Control:
        if self.maquina is not None:
            return self._detalle(self.maquina)
        # Nueva en cada pintada (trampa 5) y del buscador que la acompaña, no de `self`: si dos pintadas coinciden,
        # el buscador que se ve actualizaría la lista de la otra.
        lista = ft.Column(self._filas(), spacing=4)
        return ft.Column(
            [
                cabecera(
                    "Máquinas",
                    sub="Elige una y mira qué puedes hacer",
                    atras=self.atras if self.origen else None,
                ),
                ft.TextField(
                    value=self.consulta,
                    hint_text="Busca: prensa, polea, pecho…",
                    on_change=lambda ev: self._buscar(ev.control.value or "", lista),
                    border_color=C.border_strong,
                    border_radius=Radius.md,
                    prefix_icon=ft.Icons.SEARCH,
                ),
                lista,
                ft.Container(height=12),
            ],
            spacing=10,
            scroll=ft.ScrollMode.AUTO,
            on_scroll=self._al_mover,
            on_scroll_interval=100,
            expand=True,
        )
