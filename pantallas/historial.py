"""Historial: tus entrenos día a día y cada ejercicio con su progreso.

Lo que se ve aquí es exactamente lo que hay en `entrenos`: la sesión escribe
al marcar cada serie, así que si una serie está marcada, está aquí.
"""

from __future__ import annotations

from collections import OrderedDict
from datetime import date

import flet as ft

import analytics
import nombres_es
import sesion as S
from dates import DAYS, MONTHS
from pantallas.comun import aviso, confirmar, vacio
from theme import MARCO, C, Radius, boton, card, etiqueta, mono, pildora, texto, titulo
from views.shared_ui import plural


def _fecha(iso: str) -> str:
    try:
        d = date.fromisoformat(iso)
    except ValueError:
        return iso
    return f"{DAYS[d.weekday()]} {d.day} {MONTHS[d.month - 1]} {d.year}"


def _series_txt(sets: list) -> str:
    partes = []
    for x in sets or []:
        if not isinstance(x, dict):
            continue
        kg = S.leer_peso(x.get("weight"))
        reps = x.get("reps") or 0
        p = f"{S.fmt_peso(kg)}×{reps}" if kg else f"{reps} rep"
        if x.get("type") == "warmup":
            p = "C " + p
        elif x.get("type") == "dropset":
            p += "↓"
        partes.append(p)
    return "  ".join(partes)


def _volumen(sets: list) -> float:
    total = 0.0
    for x in sets or []:
        if isinstance(x, dict) and x.get("type") != "warmup":
            total += float(x.get("weight") or 0) * float(x.get("reps") or 0)
    return total


class Historial:
    def __init__(self, app):
        self.app = app
        self.modo = "dias"  # dias | ejercicios
        self.abiertos: set[str] = set()
        self.ejercicio: str | None = None  # detalle de un ejercicio
        self.busca = ""

    def al_mostrar(self):
        self.ejercicio = None

    def atras(self) -> bool:
        if self.ejercicio is not None:
            self.ejercicio = None
            self.app.refrescar()
            return True
        return False

    def _modo(self, m: str):
        self.modo = m
        self.app.refrescar()

    def _toggle(self, iso: str):
        if iso in self.abiertos:
            self.abiertos.discard(iso)
        else:
            self.abiertos.add(iso)
        self.app.refrescar()

    def _ver_ejercicio(self, clave: str):
        self.ejercicio = clave
        self.app.refrescar()

    def _borrar(self, iso: str, clave: str):
        def si():
            try:
                self.app.store.delete_workout_on(iso, clave)
                if self.app.sesion is not None:
                    S.olvidar(self.app.store, self.app.sesion, iso, clave)
            except Exception:
                aviso(self.app.page, "No se pudo borrar.", tipo="error")
                return
            aviso(self.app.page, "Borrado del historial.")
            self.app.refrescar()

        confirmar(
            self.app.page,
            "¿Borrar este ejercicio?",
            f"{nombres_es.ejercicio(clave)} del {_fecha(iso)}. No se puede deshacer.",
            "Borrar",
            si,
            peligro=True,
        )

    # ── selector ──
    def _selector(self) -> ft.Control:
        def pestaña(m, nombre):
            activo = self.modo == m
            return ft.Container(
                content=mono(nombre, size=12, bold=True, color=C.on_signal if activo else C.text),
                expand=True,
                height=42,
                alignment=ft.alignment.center,
                bgcolor=C.signal if activo else C.bg_surface,
                border=ft.border.all(MARCO, C.border_strong),
                border_radius=Radius.md,
                on_click=lambda _: self._modo(m),
                ink=True,
            )

        return ft.Row(
            [pestaña("dias", "POR DÍAS"), pestaña("ejercicios", "POR EJERCICIO")], spacing=8
        )

    # ── por días ──
    def _dias(self, filas) -> list[ft.Control]:
        por_dia: OrderedDict[str, list] = OrderedDict()
        for w in filas:
            por_dia.setdefault(w.date, []).append(w)
        tarjetas = []
        for iso, ws in list(por_dia.items())[:90]:
            grupos = {w.muscle_group for w in ws if w.muscle_group}
            nombre = " + ".join(nombres_es.dia(g) for g in sorted(grupos)) or "Entreno"
            series = sum(len(w.sets or []) for w in ws)
            vol = sum(_volumen(w.sets) for w in ws)
            abierto = iso in self.abiertos
            detalle: list[ft.Control] = []
            if abierto:
                for w in reversed(ws):
                    detalle.append(
                        ft.Container(
                            content=ft.Row(
                                [
                                    ft.Column(
                                        [
                                            texto(
                                                nombres_es.ejercicio(w.exercise),
                                                size=14,
                                                weight=ft.FontWeight.W_700,
                                            ),
                                            mono(
                                                _series_txt(w.sets), size=12, color=C.text_secondary
                                            ),
                                        ]
                                        + (
                                            [mono(f"Nota: {w.note}", size=10, color=C.text_muted)]
                                            if w.note
                                            else []
                                        ),
                                        spacing=2,
                                        tight=True,
                                        expand=True,
                                    ),
                                    ft.IconButton(
                                        ft.Icons.DELETE_OUTLINE,
                                        icon_size=20,
                                        icon_color=C.text_muted,
                                        tooltip="Borrar del historial",
                                        on_click=lambda _, c=w.exercise, d=iso: self._borrar(d, c),
                                    ),
                                ],
                                vertical_alignment=ft.CrossAxisAlignment.START,
                            ),
                            padding=ft.padding.only(top=8),
                            on_click=lambda _, c=w.exercise: self._ver_ejercicio(c),
                        )
                    )
            tarjetas.append(
                card(
                    ft.Column(
                        [
                            ft.Container(
                                content=ft.Row(
                                    [
                                        ft.Column(
                                            [
                                                etiqueta(_fecha(iso), color=C.accent),
                                                titulo(nombre, size=18, max_lines=2),
                                                mono(
                                                    f"{plural(len(ws), 'ejercicio')} · {plural(series, 'serie')} · "
                                                    f"{vol:,.0f} kg".replace(",", "."),
                                                    size=11,
                                                    color=C.text_muted,
                                                ),
                                            ],
                                            spacing=2,
                                            tight=True,
                                            expand=True,
                                        ),
                                        ft.Icon(
                                            ft.Icons.EXPAND_LESS
                                            if abierto
                                            else ft.Icons.EXPAND_MORE,
                                            color=C.text,
                                        ),
                                    ]
                                ),
                                on_click=lambda _, d=iso: self._toggle(d),
                            ),
                            *detalle,
                        ],
                        spacing=2,
                        tight=True,
                    ),
                    padding=14,
                )
            )
        return tarjetas

    # ── por ejercicio ──
    def _ejercicios(self, filas) -> list[ft.Control]:
        resumen: dict[str, dict] = {}
        for w in filas:
            r = resumen.setdefault(w.exercise, {"veces": 0, "ultima": w.date, "max": 0.0})
            r["veces"] += 1
            for x in w.sets or []:
                if isinstance(x, dict) and x.get("type") != "warmup":
                    r["max"] = max(r["max"], float(x.get("weight") or 0))
        q = self.busca.strip().lower()
        items = sorted(resumen.items(), key=lambda kv: kv[1]["ultima"], reverse=True)
        if q:
            items = [
                kv for kv in items if q in kv[0].lower() or q in nombres_es.ejercicio(kv[0]).lower()
            ]

        def buscar(ev):
            self.busca = ev.control.value or ""
            self.app.refrescar()

        out: list[ft.Control] = [
            ft.TextField(
                value=self.busca,
                hint_text="Buscar ejercicio",
                on_submit=buscar,
                on_blur=buscar,
                prefix_icon=ft.Icons.SEARCH,
                border_radius=Radius.md,
                border_color=C.border_strong,
                border_width=MARCO,
                dense=True,
            ),
        ]
        for clave, r in items:
            out.append(
                ft.Container(
                    content=ft.Row(
                        [
                            ft.Column(
                                [
                                    texto(
                                        nombres_es.ejercicio(clave),
                                        size=15,
                                        weight=ft.FontWeight.W_700,
                                        max_lines=2,
                                    ),
                                    mono(
                                        f"{plural(r['veces'], 'sesión')} · última {_fecha(r['ultima'])}",
                                        size=10,
                                        color=C.text_muted,
                                    ),
                                ],
                                spacing=2,
                                tight=True,
                                expand=True,
                            ),
                            pildora(f"{S.fmt_peso(r['max'])} kg", bg=C.accent_soft),
                            ft.Icon(ft.Icons.CHEVRON_RIGHT, color=C.text),
                        ],
                        spacing=8,
                    ),
                    bgcolor=C.bg_surface,
                    border=ft.border.all(MARCO, C.border_strong),
                    border_radius=Radius.md,
                    padding=12,
                    on_click=lambda _, c=clave: self._ver_ejercicio(c),
                    ink=True,
                )
            )
        return out

    # ── detalle de un ejercicio ──
    def _grafica(self, puntos: list[dict]) -> ft.Control:
        if not puntos:
            return mono("Aún no hay series con peso para dibujar.", size=11, color=C.text_muted)
        if len(puntos) < 2:
            return mono(
                f"{puntos[0]['e1rm']:.0f} kg el primer día. Con la segunda sesión "
                "verás aquí cómo sube.",
                size=11,
                color=C.text_muted,
            )
        puntos = puntos[-12:]
        valores = [p["e1rm"] for p in puntos]
        top, bajo = max(valores), min(valores)
        suelo = max(0.0, bajo - (top - bajo) * 0.6 - 1)
        alto = 140
        barras = []
        for k, p in enumerate(puntos):
            h = 12 + (alto - 12) * ((p["e1rm"] - suelo) / max(top - suelo, 0.01))
            ultimo = k == len(puntos) - 1
            barras.append(
                ft.Column(
                    [
                        mono(f"{p['e1rm']:.0f}", size=8, color=C.text_muted)
                        if ultimo or p["e1rm"] == top
                        else ft.Container(height=10),
                        ft.Container(
                            height=h,
                            bgcolor=C.signal if ultimo else C.accent,
                            border=ft.border.all(1.5, C.border_strong),
                            border_radius=ft.border_radius.only(top_left=4, top_right=4),
                        ),
                    ],
                    spacing=2,
                    alignment=ft.MainAxisAlignment.END,
                    horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
                    width=22,
                )
            )
        return ft.Container(
            content=ft.Row(
                barras,
                spacing=6,
                vertical_alignment=ft.CrossAxisAlignment.END,
                scroll=ft.ScrollMode.AUTO,
            ),
            height=alto + 16,
        )

    def _detalle(self, filas) -> ft.Control:
        clave = self.ejercicio
        mias = [w for w in filas if w.exercise == clave]
        prs = analytics.personal_records(mias, clave)
        puntos = analytics.e1rm_progression(mias, clave)

        def cifra(valor, nombre, cuando):
            return card(
                ft.Column(
                    [
                        titulo(valor, size=20),
                        etiqueta(nombre),
                        mono(cuando, size=9, color=C.text_muted),
                    ],
                    spacing=0,
                    tight=True,
                ),
                padding=10,
                expand=True,
            )

        cifras = []
        if prs.max_weight:
            cifras.append(
                cifra(
                    f"{S.fmt_peso(prs.max_weight.value)} kg",
                    "Más peso",
                    _fecha(prs.max_weight.date),
                )
            )
        if prs.e1rm:
            cifras.append(cifra(f"{prs.e1rm.value:.0f} kg", "1RM estimado", _fecha(prs.e1rm.date)))
        sesiones = [
            ft.Container(
                content=ft.Column(
                    [
                        etiqueta(_fecha(w.date), color=C.accent),
                        mono(_series_txt(w.sets), size=13),
                    ]
                    + ([mono(f"Nota: {w.note}", size=10, color=C.text_muted)] if w.note else []),
                    spacing=2,
                    tight=True,
                ),
                padding=ft.padding.symmetric(vertical=8),
                border=ft.border.only(bottom=ft.BorderSide(1, C.border)),
            )
            for w in mias[:40]
        ]
        return ft.Column(
            [
                ft.Row(
                    [
                        ft.Container(
                            content=ft.Icon(ft.Icons.ARROW_BACK, color=C.text),
                            width=44,
                            height=44,
                            border_radius=Radius.md,
                            border=ft.border.all(MARCO, C.border_strong),
                            bgcolor=C.bg_surface,
                            alignment=ft.alignment.center,
                            on_click=lambda _: self.atras(),
                            ink=True,
                        ),
                        titulo(nombres_es.ejercicio(clave), size=22, expand=True, max_lines=2),
                    ],
                    spacing=10,
                ),
                ft.Row(cifras, spacing=8) if cifras else ft.Container(),
                etiqueta("1RM estimado por sesión"),
                card(self._grafica(puntos), padding=12),
                etiqueta(plural(len(mias), "sesión")),
                ft.Column(sesiones, spacing=0, horizontal_alignment=ft.CrossAxisAlignment.STRETCH),
                ft.Container(height=12),
            ],
            spacing=10,
            scroll=ft.ScrollMode.AUTO,
            expand=True,
        )

    def build(self) -> ft.Control:
        try:
            filas = self.app.store.get_all()
        except Exception:
            return vacio(
                ft.Icons.ERROR_OUTLINE,
                "No se puede leer el historial",
                "La base de datos no responde. Cierra y abre la app.",
            )
        if self.ejercicio is not None:
            return self._detalle(filas)
        cabeza: list[ft.Control] = [
            ft.Column(
                [
                    titulo("Historial", size=30),
                    mono(
                        plural(len({w.date for w in filas}), "día entrenado", "días entrenados"),
                        size=11,
                        color=C.text_muted,
                    ),
                ],
                spacing=0,
            ),
        ]
        if not filas:
            return ft.Column(
                cabeza
                + [
                    vacio(
                        ft.Icons.FITNESS_CENTER,
                        "Todavía no hay entrenos",
                        "Cada serie que marques con ✓ aparecerá aquí al momento.",
                        boton("Ir a Hoy", lambda _: self.app.ir("hoy"), tipo="verde"),
                    )
                ],
                spacing=12,
            )
        cuerpo = cabeza + [self._selector()]
        cuerpo += self._dias(filas) if self.modo == "dias" else self._ejercicios(filas)
        cuerpo.append(ft.Container(height=12))
        return ft.Column(cuerpo, spacing=10, scroll=ft.ScrollMode.AUTO, expand=True)
