"""Ajustes: rutina, tema, copia de seguridad y los vídeos."""

from __future__ import annotations

import os
from datetime import datetime
from pathlib import Path

import flet as ft

import backup
import foto_maquina
import nombres_es
import sesion as S
from data import active_routine, ofrecidas
from pantallas.comun import aviso, confirmar
from pantallas.maquinas import pedir_clave
from theme import MARCO, THEME_PREF, C, Radius, boton, card, etiqueta, mono, texto, titulo
from videos_tiktok import TIKTOK_HANDLE, TIKTOK_URL
from views.shared_ui import dialog_width

VERSION = "1.4.1"
REPO_URL = "https://github.com/kalexnolasco/ironflet"


def _carpetas_copia() -> list[Path]:
    """Dónde se deja la copia: Descargas si Android deja, y siempre la carpeta de la app."""
    sitios = []
    for d in ("/storage/emulated/0/Download", "/sdcard/Download"):
        if os.path.isdir(d):
            sitios.append(Path(d))
            break
    base = os.environ.get("FLET_APP_STORAGE_DATA") or os.getcwd()
    sitios.append(Path(base) / "backups")
    return sitios


class Ajustes:
    def __init__(self, app):
        self.app = app
        self._abrir = ft.FilePicker(on_result=self._al_elegir)
        self._picker_puesto = False

    def al_mostrar(self):
        if not self._picker_puesto:
            self.app.page.overlay.append(self._abrir)
            self._picker_puesto = True
            self.app.page.update()

    def atras(self) -> bool:
        return False

    # ── rutina ──
    def _elegir_rutina(self, _=None):
        page = self.app.page
        actual = active_routine().id

        def elegir(rid):
            page.close(dlg)
            if rid == actual:
                return
            nombre = next(r.name for r in ofrecidas() if r.id == rid)
            ses = self.app.sesion

            def cambiar():
                if self.app.sesion is not None:
                    self.app.cerrar_sesion()
                self.app.cambiar_rutina(rid)
                self.app.ir("hoy")
                aviso(page, f"Ahora sigues {nombre}.", tipo="ok")

            # Un entreno abierto sin nada marcado no tiene nada que perder: no frena el cambio.
            if ses is None or not ses.series_hechas:
                cambiar()
                return
            confirmar(
                page,
                "Tienes un entreno abierto",
                f"{nombres_es.dia(ses.dia)}: lo que marcaste ya está en el historial. "
                f"¿Lo terminas y cambias a {nombre}?",
                "Cambiar",
                cambiar,
            )

        filas = []
        for r in ofrecidas():
            activa = r.id == actual
            filas.append(
                ft.Container(
                    content=ft.Column(
                        [
                            texto(
                                r.name,
                                size=16,
                                weight=ft.FontWeight.W_700,
                                color=C.on_signal if activa else C.text,
                            ),
                            mono(
                                r.description,
                                size=10,
                                color=C.on_signal if activa else C.text_muted,
                            ),
                        ],
                        spacing=2,
                        tight=True,
                    ),
                    padding=12,
                    bgcolor=C.signal if activa else C.bg_surface,
                    border=ft.border.all(MARCO, C.border_strong),
                    border_radius=Radius.md,
                    on_click=lambda _, rid=r.id: elegir(rid),
                    ink=True,
                )
            )
        dlg = ft.AlertDialog(
            bgcolor=C.bg_page,
            title=titulo("Elige rutina", size=20),
            content=ft.Container(
                ft.Column(filas, spacing=8, scroll=ft.ScrollMode.AUTO, tight=True),
                width=dialog_width(self.app.page),
                height=440,
            ),
            actions=[ft.TextButton("Cerrar", on_click=lambda _: page.close(dlg))],
        )
        page.open(dlg)

    def _empezar_de_nuevo(self, _=None):
        page = self.app.page
        abierto = self.app.sesion is not None and self.app.sesion.series_hechas

        def si():
            if self.app.sesion is not None:
                self.app.cerrar_sesion()
            self.app.cambiar_rutina(active_routine().id)
            self.app.ir("hoy")
            aviso(page, "Plan en la semana 1.", tipo="ok")

        confirmar(
            page,
            "¿Empezar el plan de nuevo?",
            "Vuelves a la semana 1, por el día 1. Lo que hayas entrenado hoy cuenta. "
            "Tu historial y tus pesos se quedan."
            + (" El entreno abierto se termina." if abierto else ""),
            "Empezar",
            si,
        )

    # ── copia ──
    def _exportar(self, _=None):
        try:
            datos = backup.dumps(backup.export_all(self.app.store)).encode("utf-8")
        except Exception as exc:
            aviso(self.app.page, f"No se pudo preparar la copia: {exc}", tipo="error")
            return
        nombre = f"ironflet-copia-{datetime.now():%Y%m%d-%H%M}.json"
        donde = None
        for carpeta in _carpetas_copia():
            try:
                carpeta.mkdir(parents=True, exist_ok=True)
                (carpeta / nombre).write_bytes(datos)
                donde = carpeta / nombre
                break
            except OSError:
                continue
        if donde is None:
            aviso(self.app.page, "No se pudo escribir la copia en ningún sitio.", tipo="error")
            return
        aviso(self.app.page, f"Copia guardada: {donde}", tipo="ok", segundos=6)

    def _importar(self, _=None):
        try:
            self._abrir.pick_files(
                dialog_title="Abrir copia de IronFlet",
                allow_multiple=False,
                file_type=ft.FilePickerFileType.ANY,
            )
        except Exception as exc:
            aviso(self.app.page, f"No se pudo abrir el selector: {exc}", tipo="error")

    def _al_elegir(self, e: ft.FilePickerResultEvent):
        if not e.files:
            return
        f = e.files[0]
        if not f.path:
            aviso(self.app.page, "No se pudo leer ese archivo.", tipo="error")
            return
        try:
            datos = backup.loads(Path(f.path).read_bytes())
        except Exception as exc:
            aviso(self.app.page, f"No es una copia válida: {exc}", tipo="error")
            return
        if datos.get("app") not in backup.ACCEPTED_APPS:
            aviso(self.app.page, "Ese archivo no es una copia de IronFlet.", tipo="error")
            return
        n = len(datos.get("workouts") or [])

        def restaurar():
            try:
                backup.import_all(self.app.store, datos, wipe=True)
            except Exception as exc:
                aviso(self.app.page, f"No se pudo restaurar: {exc}", tipo="error")
                return
            self.app.sesion = None
            S.cerrar(self.app.store)
            # La copia trae su tema: sin esto se veía el de antes hasta reabrir la app.
            self.app.cambiar_tema((self.app.store.get_pref(THEME_PREF) or "papel").lower())
            aviso(self.app.page, f"Copia restaurada: {n} ejercicios registrados.", tipo="ok")
            self.app.ir("historial")

        confirmar(
            self.app.page,
            "¿Restaurar esta copia?",
            f"{f.name}: {n} filas de entreno. Se REEMPLAZA todo lo que hay ahora en la app.",
            "Restaurar",
            restaurar,
            peligro=True,
        )

    # ── pintar ──
    def _fila(self, icono, titulo_txt: str, sub: str, al_tocar) -> ft.Control:
        return ft.Container(
            content=ft.Row(
                [
                    ft.Container(
                        content=ft.Icon(icono, size=20, color=C.text),
                        width=40,
                        height=40,
                        border=ft.border.all(MARCO, C.border_strong),
                        border_radius=Radius.sm,
                        bgcolor=C.bg_page,
                        alignment=ft.alignment.center,
                    ),
                    ft.Column(
                        [
                            texto(titulo_txt, size=15, weight=ft.FontWeight.W_700),
                            mono(sub, size=10, color=C.text_muted),
                        ],
                        spacing=1,
                        tight=True,
                        expand=True,
                    ),
                    ft.Icon(ft.Icons.CHEVRON_RIGHT, color=C.text),
                ],
                spacing=12,
            ),
            padding=ft.padding.symmetric(vertical=8),
            on_click=al_tocar,
            ink=True,
        )

    def build(self) -> ft.Control:
        rutina = active_routine()
        tema = (self.app.store.get_pref(THEME_PREF) or "papel").lower()

        def boton_tema(nombre, etiqueta_txt):
            activo = tema == nombre or (nombre == "papel" and tema not in ("tinta",))
            return ft.Container(
                content=mono(
                    etiqueta_txt, size=12, bold=True, color=C.on_signal if activo else C.text
                ),
                expand=True,
                height=44,
                alignment=ft.alignment.center,
                bgcolor=C.signal if activo else C.bg_surface,
                border=ft.border.all(MARCO, C.border_strong),
                border_radius=Radius.md,
                on_click=lambda _: self.app.cambiar_tema(nombre),
                ink=True,
            )

        return ft.Column(
            [
                titulo("Ajustes", size=30),
                etiqueta("Tu rutina"),
                card(
                    ft.Column(
                        [
                            titulo(rutina.name, size=20),
                            mono(rutina.description, size=11, color=C.text_muted),
                            ft.Container(height=4),
                            boton(
                                "Cambiar de rutina",
                                self._elegir_rutina,
                                tipo="hueco",
                                icon=ft.Icons.SWAP_HORIZ,
                                alto=44,
                            ),
                            boton(
                                "Volver a la semana 1",
                                self._empezar_de_nuevo,
                                tipo="hueco",
                                icon=ft.Icons.RESTART_ALT,
                                alto=44,
                            ),
                        ],
                        spacing=4,
                        tight=True,
                    )
                ),
                etiqueta("Aspecto"),
                ft.Row(
                    [boton_tema("papel", "☀  CLARO"), boton_tema("tinta", "☾  OSCURO")], spacing=8
                ),
                etiqueta("Tus datos"),
                card(
                    ft.Column(
                        [
                            self._fila(
                                ft.Icons.DOWNLOAD,
                                "Guardar copia",
                                "Un .json con todo tu historial, en Descargas",
                                self._exportar,
                            ),
                            ft.Container(height=1, bgcolor=C.border),
                            self._fila(
                                ft.Icons.UPLOAD_FILE,
                                "Restaurar copia",
                                "Para pasar tus datos a otro móvil",
                                self._importar,
                            ),
                        ],
                        spacing=0,
                        tight=True,
                    ),
                    padding=ft.padding.symmetric(horizontal=14, vertical=4),
                ),
                mono(
                    "Todo se guarda en tu móvil. Sin cuentas, sin nube, sin anuncios. Solo sale del móvil "
                    "la foto de una máquina, si la haces para saber cuál es.",
                    size=10,
                    color=C.text_muted,
                ),
                etiqueta("Foto de la máquina"),
                card(
                    self._fila(
                        ft.Icons.PHOTO_CAMERA_OUTLINED,
                        "Clave de OpenRouter",
                        "Puesta. Toca para cambiarla o quitarla"
                        if foto_maquina.clave(self.app.store)
                        else "Sin poner. Hace falta para reconocer fotos",
                        lambda _: pedir_clave(self.app),
                    ),
                    padding=ft.padding.symmetric(horizontal=14, vertical=4),
                ),
                etiqueta("Vídeos"),
                card(
                    ft.Column(
                        [
                            self._fila(
                                ft.Icons.SMART_DISPLAY_OUTLINED,
                                f"Rutinas en TikTok · {TIKTOK_HANDLE}",
                                "Un vídeo por día de entreno, con la técnica",
                                lambda _: self.app.page.launch_url(TIKTOK_URL),
                            ),
                            ft.Container(height=1, bgcolor=C.border),
                            self._fila(
                                ft.Icons.CODE,
                                "Código abierto",
                                "IronFlet es gratis y libre (MIT)",
                                lambda _: self.app.page.launch_url(REPO_URL),
                            ),
                        ],
                        spacing=0,
                        tight=True,
                    ),
                    padding=ft.padding.symmetric(horizontal=14, vertical=4),
                ),
                ft.Container(height=8),
                ft.Row(
                    [mono(f"IronFlet {VERSION}", size=10, color=C.text_muted)],
                    alignment=ft.MainAxisAlignment.CENTER,
                ),
                ft.Container(height=12),
            ],
            spacing=10,
            scroll=ft.ScrollMode.AUTO,
            expand=True,
        )
