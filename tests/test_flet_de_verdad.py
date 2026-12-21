"""La app sobre un `ft.Page` auténtico, con un móvil de mentira al otro lado del cable.

Los demás tests usan un `MagicMock` de página, que acepta todo. Con él pasó
desapercibido, hasta la 1.3.0, que al ir al segundo ejercicio se congelaba el
reloj y no salía el descanso: Flet deja sin página a cada control que se retira,
aunque se haya vuelto a poner, y su `update()` falla en silencio.
"""

from __future__ import annotations

import asyncio
from types import SimpleNamespace

import flet as ft
import pytest
from flet.core.connection import Connection

import data
from storage import Storage


class Movil(Connection):
    """Contesta como el cliente de Flutter: un id por control nuevo."""

    def __init__(self):
        super().__init__()
        self.n = 0
        self.enviado: list[tuple[str, dict]] = []

    def _id(self, cmd) -> str:
        if cmd.attrs.get("id"):
            return cmd.attrs["id"]
        self.n += 1
        return f"_{self.n}"

    def send_commands(self, session_id, commands):
        lineas = []
        for c in commands:
            if c.name == "add":
                lineas.append(" ".join(self._id(x) for x in c.commands))
            elif c.name == "set":
                self.enviado.append((c.values[0], dict(c.attrs)))
        return SimpleNamespace(results=lineas, error="")

    def send_command(self, session_id, command):
        return SimpleNamespace(result="", error="")


@pytest.fixture
def app(tmp_path, monkeypatch):
    from main import App

    data.set_active_routine("if-intermedio")
    loop = asyncio.new_event_loop()
    page = ft.Page(Movil(), "prueba", loop)
    monkeypatch.setattr(page, "run_task", lambda *a, **k: None)
    a = App(page, Storage(f"sqlite+pysqlite:///{tmp_path}/f.db"))
    page.add(a.zona, a.barra)
    a.ir("hoy")
    yield a
    loop.close()


def _vivos(app) -> None:
    ent = app.pantallas["entreno"]
    for nombre in (
        "_reloj",
        "_txt_descanso",
        "_barra_descanso",
        "_progreso",
        "_discos",
        "_lista_series",
    ):
        control = getattr(ent, nombre)
        assert control.page is app.page, f"{nombre} se ha quedado sin página"
        control.update()


def _marcar(app, j=0):
    peso, reps = app.pantallas["entreno"]._filas[j].content.controls[1:4:2]
    peso.value, reps.value = "40", "10"
    app.pantallas["entreno"]._filas[j].content.controls[-1].on_click(None)


def test_el_reloj_y_el_descanso_siguen_vivos_al_cambiar_de_ejercicio(app):
    app.empezar(1, 0)
    _vivos(app)
    for _ in range(3):
        app.pantallas["entreno"]._siguiente()
        _vivos(app)
    app.pantallas["entreno"]._anterior()
    _vivos(app)
    app.ir("hoy")
    app.ir("entreno")
    _vivos(app)


def test_el_descanso_se_ve_tambien_en_el_segundo_ejercicio(app):
    app.empezar(1, 0)
    app.pantallas["entreno"]._siguiente()
    app.page._Page__conn.enviado.clear()
    _marcar(app)
    barra = app.pantallas["entreno"]._barra_descanso
    assert (barra.uid, "true") in [
        (uid, attrs.get("visible")) for uid, attrs in app.page._Page__conn.enviado
    ]


def test_el_descanso_sigue_contando_al_pasar_al_siguiente(app):
    """Marcas la última serie y pasas de ejercicio: el descanso va contigo, con su cuenta."""
    app.empezar(1, 0)
    _marcar(app)
    ent = app.pantallas["entreno"]
    ent._descanso_fin -= 20
    antes = ent._txt_descanso.value
    ent._siguiente()
    assert ent._barra_descanso.visible
    assert ent._txt_descanso.value not in ("", antes)


def test_al_cambiar_el_ejercicio_y_anadir_calentamiento_todo_sigue_vivo(app):
    import barra as B
    import sesion as S

    app.empezar(1, 0)
    ent = app.pantallas["entreno"]
    S.sustituir(app.store, app.sesion, 0, S.sustitutos(app.sesion, 0)[0].key)
    app.refrescar()
    _vivos(app)
    S.anadir_calentamiento(app.store, app.sesion, 0, B.calentamiento(60, B.BARRAS[0]), 60)
    ent._repintar_series()
    _vivos(app)
    assert all(f.page is app.page for f in ent._filas)


def test_cambiar_de_tema_con_el_entreno_abierto(app):
    app.empezar(1, 0)
    try:
        app.cambiar_tema("tinta")
        _vivos(app)
    finally:
        app.cambiar_tema("papel")


def test_cambiar_de_plan_con_el_descanso_en_marcha(app):
    app.empezar(1, 0)
    _marcar(app)
    app.ir("ajustes")
    app.cerrar_sesion()
    app.cambiar_rutina("if-super-saiyajin")
    app.ir("hoy")
    assert app.pantallas["entreno"]._descanso_fin is None
    app.empezar(1, 0)
    _vivos(app)
