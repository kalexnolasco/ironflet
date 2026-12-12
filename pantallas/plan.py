"""Plan: la rutina entera, fase a fase, y desde aquí entrenar cualquier día."""

from __future__ import annotations

import flet as ft

import nombres_es
import sesion as S
from data import active_routine
from exercises import exercise_key
from movimiento import ruta_clip
from progression import parse_scheme
from set_types import describir_descanso, describir_esquema
from theme import MARCO, C, Radius, boton, card, etiqueta, mono, pildora, texto, titulo
from videos_tiktok import video_de
from views.exercise_dialog import open_exercise_detail


class Plan:
    def __init__(self, app):
        self.app = app
        self.fase_vista: int | None = None  # la fase que se está mirando

    def al_mostrar(self):
        self.fase_vista = None

    def atras(self) -> bool:
        return False

    def _ver(self, fid: int):
        self.fase_vista = fid
        self.app.refrescar()

    def _fijar(self, fid: int):
        S.fijar_fase(self.app.store, fid)
        self.app.refrescar()

    def _tira_fases(self, rutina, vista: int, actual: int) -> ft.Control:
        chips = []
        for p in rutina.phases:
            activo = p.id == vista
            chips.append(
                ft.Container(
                    content=ft.Column(
                        [
                            mono(
                                f"F{p.id}",
                                size=13,
                                bold=True,
                                color=C.on_signal if activo else C.text,
                            ),
                            mono(
                                "AQUÍ" if p.id == actual else f"S{p.weeks}",
                                size=9,
                                color=C.on_signal if activo else C.text_muted,
                            ),
                        ],
                        spacing=0,
                        tight=True,
                        horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                    ),
                    width=58,
                    height=54,
                    bgcolor=C.signal
                    if activo
                    else (C.accent_soft if p.id == actual else C.bg_surface),
                    border=ft.border.all(MARCO, C.border_strong),
                    border_radius=Radius.md,
                    alignment=ft.alignment.center,
                    on_click=lambda _, f=p.id: self._ver(f),
                    ink=True,
                )
            )
        return ft.Row(chips, spacing=6, scroll=ft.ScrollMode.AUTO)

    def _dia(self, rutina, fase, n: int, dia) -> ft.Control:
        filas = []
        for k, raw in enumerate(dia.exercises, 1):
            clave = exercise_key(raw)
            esquema = parse_scheme(raw, fase.scheme)
            filas.append(
                ft.Container(
                    content=ft.Row(
                        [
                            mono(f"{k:02d}", size=11, color=C.text_muted),
                            texto(nombres_es.ejercicio(clave), size=14, expand=True, max_lines=2),
                            mono(
                                esquema.label() if esquema.is_known() else "",
                                size=11,
                                color=C.text_secondary,
                            ),
                            ft.Icon(
                                ft.Icons.PLAY_CIRCLE_OUTLINE
                                if ruta_clip(clave)
                                else ft.Icons.INFO_OUTLINE,
                                size=18,
                                color=C.accent,
                            ),
                        ],
                        spacing=8,
                        vertical_alignment=ft.CrossAxisAlignment.CENTER,
                    ),
                    padding=ft.padding.symmetric(vertical=7),
                    on_click=lambda _, c=clave: open_exercise_detail(self.app.page, c),
                    ink=True,
                )
            )
        piezas: list[ft.Control] = [
            ft.Row(
                [
                    titulo(f"Día {n + 1}", size=20),
                    texto(nombres_es.dia(dia.name), size=15, color=C.text_secondary, expand=True),
                ],
                vertical_alignment=ft.CrossAxisAlignment.END,
            ),
            *filas,
            ft.Container(height=4),
            boton(
                f"Entrenar el día {n + 1}",
                lambda _: self.app.empezar(fase.id, n),
                icon=ft.Icons.PLAY_ARROW_ROUNDED,
                alto=46,
            ),
        ]
        url = video_de(rutina.id, fase.id, n + 1)
        if url:
            piezas.append(
                boton(
                    "Mira el día en TikTok",
                    lambda _: self.app.page.launch_url(url),
                    tipo="hueco",
                    icon=ft.Icons.SMART_DISPLAY_OUTLINED,
                    alto=42,
                )
            )
        return card(ft.Column(piezas, spacing=2, tight=True), padding=16)

    def build(self) -> ft.Control:
        rutina = active_routine()
        actual = S.fase_actual(self.app.store, rutina)
        vista = self.fase_vista or actual
        fase = next((p for p in rutina.phases if p.id == vista), rutina.phases[0])
        dias = rutina.days_for_phase(fase.id)
        manual = bool(self.app.store.get_pref(S.FASE_PREF))

        info = card(
            ft.Column(
                [
                    ft.Row(
                        [
                            etiqueta(f"Fase {fase.id} · semanas {fase.weeks}", color=C.accent),
                            ft.Container(expand=True),
                            pildora("ESTÁS AQUÍ", bg=C.signal, color=C.on_signal)
                            if fase.id == actual
                            else ft.Container(),
                        ]
                    ),
                    titulo(fase.name, size=24),
                    texto(fase.subtitle, size=14, color=C.text_secondary),
                    ft.Container(height=4),
                    ft.Row(
                        [
                            ft.Column(
                                [
                                    etiqueta("Series"),
                                    mono(describir_esquema(fase.scheme), size=12, bold=True),
                                ],
                                spacing=2,
                                tight=True,
                                expand=True,
                            ),
                            ft.Column(
                                [
                                    etiqueta("Descanso"),
                                    mono(describir_descanso(fase.rest), size=12, bold=True),
                                ],
                                spacing=2,
                                tight=True,
                                expand=True,
                            ),
                        ],
                        vertical_alignment=ft.CrossAxisAlignment.START,
                    ),
                    texto(fase.notes, size=13, color=C.text_secondary)
                    if fase.notes
                    else ft.Container(),
                    ft.Container(height=4),
                    boton(
                        "Estoy en esta fase",
                        lambda _: self._fijar(fase.id),
                        tipo="hueco",
                        alto=42,
                        icon=ft.Icons.FLAG_OUTLINED,
                    )
                    if fase.id != actual
                    else (
                        mono(
                            "Fijada a mano · toca otra fase para cambiar"
                            if manual
                            else "Calculada por las semanas desde tu primer entreno",
                            size=10,
                            color=C.text_muted,
                        )
                    ),
                ],
                spacing=4,
                tight=True,
            ),
            padding=16,
        )
        cuerpo: list[ft.Control] = [
            ft.Column(
                [
                    titulo("Plan", size=30),
                    mono(f"{rutina.name} · {rutina.description}", size=11, color=C.text_muted),
                ],
                spacing=0,
            ),
            self._tira_fases(rutina, fase.id, actual),
            info,
            etiqueta(f"Los {len(dias)} días de la fase {fase.id}"),
            *[self._dia(rutina, fase, n, d) for n, d in enumerate(dias)],
            ft.Container(height=12),
        ]
        return ft.Column(cuerpo, spacing=12, scroll=ft.ScrollMode.AUTO, expand=True)
