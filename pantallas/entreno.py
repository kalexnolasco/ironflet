"""Entreno: un ejercicio cada vez, cada ✓ guarda, Siguiente siempre funciona.

La pantalla se pinta entera solo al cambiar de ejercicio. Marcar una serie,
escribir un peso o contar el descanso tocan su propio control y nada más: la
app vieja reconstruía 6.000 líneas de pantalla en cada toque, y en un móvil
modesto eso era el «se bloquea».
"""

from __future__ import annotations

import asyncio
import contextlib
import time
from datetime import date

import flet as ft

import nombres_es
import sesion as S
from exercise_images import image_props
from movimiento import clip_props
from pantallas.comun import aviso, confirmar
from set_types import SetType
from theme import (
    MARCO,
    C,
    Radius,
    boton,
    etiqueta,
    icono_boton,
    mono,
    pildora,
    texto,
    titulo,
)
from views.exercise_dialog import open_exercise_detail
from views.shared_ui import dialog_width, plural

_LETRA = {
    SetType.WARMUP.value: "C",
    SetType.DROPSET.value: "D",
    SetType.FAILURE.value: "F",
}
_NOMBRE_TIPO = {
    SetType.NORMAL.value: "serie normal",
    SetType.WARMUP.value: "calentamiento",
    SetType.DROPSET.value: "drop set",
    SetType.FAILURE.value: "al fallo",
}


def _mmss(seg: int) -> str:
    seg = max(0, int(seg))
    return f"{seg // 60}:{seg % 60:02d}"


class Entreno:
    def __init__(self, app):
        self.app = app
        self._gen = 0  # cancela el reloj de una pantalla anterior
        self._descanso_fin: float | None = None
        self._descanso_total = 0
        self._filas: list[ft.Container] = []
        self._reloj = mono("0:00", size=13, bold=True)
        self._barra_descanso = ft.Container(visible=False)
        self._txt_descanso = mono("", size=22, bold=True, color=C.on_signal)
        self._progreso = ft.Container()

    # ── ciclo de vida ──
    @property
    def ses(self) -> S.Sesion | None:
        return self.app.sesion

    def al_mostrar(self):
        self._arrancar_reloj()

    def al_salir(self):
        self._gen += 1

    def atras(self) -> bool:
        self.app.ir("hoy")
        return True

    def oculta_barra(self) -> bool:
        return True

    # ── reloj y descanso ──
    def _arrancar_reloj(self):
        """Un solo bucle por pantalla: el reloj de la sesión y el descanso.

        `time.monotonic()` y no el reloj del bucle: los manejadores de Flet
        corren en otros hilos y cada hilo tendría su propio bucle.
        """
        self._gen += 1
        gen = self._gen

        async def tic():
            while gen == self._gen:
                ses = self.ses
                if ses is None:
                    return
                pasado = int(time.time() - ses.inicio)
                self._reloj.value = (
                    _mmss(pasado)
                    if pasado < 3600
                    else f"{pasado // 3600}h{(pasado % 3600) // 60:02d}"
                )
                with contextlib.suppress(Exception):
                    self._reloj.update()
                if self._descanso_fin is not None:
                    queda = int(round(self._descanso_fin - time.monotonic()))
                    if queda <= 0:
                        self._fin_descanso(sonar=True)
                    else:
                        self._txt_descanso.value = _mmss(queda)
                        with contextlib.suppress(Exception):
                            self._txt_descanso.update()
                await asyncio.sleep(1)

        with contextlib.suppress(Exception):
            self.app.page.run_task(tic)

    def _empezar_descanso(self, segundos: int):
        self._descanso_total = segundos
        self._descanso_fin = time.monotonic() + segundos
        self._txt_descanso.value = _mmss(segundos)
        self._barra_descanso.visible = True
        with contextlib.suppress(Exception):
            self._barra_descanso.update()

    def _ajustar_descanso(self, delta: int):
        if self._descanso_fin is None:
            return
        self._descanso_fin += delta
        self._txt_descanso.value = _mmss(int(self._descanso_fin - time.monotonic()))
        with contextlib.suppress(Exception):
            self._txt_descanso.update()

    def _fin_descanso(self, sonar: bool = False):
        self._descanso_fin = None
        self._barra_descanso.visible = False
        with contextlib.suppress(Exception):
            self._barra_descanso.update()
        if sonar:
            with contextlib.suppress(Exception):
                hf = ft.HapticFeedback()
                self.app.page.overlay.append(hf)
                self.app.page.update()
                hf.heavy_impact()
            aviso(self.app.page, "¡A por la siguiente serie!", tipo="señal")

    def _pieza_descanso(self) -> ft.Container:
        self._barra_descanso.content = ft.Row(
            [
                ft.Column(
                    [etiqueta("Descanso", color=C.on_signal), self._txt_descanso],
                    spacing=0,
                    tight=True,
                ),
                ft.Container(expand=True),
                icono_boton(
                    ft.Icons.REMOVE, lambda _: self._ajustar_descanso(-15), tooltip="−15 s", tam=42
                ),
                icono_boton(
                    ft.Icons.ADD, lambda _: self._ajustar_descanso(15), tooltip="+15 s", tam=42
                ),
                boton("Saltar", lambda _: self._fin_descanso(), tipo="tinta", alto=42),
            ],
            spacing=8,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
        )
        self._barra_descanso.bgcolor = C.signal
        self._barra_descanso.border = ft.border.all(MARCO, C.border_strong)
        self._barra_descanso.border_radius = Radius.md
        self._barra_descanso.padding = ft.padding.symmetric(horizontal=14, vertical=8)
        self._barra_descanso.visible = self._descanso_fin is not None
        return self._barra_descanso

    # ── series ──
    def _estilo_fila(self, cont: ft.Container, s: S.Serie):
        cont.bgcolor = C.accent_soft if s.hecha else C.bg_surface
        cont.border = ft.border.all(MARCO, C.accent if s.hecha else C.border_strong)

    def _fila(self, i: int, j: int) -> ft.Container:
        ses = self.ses
        e = ses.ejercicios[i]
        s = e.series[j]
        numero = sum(1 for x in e.series[: j + 1] if x.tipo != SetType.WARMUP.value)
        letra = _LETRA.get(s.tipo, str(numero))

        cont = ft.Container(
            border_radius=Radius.md, padding=ft.padding.only(left=6, right=6, top=6, bottom=6)
        )

        def campo(valor: str, pista: str, sufijo: str, nombre: str, ancho_expand=True):
            tf = ft.TextField(
                value=valor,
                hint_text=pista or "—",
                hint_style=ft.TextStyle(color=C.text_muted, font_family="Mono", size=18),
                text_style=ft.TextStyle(color=C.text, font_family="MonoB", size=20),
                text_align=ft.TextAlign.CENTER,
                keyboard_type=ft.KeyboardType.NUMBER,
                suffix_text=sufijo,
                suffix_style=ft.TextStyle(color=C.text_muted, size=11, font_family="Mono"),
                content_padding=ft.padding.symmetric(horizontal=6, vertical=10),
                bgcolor=C.bg_sunken,
                border_color=C.border,
                focused_border_color=C.accent,
                border_radius=Radius.sm,
                border_width=1.5,
                dense=True,
                expand=ancho_expand,
            )

            def cambio(ev, nombre=nombre):
                setattr(s, nombre, ev.control.value or "")

            def salir(ev, nombre=nombre):
                try:
                    S.editar(self.app.store, ses, i, j, nombre, ev.control.value or "")
                except Exception:
                    aviso(self.app.page, "No se pudo guardar el cambio.", tipo="error")
                    return
                self._estilo_fila(cont, s)
                self._repintar_progreso()
                with contextlib.suppress(Exception):
                    cont.update()

            tf.on_change = cambio
            tf.on_blur = salir
            tf.on_submit = salir
            return tf

        peso = campo(s.peso, s.peso_sug, "kg", "peso")
        reps = campo(s.reps, s.reps_sug, "rep", "reps")

        insignia = ft.Container(
            content=mono(
                letra,
                size=14,
                bold=True,
                color=C.on_signal if s.tipo != SetType.NORMAL.value else C.text,
            ),
            width=38,
            height=48,
            bgcolor=C.signal if s.tipo != SetType.NORMAL.value else C.bg_surface,
            border=ft.border.all(MARCO, C.border_strong),
            border_radius=Radius.sm,
            alignment=ft.alignment.center,
            tooltip=f"Toca para cambiar el tipo · ahora: {_NOMBRE_TIPO.get(s.tipo, s.tipo)}",
            on_click=lambda _: self._cambiar_tipo(i, j),
            on_long_press=lambda _: self._pedir_quitar(i, j),
            ink=True,
        )

        def tic(_):
            # Lo tecleado manda aunque el campo no haya perdido el foco.
            s.peso = peso.value or ""
            s.reps = reps.value or ""
            pistas = [x.peso_sug for x in e.series]
            try:
                hecha = S.marcar(self.app.store, ses, i, j)
            except S.SerieInvalida as err:
                aviso(self.app.page, str(err), tipo="error")
                return
            except Exception:
                aviso(self.app.page, "No se pudo guardar. Inténtalo otra vez.", tipo="error")
                return
            peso.value, reps.value = s.peso, s.reps
            check.bgcolor = C.accent if hecha else C.bg_surface
            check.content.color = C.on_accent if hecha else C.text_muted
            self._estilo_fila(cont, s)
            self._repintar_progreso()
            with contextlib.suppress(Exception):
                cont.update()
            if pistas != [x.peso_sug for x in e.series]:
                self._repintar_series()
            if hecha:
                self._empezar_descanso(S.descanso_s(ses, i, j))
                if e.completo:
                    aviso(self.app.page, "Ejercicio completo ✓ — pasa al siguiente.", tipo="ok")

        check = ft.Container(
            content=ft.Icon(
                ft.Icons.CHECK_ROUNDED, size=28, color=C.on_accent if s.hecha else C.text_muted
            ),
            width=56,
            height=48,
            bgcolor=C.accent if s.hecha else C.bg_surface,
            border=ft.border.all(MARCO, C.border_strong),
            border_radius=Radius.sm,
            alignment=ft.alignment.center,
            on_click=tic,
            ink=True,
            tooltip="Marcar serie hecha",
        )
        cont.content = ft.Row(
            [insignia, peso, ft.Text("×", color=C.text_muted, size=16), reps, check],
            spacing=6,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
        )
        self._estilo_fila(cont, s)
        return cont

    def _cambiar_tipo(self, i: int, j: int):
        try:
            tipo = S.cambiar_tipo(self.app.store, self.ses, i, j)
        except Exception:
            aviso(self.app.page, "No se pudo cambiar.", tipo="error")
            return
        aviso(self.app.page, f"Serie {j + 1}: {_NOMBRE_TIPO.get(tipo, tipo)}")
        self._repintar_series()

    def _pedir_quitar(self, i: int, j: int):
        def quitar():
            S.quitar_serie(self.app.store, self.ses, i, j)
            self._repintar_series()

        confirmar(
            self.app.page,
            "¿Quitar la serie?",
            f"Se quita la serie {j + 1} de este ejercicio (y del historial, si estaba marcada).",
            "Quitar",
            quitar,
            peligro=True,
        )

    def _mas_serie(self, _=None):
        S.anadir_serie(self.app.store, self.ses, self.ses.actual)
        self._repintar_series()

    def _repintar_series(self):
        i = self.ses.actual
        self._filas = [self._fila(i, j) for j in range(len(self.ses.ejercicios[i].series))]
        self._lista_series.controls = self._filas
        self._repintar_progreso()
        with contextlib.suppress(Exception):
            self._lista_series.update()

    # ── cabecera de progreso ──
    def _segmentos(self) -> ft.Control:
        ses = self.ses
        piezas = []
        for k, e in enumerate(ses.ejercicios):
            if k == ses.actual:
                color = C.signal
            elif e.completo:
                color = C.accent
            elif e.hechas:
                color = C.accent_soft
            else:
                color = C.bg_sunken
            piezas.append(
                ft.Container(
                    expand=True,
                    height=8,
                    bgcolor=color,
                    border_radius=4,
                    border=ft.border.all(1, C.border_strong),
                )
            )
        return ft.Row(piezas, spacing=3)

    def _repintar_progreso(self):
        self._progreso.content = self._segmentos()
        with contextlib.suppress(Exception):
            self._progreso.update()

    # ── navegación ──
    def _ir(self, idx: int):
        self.ses.ir_a(idx)
        S.guardar_borrador(self.app.store, self.ses)
        self.app.refrescar()

    def _siguiente(self, _=None):
        if self.ses.es_ultimo:
            self._pedir_terminar()
        else:
            self._ir(self.ses.actual + 1)

    def _anterior(self, _=None):
        self._ir(self.ses.actual - 1)

    def _lista_ejercicios(self, _=None):
        page = self.app.page
        ses = self.ses

        def elegir(k):
            page.close(hoja)
            self._ir(k)

        filas = []
        for k, e in enumerate(ses.ejercicios):
            if e.completo:
                marca, fondo = ft.Icons.CHECK_CIRCLE, C.accent
            elif e.hechas:
                marca, fondo = ft.Icons.TIMELAPSE, C.signal
            else:
                marca, fondo = ft.Icons.RADIO_BUTTON_UNCHECKED, C.text_muted
            aqui = k == ses.actual
            # Sobre el amarillo todo va en su tinta, también en el tema oscuro.
            tinta = C.on_signal if aqui else C.text
            filas.append(
                ft.Container(
                    content=ft.Row(
                        [
                            mono(f"{k + 1:02d}", size=12, color=tinta if aqui else C.text_muted),
                            texto(
                                nombres_es.ejercicio(e.clave),
                                size=15,
                                color=tinta,
                                expand=True,
                                max_lines=1,
                                overflow=ft.TextOverflow.ELLIPSIS,
                                weight=ft.FontWeight.W_700 if k == ses.actual else None,
                            ),
                            mono(f"{e.hechas}/{len(e.series)}", size=12, color=tinta),
                            ft.Icon(marca, color=tinta if aqui else fondo, size=20),
                        ],
                        spacing=10,
                    ),
                    padding=ft.padding.symmetric(horizontal=12, vertical=12),
                    border_radius=Radius.sm,
                    bgcolor=C.signal if aqui else None,
                    on_click=lambda _, k=k: elegir(k),
                    ink=True,
                )
            )
        hoja = ft.BottomSheet(
            ft.Container(
                content=ft.Column(
                    [
                        titulo("Ejercicios de hoy", size=20),
                        mono(
                            "Toca uno para ir directo. Puedes hacerlos en el orden que quieras.",
                            size=10,
                            color=C.text_muted,
                        ),
                        ft.Container(height=6),
                        *filas,
                        ft.Container(height=6),
                        boton(
                            "Añadir un ejercicio",
                            lambda _: (page.close(hoja), self._anadir_ejercicio()),
                            tipo="hueco",
                            icon=ft.Icons.ADD,
                            alto=46,
                        ),
                    ],
                    tight=True,
                    spacing=2,
                    scroll=ft.ScrollMode.AUTO,
                ),
                padding=ft.padding.only(left=16, right=16, top=18, bottom=24),
                bgcolor=C.bg_page,
            ),
            bgcolor=C.bg_page,
            show_drag_handle=True,
            is_scroll_controlled=True,
        )
        page.open(hoja)

    def _anadir_ejercicio(self):
        """Buscar en el catálogo y meter un ejercicio más en la sesión."""
        page = self.app.page
        try:
            import catalogo

            todos = catalogo.buscar("") if hasattr(catalogo, "buscar") else []
        except Exception:
            todos = []
        resultados = ft.Column(spacing=2, scroll=ft.ScrollMode.AUTO, height=360)

        def nombre_de(x):
            return (
                x
                if isinstance(x, str)
                else getattr(x, "nombre", None) or getattr(x, "name", str(x))
            )

        def pintar(q: str):
            try:
                import catalogo

                lista = catalogo.buscar(q)[:40]
            except Exception:
                lista = []
            resultados.controls = [
                ft.Container(
                    content=texto(nombres_es.ejercicio(nombre_de(x)), size=14),
                    padding=ft.padding.symmetric(horizontal=10, vertical=10),
                    border_radius=Radius.sm,
                    on_click=lambda _, x=x: elegir(nombre_de(x)),
                    ink=True,
                )
                for x in lista
            ] or [mono("Nada con ese nombre.", size=11, color=C.text_muted)]
            with contextlib.suppress(Exception):
                resultados.update()

        def elegir(nombre: str):
            page.close(dlg)
            k = S.anadir_ejercicio(self.app.store, self.ses, nombre)
            self._ir(k)

        buscador = ft.TextField(
            hint_text="Busca: sentadilla, curl, press…",
            autofocus=True,
            on_change=lambda ev: pintar(ev.control.value or ""),
            border_color=C.border_strong,
            border_radius=Radius.md,
            prefix_icon=ft.Icons.SEARCH,
        )
        dlg = ft.AlertDialog(
            bgcolor=C.bg_surface,
            title=titulo("Añadir ejercicio", size=20),
            content=ft.Container(
                ft.Column([buscador, resultados], tight=True, spacing=8), width=dialog_width(page)
            ),
            actions=[ft.TextButton("Cerrar", on_click=lambda _: page.close(dlg))],
        )
        page.open(dlg)
        pintar("")
        _ = todos

    # ── nota ──
    def _nota(self, _=None):
        page = self.app.page
        e = self.ses.ejercicios[self.ses.actual]
        campo = ft.TextField(
            value=e.nota,
            multiline=True,
            min_lines=2,
            max_lines=5,
            hint_text="Molestias, ajustes de la máquina, sensaciones…",
            border_color=C.border_strong,
            border_radius=Radius.md,
            autofocus=True,
        )

        def guardar(_):
            page.close(dlg)
            try:
                S.poner_nota(self.app.store, self.ses, self.ses.actual, campo.value or "")
            except Exception:
                aviso(page, "No se pudo guardar la nota.", tipo="error")
                return
            aviso(page, "Nota guardada.", tipo="ok")
            self.app.refrescar()

        dlg = ft.AlertDialog(
            bgcolor=C.bg_surface,
            title=titulo("Nota del ejercicio", size=20),
            content=ft.Container(campo, width=dialog_width(page)),
            actions=[
                ft.TextButton("Cancelar", on_click=lambda _: page.close(dlg)),
                ft.TextButton("Guardar", on_click=guardar, style=ft.ButtonStyle(color=C.accent)),
            ],
        )
        page.open(dlg)

    # ── terminar ──
    def _pedir_terminar(self, _=None):
        ses = self.ses
        page = self.app.page
        pendientes = ses.series_totales - ses.series_hechas
        vol = ses.volumen()
        vol_txt = f"{vol:,.0f}".replace(",", ".") + " kg"
        cuerpo = (
            f"{plural(ses.series_hechas, 'serie')} · {plural(ses.ejercicios_hechos, 'ejercicio')} · "
            f"{vol_txt} · {ses.minutos()} min."
        )
        if ses.series_hechas == 0:
            cuerpo = "No has marcado ninguna serie: no se guardará nada."
        elif pendientes:
            cuerpo += f"\n\nQuedan {pendientes} series sin marcar: no cuentan, y no pasa nada."

        def terminar():
            S.cerrar(self.app.store)
            self.app.sesion = None
            self._fin_descanso()
            self.app.ir("hoy")
            if ses.series_hechas:
                aviso(
                    page,
                    f"¡Entreno guardado! {ses.series_hechas} series en el historial.",
                    tipo="ok",
                    segundos=3.5,
                )

        confirmar(page, "¿Terminar el entreno?", cuerpo, "Terminar", terminar)

    def _menu(self, _=None):
        page = self.app.page
        ses = self.ses

        def descartar():
            S.descartar(self.app.store, ses)
            self.app.sesion = None
            self._fin_descanso()
            self.app.ir("hoy")
            aviso(page, "Entreno descartado.")

        def pedir_descartar(_):
            page.close(hoja)
            confirmar(
                page,
                "¿Descartar el entreno?",
                "Se borra del historial todo lo que marcaste en esta sesión. No se puede deshacer.",
                "Descartar",
                descartar,
                peligro=True,
            )

        def cambiar_fecha(_):
            page.close(hoja)
            hoy = date.today()

            def elegido(ev):
                d = ev.control.value
                if not d:
                    return
                d = d.date() if hasattr(d, "date") else d
                if d > hoy:
                    aviso(page, "No se puede registrar en el futuro.", tipo="error")
                    return
                self._mover_fecha(d)

            page.open(
                ft.DatePicker(
                    first_date=date(hoy.year - 1, 1, 1),
                    last_date=hoy,
                    value=date.fromisoformat(ses.fecha),
                    on_change=elegido,
                )
            )

        hoja = ft.BottomSheet(
            ft.Container(
                content=ft.Column(
                    [
                        titulo("Opciones", size=20),
                        mono(
                            f"Registrando en: {S.resumen_fecha(ses.fecha)}",
                            size=11,
                            color=C.text_muted,
                        ),
                        ft.Container(height=8),
                        boton(
                            "Cambiar la fecha (entreno de otro día)",
                            cambiar_fecha,
                            tipo="hueco",
                            icon=ft.Icons.EVENT,
                            alto=48,
                        ),
                        boton(
                            "Terminar el entreno",
                            lambda _: (page.close(hoja), self._pedir_terminar()),
                            tipo="verde",
                            icon=ft.Icons.FLAG,
                            alto=48,
                        ),
                        boton(
                            "Descartar el entreno",
                            pedir_descartar,
                            tipo="peligro",
                            icon=ft.Icons.DELETE_OUTLINE,
                            alto=48,
                        ),
                    ],
                    tight=True,
                    spacing=8,
                ),
                padding=ft.padding.only(left=16, right=16, top=18, bottom=24),
                bgcolor=C.bg_page,
            ),
            bgcolor=C.bg_page,
            show_drag_handle=True,
        )
        page.open(hoja)

    def _mover_fecha(self, nueva: date):
        """Mueve lo ya marcado a otra fecha y sigue registrando allí."""
        ses = self.ses
        vieja = ses.fecha
        if nueva.isoformat() == vieja:
            return
        try:
            for e in ses.ejercicios:
                if e.hechas:
                    self.app.store.delete_workout_on(vieja, e.clave)
            ses.fecha = nueva.isoformat()
            for k, e in enumerate(ses.ejercicios):
                if e.hechas:
                    S.guardar_ejercicio(self.app.store, ses, k)
            S.guardar_borrador(self.app.store, ses)
        except Exception:
            aviso(self.app.page, "No se pudo cambiar la fecha.", tipo="error")
            return
        aviso(self.app.page, f"Ahora se registra en {S.resumen_fecha(ses.fecha)}.", tipo="ok")
        self.app.refrescar()

    # ── pintar ──
    def _media(self, clave: str) -> ft.Control:
        props = clip_props(clave) or image_props(clave, thumb=True)
        if not props:
            contenido = ft.Icon(ft.Icons.FITNESS_CENTER, color=C.text_muted, size=30)
        else:
            contenido = ft.Image(
                **props,
                fit=ft.ImageFit.COVER,
                width=96,
                height=96,
                gapless_playback=True,
                cache_width=192,
                cache_height=192,
                error_content=ft.Icon(ft.Icons.FITNESS_CENTER, color=C.text_muted),
            )
        return ft.Container(
            content=contenido,
            width=96,
            height=96,
            bgcolor=C.bg_sunken,
            border=ft.border.all(MARCO, C.border_strong),
            border_radius=Radius.md,
            clip_behavior=ft.ClipBehavior.ANTI_ALIAS,
            alignment=ft.alignment.center,
            on_click=lambda _: open_exercise_detail(self.app.page, clave),
            ink=True,
            tooltip="Cómo se hace",
        )

    def _ultima_vez(self, clave: str) -> str:
        try:
            previas = self.app.store.get_last_sets(clave, before=date.fromisoformat(self.ses.fecha))
        except Exception:
            previas = None
        if not previas:
            return "Primera vez: elige un peso que puedas mover con buena técnica."
        partes = []
        for x in previas[:6]:
            if not isinstance(x, dict) or x.get("type") == "warmup":
                continue
            partes.append(f"{S.fmt_peso(S.leer_peso(x.get('weight'))) or '0'}×{x.get('reps') or 0}")
        return "Última vez: " + " · ".join(partes) if partes else ""

    def build(self) -> ft.Control:
        # Estos controles viven entre repintados: su color se resuelve aquí, con
        # la paleta de ahora, o tras pasar a oscuro el reloj sale negro sobre negro.
        self._reloj.color = C.text
        self._txt_descanso.color = C.on_signal
        ses = self.ses
        if ses is None or not ses.ejercicios:
            return ft.Column(
                [
                    titulo("No hay entreno en curso", size=22),
                    boton("Volver a Hoy", lambda _: self.app.ir("hoy"), tipo="hueco"),
                ],
                spacing=12,
            )
        i = ses.ir_a(ses.actual)
        e = ses.ejercicios[i]
        total = len(ses.ejercicios)

        barra_sup = ft.Row(
            [
                icono_boton(
                    ft.Icons.CLOSE,
                    lambda _: self.app.ir("hoy"),
                    tooltip="Salir (el entreno sigue abierto)",
                ),
                ft.Column(
                    [
                        texto(
                            nombres_es.dia(ses.dia),
                            size=15,
                            weight=ft.FontWeight.W_700,
                            max_lines=1,
                            overflow=ft.TextOverflow.ELLIPSIS,
                        ),
                        ft.Row(
                            [
                                ft.Icon(ft.Icons.TIMER_OUTLINED, size=14, color=C.text_muted),
                                self._reloj,
                                mono(
                                    "· " + S.resumen_fecha(ses.fecha), size=11, color=C.text_muted
                                ),
                            ],
                            spacing=4,
                            tight=True,
                        ),
                    ],
                    spacing=0,
                    tight=True,
                    expand=True,
                ),
                icono_boton(ft.Icons.MORE_HORIZ, self._menu, tooltip="Opciones"),
                boton("Terminar", self._pedir_terminar, tipo="tinta", alto=44),
            ],
            spacing=8,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
        )
        self._progreso.content = self._segmentos()

        cab_ejercicio = ft.Row(
            [
                self._media(e.clave),
                ft.Column(
                    [
                        ft.Container(
                            content=ft.Row(
                                [
                                    mono(f"{i + 1:02d}/{total:02d}", size=12, bold=True),
                                    ft.Icon(ft.Icons.EXPAND_MORE, size=16, color=C.text),
                                ],
                                spacing=2,
                                tight=True,
                            ),
                            on_click=self._lista_ejercicios,
                            tooltip="Ver todos los ejercicios",
                        ),
                        titulo(nombres_es.ejercicio(e.clave), size=22, max_lines=3),
                        ft.Row(
                            (
                                [pildora(e.objetivo, bg=C.signal, color=C.on_signal)]
                                if e.objetivo
                                else []
                            )
                            + [
                                ft.Container(
                                    content=mono(
                                        "CÓMO SE HACE", size=10, bold=True, color=C.accent
                                    ),
                                    on_click=lambda _: open_exercise_detail(self.app.page, e.clave),
                                    padding=ft.padding.symmetric(vertical=4),
                                )
                            ],
                            spacing=10,
                            wrap=True,
                        ),
                    ],
                    spacing=4,
                    tight=True,
                    expand=True,
                ),
            ],
            spacing=12,
            vertical_alignment=ft.CrossAxisAlignment.START,
        )

        self._filas = [self._fila(i, j) for j in range(len(e.series))]
        self._lista_series = ft.Column(self._filas, spacing=8)

        ultima = self._ultima_vez(e.clave)
        cuerpo = ft.Column(
            [
                cab_ejercicio,
                mono(ultima, size=11, color=C.text_secondary) if ultima else ft.Container(),
                ft.Row(
                    [
                        etiqueta("Serie", color=C.text_muted),
                        ft.Container(expand=True),
                        etiqueta("Toca ✓ al terminar cada serie: se guarda sola", color=C.accent),
                    ]
                ),
                self._lista_series,
                ft.Row(
                    [
                        boton(
                            "Serie",
                            self._mas_serie,
                            tipo="hueco",
                            icon=ft.Icons.ADD,
                            expand=True,
                            alto=46,
                        ),
                        boton(
                            "Nota" if not e.nota else "Nota ✓",
                            self._nota,
                            tipo="hueco",
                            icon=ft.Icons.EDIT_NOTE,
                            expand=True,
                            alto=46,
                        ),
                    ],
                    spacing=8,
                ),
                mono(f"Nota: {e.nota}", size=11, color=C.text_secondary)
                if e.nota
                else ft.Container(),
                mono(
                    "Mantén pulsado el número de una serie para quitarla; tócalo para "
                    "cambiar el tipo (C calentamiento · D drop · F al fallo).",
                    size=10,
                    color=C.text_muted,
                ),
                ft.Container(height=8),
            ],
            spacing=12,
            scroll=ft.ScrollMode.AUTO,
            expand=True,
        )

        ultimo = ses.es_ultimo
        abajo = ft.Row(
            [
                icono_boton(
                    ft.Icons.CHEVRON_LEFT,
                    self._anterior if i > 0 else None,
                    tooltip="Ejercicio anterior",
                    tam=56,
                    opacity=1 if i > 0 else 0.35,
                ),
                boton(
                    "Terminar entreno" if ultimo else "Siguiente ejercicio",
                    self._siguiente,
                    tipo="señal" if ultimo else "verde",
                    icon=ft.Icons.FLAG if ultimo else ft.Icons.ARROW_FORWARD_ROUNDED,
                    expand=True,
                    alto=56,
                ),
            ],
            spacing=8,
        )

        return ft.Column(
            [
                barra_sup,
                self._progreso,
                ft.Container(content=cuerpo, expand=True),
                self._pieza_descanso(),
                abajo,
            ],
            spacing=10,
            expand=True,
        )
