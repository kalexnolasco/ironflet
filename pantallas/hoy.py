"""Hoy: qué toca, un botón para empezar y cómo va la semana."""

from __future__ import annotations

from datetime import date, timedelta

import flet as ft

import nombres_es
import sesion as S
from data import active_routine
from dates import DAYS, MONTHS
from exercises import exercise_key
from pantallas.comun import vacio
from theme import (
    MARCO,
    C,
    Radius,
    boton,
    card,
    etiqueta,
    logo,
    mono,
    pildora,
    texto,
    titulo,
)
from videos_tiktok import video_de
from views.shared_ui import plural

_LETRAS = ["L", "M", "X", "J", "V", "S", "D"]


def _fecha_larga(d: date) -> str:
    return f"{DAYS[d.weekday()]} {d.day} {MONTHS[d.month - 1]}".upper()


class Hoy:
    def __init__(self, app):
        self.app = app
        self.dia_elegido: int | None = None  # None = el que toca

    def al_mostrar(self):
        self.dia_elegido = None

    def atras(self) -> bool:
        return False

    # ── datos ──
    def _semana(self) -> tuple[set[int], int, float]:
        """(días de esta semana con entreno, sesiones, volumen) — lunes a domingo."""
        hoy = date.today()
        lunes = hoy - timedelta(days=hoy.weekday())
        dias: set[int] = set()
        volumen = 0.0
        try:
            filas = self.app.store.get_all()
        except Exception:
            filas = []
        for w in filas:
            try:
                d = date.fromisoformat(w.date)
            except ValueError:
                continue
            if lunes <= d <= hoy:
                dias.add(d.weekday())
                for x in w.sets or []:
                    if isinstance(x, dict) and x.get("type") != "warmup":
                        volumen += float(x.get("weight") or 0) * float(x.get("reps") or 0)
        return dias, len(dias), volumen

    # ── piezas ──
    def _en_curso(self, ses: S.Sesion) -> ft.Control:
        return ft.Container(
            content=ft.Column(
                [
                    etiqueta("Entreno en curso", color=C.on_signal),
                    titulo(nombres_es.dia(ses.dia), size=22, color=C.on_signal),
                    mono(
                        f"{ses.series_hechas}/{plural(ses.series_totales, 'serie')} · {ses.minutos()} min",
                        size=12,
                        color=C.on_signal,
                    ),
                    ft.Container(height=4),
                    boton(
                        "Seguir entrenando",
                        lambda _: self.app.ir("entreno"),
                        tipo="tinta",
                        icon=ft.Icons.PLAY_ARROW_ROUNDED,
                    ),
                ],
                spacing=4,
                tight=True,
            ),
            bgcolor=C.signal,
            border=ft.border.all(MARCO, C.border_strong),
            border_radius=Radius.md,
            padding=16,
        )

    def _hecho_hoy(self, fase_id: int, dias, i: int) -> ft.Control:
        """Hoy ya está: lo que hiciste, y la puerta para añadir algo más."""
        series, kg = 0, 0.0
        try:
            filas = self.app.store.get_workouts_on(date.today().isoformat())
        except Exception:
            filas = []
        for w in filas:
            for x in w.sets or []:
                if isinstance(x, dict) and x.get("type") != "warmup":
                    series += 1
                    kg += float(x.get("weight") or 0) * float(x.get("reps") or 0)
        return ft.Container(
            content=ft.Column(
                [
                    ft.Row(
                        [
                            etiqueta("Hoy ya entrenaste", color=C.text),
                            ft.Icon(ft.Icons.CHECK_CIRCLE_ROUNDED, color=C.accent, size=18),
                        ],
                        spacing=6,
                    ),
                    titulo(f"Día {i + 1} · {nombres_es.dia(dias[i].name)}", size=20),
                    mono(
                        f"{plural(series, 'serie')} · {kg:,.0f} kg".replace(",", "."),
                        size=12,
                        color=C.text_secondary,
                    ),
                    ft.Container(height=2),
                    boton(
                        "Añadir series a hoy",
                        lambda _: self.app.empezar(fase_id, i),
                        tipo="hueco",
                        icon=ft.Icons.ADD_ROUNDED,
                    ),
                ],
                spacing=4,
                tight=True,
            ),
            bgcolor=C.accent_soft,
            border=ft.border.all(MARCO, C.border_strong),
            border_radius=Radius.md,
            padding=16,
        )

    def _tarjeta_dia(
        self, fase_id: int, dias, idx: int, toca: int, hecho_hoy: bool = False
    ) -> ft.Control:
        rutina = active_routine()
        fase = next((p for p in rutina.phases if p.id == fase_id), None)
        dia = dias[idx]
        filas = []
        for n, raw in enumerate(dia.exercises, 1):
            filas.append(
                ft.Row(
                    [
                        mono(f"{n:02d}", size=11, color=C.text_muted),
                        texto(
                            nombres_es.ejercicio(exercise_key(raw)),
                            size=14,
                            expand=True,
                            max_lines=1,
                            overflow=ft.TextOverflow.ELLIPSIS,
                        ),
                    ],
                    spacing=10,
                )
            )
        if idx != toca:
            cab = "Has elegido"
        elif hecho_hoy:
            cab = "Próximo entreno"
        else:
            cab = "Hoy toca"
        piezas: list[ft.Control] = [
            ft.Row(
                [
                    etiqueta(cab, color=C.accent),
                    ft.Container(expand=True),
                    pildora(f"FASE {fase_id}", bg=C.signal, color=C.on_signal),
                ]
            ),
            titulo(f"Día {idx + 1} · {nombres_es.dia(dia.name)}", size=26),
        ]
        if fase is not None:
            linea = [S.semana_del_plan(self.app.store, rutina), fase.name, fase.scheme]
            piezas.append(
                mono(" · ".join(filter(None, linea)), size=11, color=C.text_muted, max_lines=2)
            )
        piezas += [ft.Container(height=6), *filas, ft.Container(height=10)]
        piezas.append(
            boton(
                "Empezar entreno",
                lambda _: self.app.empezar(fase_id, idx),
                icon=ft.Icons.PLAY_ARROW_ROUNDED,
            )
        )
        # Elegir otro día de la fase
        if len(dias) > 1:
            chips = []
            for i, d in enumerate(dias):
                activo = i == idx
                chips.append(
                    ft.Container(
                        content=mono(
                            f"D{i + 1}", size=12, bold=True, color=C.on_accent if activo else C.text
                        ),
                        bgcolor=C.accent if activo else C.bg_surface,
                        border=ft.border.all(MARCO, C.border_strong),
                        border_radius=Radius.md,
                        width=48,
                        height=40,
                        alignment=ft.alignment.center,
                        on_click=lambda _, i=i: self._elegir(i),
                        ink=True,
                        tooltip=nombres_es.dia(d.name),
                    )
                )
            piezas += [
                ft.Container(height=6),
                etiqueta("¿Otro día?"),
                ft.Row(chips, spacing=8, wrap=True),
            ]
        url = video_de(active_routine().id, fase_id, idx + 1)
        if url:
            piezas.append(
                ft.TextButton(
                    "▶  Mira este día en TikTok",
                    on_click=lambda _: self.app.page.launch_url(url),
                    style=ft.ButtonStyle(color=C.accent),
                )
            )
        return card(ft.Column(piezas, spacing=6, tight=True), padding=18)

    def _elegir(self, i: int):
        self.dia_elegido = i
        self.app.refrescar()

    def _tira_semana(self, dias_hechos: set[int]) -> ft.Control:
        hoy = date.today().weekday()
        celdas = []
        for i, letra in enumerate(_LETRAS):
            hecho = i in dias_hechos
            es_hoy = i == hoy
            celdas.append(
                ft.Container(
                    content=ft.Column(
                        [
                            mono(
                                letra,
                                size=11,
                                bold=True,
                                color=C.on_accent if hecho else (C.on_signal if es_hoy else C.text),
                            ),
                            ft.Icon(
                                ft.Icons.CHECK_ROUNDED if hecho else None,
                                size=14,
                                color=C.on_accent,
                            )
                            if hecho
                            else ft.Container(height=14),
                        ],
                        spacing=0,
                        horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                        tight=True,
                    ),
                    expand=True,
                    height=52,
                    alignment=ft.alignment.center,
                    bgcolor=C.accent if hecho else (C.signal if es_hoy else C.bg_surface),
                    border=ft.border.all(MARCO, C.border_strong),
                    border_radius=Radius.md,
                )
            )
        return ft.Row(celdas, spacing=5)

    def _cifra(self, valor: str, nombre: str) -> ft.Control:
        return card(
            ft.Column(
                [titulo(valor, size=24), etiqueta(nombre)],
                spacing=0,
                tight=True,
            ),
            padding=12,
            expand=True,
        )

    def build(self) -> ft.Control:
        store = self.app.store
        rutina = active_routine()
        fase_id = S.fase_actual(store, rutina)
        dias = rutina.days_for_phase(fase_id)
        hoy = date.today()

        cuerpo: list[ft.Control] = [
            ft.Row(
                [
                    logo(30),
                    ft.Container(expand=True),
                    mono(_fecha_larga(hoy), size=11, color=C.text_muted),
                ],
                vertical_alignment=ft.CrossAxisAlignment.CENTER,
            ),
            ft.Container(height=4),
        ]
        ses = self.app.sesion
        if ses is not None:
            cuerpo.append(self._en_curso(ses))

        if not dias:
            cuerpo.append(
                vacio(
                    ft.Icons.EVENT_BUSY,
                    "Esta fase no tiene días",
                    "Elige otra fase o rutina en Plan.",
                )
            )
        else:
            toca = S.dia_siguiente(store, fase_id, rutina)
            idx = self.dia_elegido if self.dia_elegido is not None else toca
            idx = max(0, min(idx, len(dias) - 1))
            hecho = S.hecho_hoy(store, fase_id, rutina) if ses is None else None
            if hecho is not None:
                cuerpo.append(self._hecho_hoy(fase_id, dias, hecho))
            if ses is None:
                cuerpo.append(self._tarjeta_dia(fase_id, dias, idx, toca, hecho is not None))

        cuerpo.append(
            boton(
                "¿Qué máquina es?",
                lambda _: self.app.pantallas["maquinas"].abrir("hoy"),
                tipo="hueco",
                icon=ft.Icons.PHOTO_CAMERA_OUTLINED,
                alto=46,
            )
        )

        hechos, sesiones, volumen = self._semana()
        try:
            racha = store.get_streak()
        except Exception:
            racha = 0
        vol_txt = (
            f"{volumen / 1000:.1f}".replace(".", ",") + " t"
            if volumen >= 1000
            else f"{volumen:.0f} kg"
        )
        cuerpo += [
            ft.Container(height=4),
            etiqueta("Tu semana"),
            self._tira_semana(hechos),
            ft.Row(
                [
                    self._cifra(str(sesiones), "entrenos"),
                    self._cifra(f"{racha} sem", "racha"),
                    self._cifra(vol_txt, "levantado"),
                ],
                spacing=8,
                vertical_alignment=ft.CrossAxisAlignment.START,
            ),
            ft.Container(height=4),
            mono(f"{rutina.name} · {rutina.description}", size=10, color=C.text_muted),
            ft.Container(height=12),
        ]
        return ft.Column(cuerpo, spacing=10, scroll=ft.ScrollMode.AUTO, expand=True)
