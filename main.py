"""IronFlet 1.0: arranque y navegación.

Cuatro pestañas (Hoy, Plan, Historial y Ajustes) y una pantalla a pantalla
completa, Entreno, a la que se entra desde Hoy o desde Plan. Si al abrir la app
hay un entreno en curso, se abre directamente en él.

Cada pantalla es una clase con `build()`, `al_mostrar()` y `atras()`. Se pinta
entera solo al llegar a ella o cuando pide `app.refrescar()`; lo pequeño (una
serie marcada, el reloj) se actualiza control a control.
"""

from __future__ import annotations

import contextlib

import flet as ft

import flet_reconnect
import nombres_es
import sesion as S
from data import rutina_vigente, set_active_routine
from routine_builder import ensure_tables, sync_user_routines
from storage import Storage
from theme import MARCO, THEME_PREF, C, Radius, apply_theme, mono, palette_for

flet_reconnect.apply()

_previous_session: dict = {"store": None}

PESTANAS = (
    ("hoy", "Hoy", ft.Icons.TODAY_OUTLINED, ft.Icons.TODAY),
    ("plan", "Plan", ft.Icons.CALENDAR_VIEW_WEEK_OUTLINED, ft.Icons.CALENDAR_VIEW_WEEK),
    ("historial", "Historial", ft.Icons.SHOW_CHART_OUTLINED, ft.Icons.SHOW_CHART),
    ("ajustes", "Ajustes", ft.Icons.TUNE_OUTLINED, ft.Icons.TUNE),
)


def _release_previous_session(store) -> None:
    """Suelta el motor de la sesión anterior cuando Android recrea la app."""
    previous = _previous_session.get("store")
    _previous_session["store"] = store
    if previous is None or previous is store:
        return
    engine = getattr(previous, "_engine", None)
    if engine is not None:
        with contextlib.suppress(Exception):
            engine.dispose()


class App:
    def __init__(self, page: ft.Page, store: Storage):
        from pantallas.ajustes import Ajustes
        from pantallas.entreno import Entreno
        from pantallas.historial import Historial
        from pantallas.hoy import Hoy
        from pantallas.maquinas import Maquinas
        from pantallas.plan import Plan

        self.page = page
        self.store = store
        self.sesion: S.Sesion | None = S.cargar_borrador(store)
        self.pantallas = {
            "hoy": Hoy(self),
            "plan": Plan(self),
            "historial": Historial(self),
            "ajustes": Ajustes(self),
            "entreno": Entreno(self),
            "maquinas": Maquinas(self),
        }
        self.actual = "entreno" if self.sesion is not None else "hoy"
        self.zona = ft.Container(expand=True, padding=ft.padding.only(left=16, right=16, top=10))
        self.barra = ft.Container()

    # ── navegación ──
    def ir(self, nombre: str, *, mostrar: bool = True):
        if nombre == "entreno" and self.sesion is None:
            nombre = "hoy"
        previa = self.pantallas.get(self.actual)
        if previa is not None and nombre != self.actual and hasattr(previa, "al_salir"):
            previa.al_salir()
        self.actual = nombre
        p = self.pantallas[nombre]
        if mostrar and hasattr(p, "al_mostrar"):
            p.al_mostrar()
        self.refrescar()

    def refrescar(self):
        p = self.pantallas[self.actual]
        try:
            self.zona.content = p.build()
        except Exception as exc:  # una pantalla rota no puede dejar la app en blanco
            flet_reconnect.record("build", f"{self.actual}: {exc!r}")
            self.zona.content = ft.Column(
                [
                    mono("Algo ha fallado al pintar esta pantalla.", size=13),
                    mono(repr(exc)[:300], size=10, color=C.text_muted),
                ]
            )
        self.barra.content = self._barra()
        self.barra.visible = not (hasattr(p, "oculta_barra") and p.oculta_barra())
        self.page.update()

    def empezar(self, fase_id: int, dia_idx: int, *, libre: bool = False):
        """Abre (o retoma) el entreno de un día y entra en él."""
        from data import active_routine

        rutina = active_routine()
        dias = rutina.days_for_phase(fase_id)
        if not dias:
            return
        dia_idx = max(0, min(dia_idx, len(dias) - 1))
        if self.sesion is not None and (
            self.sesion.fase == fase_id and self.sesion.dia_idx == dia_idx
        ):
            self.ir("entreno")
            return

        def abrir():
            self.sesion = S.nueva_sesion(
                self.store,
                dias[dia_idx],
                fase_id=fase_id,
                dia_idx=dia_idx,
                rutina=rutina,
                libre=libre,
            )
            S.guardar_borrador(self.store, self.sesion)
            self.ir("entreno")

        if self.sesion is not None and self.sesion.series_hechas:
            from pantallas.comun import confirmar

            confirmar(
                self.page,
                "Tienes un entreno abierto",
                f"{nombres_es.dia(self.sesion.dia)}: lo que marcaste ya está en el historial. "
                "¿Lo terminas y empiezas este?",
                "Empezar",
                abrir,
            )
            return
        abrir()

    def cerrar_sesion(self):
        """Deja de haber entreno en curso. Lo marcado ya está en el historial."""
        S.cerrar(self.store)
        self.sesion = None
        self.pantallas["entreno"]._fin_descanso()

    def cambiar_rutina(self, rid: str):
        set_active_routine(rid)
        self.store.set_pref("routine", rid)
        S.fijar_fase(self.store, None)
        S.empezar_programa(self.store)
        self.refrescar()

    def cambiar_tema(self, nombre: str):
        self.store.set_pref(THEME_PREF, nombre)
        apply_theme(self.page, palette_for(nombre))
        self.page.bgcolor = C.bg_page
        self.refrescar()

    def atras(self) -> bool:
        p = self.pantallas[self.actual]
        if hasattr(p, "atras") and p.atras():
            return True
        if self.actual != "hoy":
            self.ir("hoy")
            return True
        return False

    # ── barra de abajo ──
    def _barra(self) -> ft.Control:
        botones = []
        for clave, nombre, icono, icono_on in PESTANAS:
            activo = clave == self.actual
            botones.append(
                ft.Container(
                    content=ft.Column(
                        [
                            ft.Icon(
                                icono_on if activo else icono,
                                size=22,
                                color=C.on_signal if activo else C.text,
                            ),
                            ft.Text(
                                nombre,
                                size=11,
                                font_family="MonoB",
                                color=C.on_signal if activo else C.text,
                            ),
                        ],
                        spacing=2,
                        tight=True,
                        horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                    ),
                    expand=True,
                    height=58,
                    alignment=ft.alignment.center,
                    bgcolor=C.signal if activo else None,
                    border=ft.border.all(MARCO, C.border_strong) if activo else None,
                    border_radius=Radius.md,
                    on_click=lambda _, c=clave: self.ir(c),
                    ink=True,
                )
            )
        return ft.Container(
            content=ft.Row(botones, spacing=6),
            padding=ft.padding.only(left=10, right=10, top=8, bottom=8),
            bgcolor=C.bg_nav,
            border=ft.border.only(top=ft.BorderSide(MARCO, C.border_strong)),
        )


def main(page: ft.Page):
    page.title = "IronFlet"
    page.padding = 0
    # Sin esto, lo que pinta Flutter por su cuenta (el calendario) sale en inglés.
    page.locale_configuration = ft.LocaleConfiguration(
        supported_locales=[ft.Locale("es", "ES")], current_locale=ft.Locale("es", "ES")
    )
    page.window.width = 420
    page.window.height = 860

    store = Storage()
    _release_previous_session(store)
    ensure_tables(store)
    sync_user_routines(store)
    guardada = store.get_pref("routine")
    vigente = rutina_vigente(guardada)
    if vigente != guardada:
        # Una rutina retirada (o ninguna): pasa a nuestro plan por defecto y empieza por su primera fase.
        store.set_pref("routine", vigente)
        S.fijar_fase(store, None)
    set_active_routine(vigente)
    apply_theme(page, palette_for(store.get_pref(THEME_PREF)))

    app = App(page, store)
    page.data = {"app": app, "store": store}

    def on_keyboard(e: ft.KeyboardEvent):
        if e.key in ("Escape", "Back"):
            app.atras()

    page.on_keyboard_event = on_keyboard

    def on_lifecycle(e):
        estado = str(getattr(e, "state", "") or "").rsplit(".", 1)[-1].upper()
        flet_reconnect.record("lifecycle", estado or "unknown")
        if estado in ("PAUSE", "HIDE", "INACTIVE", "DETACH") and app.sesion is not None:
            with contextlib.suppress(Exception):
                S.guardar_borrador(store, app.sesion)
        # Al volver de la cámara repinta la propia pantalla en cuanto recoge la foto: dos pintadas seguidas
        # borraban lo que se estuviera escribiendo.
        if estado == "RESUME" and not app.pantallas["maquinas"].estado:
            app.refrescar()

    page.on_app_lifecycle_state_change = on_lifecycle

    page.add(
        ft.SafeArea(content=ft.Column([app.zona, app.barra], spacing=0, expand=True), expand=True)
    )
    app.ir(app.actual)


if __name__ == "__main__":
    ft.app(main, assets_dir="assets")
