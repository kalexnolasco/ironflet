"""¿Qué máquina es?: haces una foto (o la buscas en la lista) y ves qué ejercicios se hacen en ella."""

from __future__ import annotations

import asyncio
import contextlib
import time

import flet as ft

import foto_maquina
import maquinas as M
import nombres_es
import sesion as S
from exercise_details import details_for
from movimiento import clip_props, ficha_de
from pantallas.comun import aviso, cabecera
from theme import (
    DIBUJO_FONDO,
    MARCO,
    PAPEL,
    C,
    Radius,
    boton,
    card,
    etiqueta,
    icono_boton,
    mono,
    texto,
    titulo,
)
from views.exercise_dialog import open_exercise_detail
from views.shared_ui import dialog_width

URL_CLAVES = "https://openrouter.ai/keys"
#: Lo que se espera a que la persona haga la foto antes de dejar de mirar.
ESPERA_FOTO_S = 300


def pedir_clave(app, al_guardar=None) -> None:
    """Explica qué sale del móvil y pide la clave de OpenRouter. Nunca pinta la que ya hay."""
    page, store = app.page, app.store
    puesta = bool(foto_maquina.clave(store))
    campo = ft.TextField(
        label="Clave de OpenRouter",
        hint_text="Pega aquí la nueva" if puesta else "Empieza por sk-or-",
        password=True,
        can_reveal_password=True,
        border_color=C.border_strong,
        border_radius=Radius.md,
    )

    def guardar(_):
        valor = (campo.value or "").strip()
        if not valor:
            campo.error_text = "Pega tu clave."
            with contextlib.suppress(Exception):
                campo.update()
            return
        page.close(dlg)
        foto_maquina.guardar_clave(store, valor)
        app.refrescar()
        if al_guardar is not None:
            al_guardar()
        else:
            aviso(page, "Clave guardada en este móvil.", tipo="ok")

    def quitar(_):
        page.close(dlg)
        foto_maquina.guardar_clave(store, "")
        app.refrescar()
        aviso(page, "Clave quitada.", tipo="ok")

    acciones: list[ft.Control] = [
        ft.TextButton("Cancelar", on_click=lambda _: page.close(dlg)),
        ft.TextButton("Guardar", on_click=guardar, style=ft.ButtonStyle(color=C.accent)),
    ]
    if puesta:
        acciones.insert(
            0, ft.TextButton("Quitar", on_click=quitar, style=ft.ButtonStyle(color=C.danger))
        )
    dlg = ft.AlertDialog(
        bgcolor=C.bg_surface,
        title=titulo("Para reconocer fotos", size=20),
        content=ft.Container(
            ft.Column(
                [
                    texto(
                        "La foto se envía a una IA a través de OpenRouter. Es lo único que sale de tu móvil; "
                        "intenta que no salga gente. Cada foto cuesta mucho menos de un céntimo, "
                        "de tu cuenta de OpenRouter.",
                        size=14,
                        color=C.text_secondary,
                    ),
                    campo,
                    ft.TextButton(
                        "Conseguir una clave",
                        icon=ft.Icons.OPEN_IN_NEW,
                        on_click=lambda _: page.launch_url(URL_CLAVES),
                        style=ft.ButtonStyle(color=C.accent),
                    ),
                    mono(
                        "Sin clave también puedes buscar la máquina en la lista.",
                        size=10,
                        color=C.text_muted,
                    ),
                ],
                spacing=10,
                tight=True,
                scroll=ft.ScrollMode.AUTO,
            ),
            width=dialog_width(page),
        ),
        actions=acciones,
    )
    page.open(dlg)


class Maquinas:
    def __init__(self, app):
        self.app = app
        self.origen = "hoy"
        self._vuelta = 0  # cada foto lleva su número: una respuesta vieja no pisa la pantalla
        self._limpiar()

    def _limpiar(self):
        self.maquina: M.Maquina | None = None
        self.consulta = ""
        self.estado = ""  # "", "foto" (esperando la foto) o "ia" (preguntando)
        self.propuestas: tuple[M.Maquina, ...] | None = None
        self.fallo = ""

    # ── entrar y salir ──
    def abrir(self, origen: str):
        self._cancelar()
        self._limpiar()
        self.origen = origen
        self.app.ir("maquinas")

    def al_salir(self):
        self._cancelar()

    def _cancelar(self):
        self._vuelta += 1
        self.estado = ""

    def atras(self) -> bool:
        if self.estado:
            self._cancelar()
            self.app.refrescar()
        elif self.maquina is not None:
            self.maquina = None
            self.app.refrescar()
        else:
            self.app.ir(self.origen)
        return True

    # ── la foto ──
    def _pedir_foto(self, direccion: str):
        if self.estado:
            return
        if not foto_maquina.clave(self.app.store):
            pedir_clave(self.app, lambda: self._pedir_foto(direccion))
            return
        foto_maquina.limpiar()
        self._vuelta += 1
        self.estado, self.fallo, self.propuestas = "foto", "", None
        self.app.refrescar()
        self.app.page.launch_url(direccion)
        self.app.page.run_task(self._esperar, self._vuelta)

    async def _esperar(self, vuelta: int):
        """Espera la foto que deja Android y pregunta a la IA, sin parar la pantalla."""
        try:
            limite = time.monotonic() + ESPERA_FOTO_S
            foto = None
            while foto is None and time.monotonic() < limite:
                await asyncio.sleep(0.3)
                if vuelta != self._vuelta:
                    return
                foto = foto_maquina.recoger()
            if not foto:  # cancelada, o nadie hizo la foto
                self._acabar(vuelta)
                return
            self.estado = "ia"
            self.app.refrescar()
            clave = foto_maquina.clave(self.app.store)
            encontradas = await asyncio.to_thread(foto_maquina.reconocer, foto, clave)
            self._acabar(vuelta, propuestas=encontradas)
        except foto_maquina.ErrorFoto as exc:
            self._acabar(vuelta, fallo=str(exc))
        except Exception:
            self._acabar(vuelta, fallo="Algo falló con la foto. Prueba otra vez.")

    def _acabar(self, vuelta: int, *, propuestas=None, fallo: str = ""):
        if vuelta != self._vuelta:
            return
        self.estado, self.propuestas, self.fallo = "", propuestas, fallo
        self.app.refrescar()

    # ── elegir ──
    def _ver(self, m: M.Maquina, *, de_la_foto: bool = False):
        if de_la_foto:  # está en su gimnasio: la acaba de fotografiar
            M.marcar_mia(self.app.store, m.id)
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

    def _fila_maquina(self, m: M.Maquina, *, de_la_foto: bool = False) -> ft.Control:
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
                                m.pista if de_la_foto else f"{n} ejercicio{'s' if n > 1 else ''}",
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
            on_click=lambda _: self._ver(m, de_la_foto=de_la_foto),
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

    def _bloque_foto(self) -> list[ft.Control]:
        if self.estado:
            dice = "Esperando la foto…" if self.estado == "foto" else "Mirando qué máquina es…"
            return [
                card(
                    ft.Column(
                        [
                            ft.Row(
                                [
                                    ft.ProgressRing(
                                        width=22, height=22, stroke_width=3, color=C.accent
                                    ),
                                    texto(dice, size=15, weight=ft.FontWeight.W_700, expand=True),
                                ],
                                spacing=12,
                            ),
                            boton("Cancelar", lambda _: self.atras(), tipo="hueco", alto=44),
                        ],
                        spacing=12,
                        tight=True,
                    )
                )
            ]
        piezas: list[ft.Control] = [
            ft.Row(
                [
                    boton(
                        "Hacer foto",
                        lambda _: self._pedir_foto(foto_maquina.CAMARA),
                        icon=ft.Icons.PHOTO_CAMERA,
                        expand=3,
                    ),
                    boton(
                        "Galería",
                        lambda _: self._pedir_foto(foto_maquina.GALERIA),
                        tipo="hueco",
                        expand=2,
                    ),
                ],
                spacing=8,
            ),
            mono("Que se vea entera, y mejor si se lee su cartel.", size=10, color=C.text_muted),
        ]
        if self.fallo:
            piezas.append(
                card(texto(self.fallo, size=14, color=C.text), border_color=C.danger, padding=12)
            )
        elif self.propuestas:
            piezas.append(
                card(
                    ft.Column(
                        [
                            titulo("¿Es una de estas?", size=18),
                            mono(
                                "La IA puede equivocarse. Si no es ninguna, búscala abajo.",
                                size=10,
                                color=C.text_muted,
                            ),
                            *(self._fila_maquina(m, de_la_foto=True) for m in self.propuestas),
                        ],
                        spacing=4,
                        tight=True,
                    )
                )
            )
        elif self.propuestas is not None:
            piezas.append(
                card(
                    texto(
                        "No la reconozco. Prueba con otra foto, o búscala abajo.",
                        size=14,
                        color=C.text,
                    ),
                    padding=12,
                )
            )
        return piezas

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
        # Nueva en cada pintada (trampa 5) y del buscador que la acompaña, no de `self`: al volver de la cámara la
        # pantalla se pinta dos veces a la vez, y el buscador visible actualizaba la lista de la otra.
        lista = ft.Column(self._filas(), spacing=4)
        return ft.Column(
            [
                cabecera("¿Qué máquina es?", sub="Y qué puedes hacer en ella", atras=self.atras),
                *self._bloque_foto(),
                ft.Container(height=MARCO, bgcolor=C.border),
                ft.TextField(
                    value=self.consulta,
                    hint_text="O búscala: prensa, polea, pecho…",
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
            expand=True,
        )
