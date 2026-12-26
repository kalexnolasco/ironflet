"""Máquinas: la lista, sus ejercicios y el recorrido de la pantalla."""

from __future__ import annotations

from pathlib import Path
from unittest.mock import MagicMock, patch

import flet as ft
import pytest

import backup
import catalogo
import maquinas as M
import nombres_es
from data import EXERCISE_CATALOG
from exercise_details import details_for
from exercises import exercise_key
from tests.test_pantallas import _texto_ilegible, _textos, app  # noqa: F401  (app es un fixture)

RAIZ = Path(__file__).resolve().parent.parent
ANDROID = RAIZ / "build_template" / "{{cookiecutter.out_dir}}" / "android" / "app" / "src" / "main"


# ── la lista ──
def test_ids_unicos_y_grupos_conocidos():
    ids = [m.id for m in M.MAQUINAS]
    assert len(ids) == len(set(ids))
    assert {m.grupo for m in M.MAQUINAS} == set(M.GRUPOS)
    assert all(m.pista and m.ejercicios for m in M.MAQUINAS)


@pytest.mark.parametrize("m", M.MAQUINAS, ids=lambda m: m.id)
def test_cada_ejercicio_existe_con_su_clave_y_en_espanol(m):
    """Un nombre que no exista abriría un historial suelto (trampa 1)."""
    casa = {n for grupo in EXERCISE_CATALOG.values() for n in grupo}
    for e in m.ejercicios:
        assert exercise_key(e) == e
        assert e in casa or catalogo.por_nombre(e) or details_for(e), e
        assert nombres_es.ejercicio(e) != e or e == "Face Pull", f"{e} sale en inglés"
    pintados = [nombres_es.ejercicio(e) for e in m.ejercicios]
    assert len(pintados) == len(set(pintados)), pintados


def test_buscar_por_nombre_cartel_y_ejercicio():
    assert M.buscar("leg press")[0].id == "prensa"
    assert M.buscar("PRENSA")[0].id == "prensa"
    assert "multipower" in [m.id for m in M.buscar("smith")]
    assert "polea" in [m.id for m in M.buscar("curl polea")]
    assert M.buscar("extension cuadriceps")[0].id == "extension-cuadriceps"  # sin tildes
    assert M.buscar("lavadora") == ()
    assert M.buscar("  ") == M.MAQUINAS


def test_mi_gimnasio_se_recuerda_y_aguanta_basura(app):  # noqa: F811
    s = app.store
    M.marcar_mia(s, "prensa")
    M.marcar_mia(s, "prensa")
    M.marcar_mia(s, "no-existe")
    assert [m.id for m in M.mias(s)] == ["prensa"]
    M.marcar_mia(s, "prensa", False)
    assert M.mias(s) == ()
    for basura in ("{", "3", '{"a":1}', "null"):
        s.set_pref(M.PREF_MIAS, basura)
        assert M.mias(s) == ()


def test_mis_maquinas_viajan_en_la_copia(app):  # noqa: F811
    M.marcar_mia(app.store, "prensa")
    assert M.PREF_MIAS in str(backup.export_all(app.store))


def test_la_app_no_pide_fotos_ni_claves(app):  # noqa: F811
    """Alex la quitó el 2026-12-26: se elige la máquina en la lista, sin foto, sin IA y sin Internet."""
    for nombre in ("hoy", "maquinas", "ajustes"):
        app.ir(nombre)
        texto = " ".join(_textos(app.zona.content)).lower()
        assert not any(p in texto for p in ("foto", "openrouter", "clave", "galería")), nombre
    manifiesto = (ANDROID / "AndroidManifest.xml").read_text(encoding="utf-8")
    assert "Foto" not in manifiesto and "permission.CAMERA" not in manifiesto


# ── la pantalla ──
def test_la_pestana_abre_la_lista_y_volver_a_tocarla_tambien(app):  # noqa: F811
    p = app.pantallas["maquinas"]
    app.ir("maquinas")
    assert "Prensa de piernas" in _textos(app.zona.content)
    p._ver(M.por_id("prensa"))
    textos = _textos(app.zona.content)
    assert all(nombres_es.ejercicio(e) in textos for e in M.por_id("prensa").ejercicios)
    app.ir("maquinas")
    assert p.maquina is None and "Abductores" in _textos(app.zona.content)


def test_atras_vuelve_por_donde_se_entro(app):  # noqa: F811
    p = app.pantallas["maquinas"]
    app.ir("maquinas")
    p._ver(M.por_id("prensa"))
    assert app.atras() and app.actual == "maquinas" and p.maquina is None
    assert app.atras() and app.actual == "hoy"
    app.empezar(1, 0)
    p.abrir("entreno")
    p._ver(M.por_id("prensa"))
    assert app.atras() and app.actual == "maquinas"
    assert app.atras() and app.actual == "entreno"
    app.ir("maquinas")  # por la pestaña ya no se acuerda del entreno
    assert p.origen is None


def test_al_volver_la_lista_sigue_donde_estaba(app):  # noqa: F811
    p = app.pantallas["maquinas"]
    app.ir("maquinas")
    p._al_mover(MagicMock(pixels=740.0))
    p._ver(M.por_id("polea"))
    with patch.object(ft.Column, "scroll_to") as mueve:
        app.atras()
    mueve.assert_called_once_with(offset=740.0, duration=0)


def test_el_buscador_filtra_la_lista_que_se_ve(app):  # noqa: F811
    """Con dos pintadas a la vez, el buscador filtraba la lista de la otra."""
    p = app.pantallas["maquinas"]
    p.abrir("hoy")
    a_la_vista = app.zona.content
    p.build()  # la otra pintada, que no llega a verse
    campo = next(c for c in a_la_vista.controls if isinstance(c, ft.TextField))
    campo.value = "abduc"
    campo.on_change(MagicMock(control=campo))
    textos = _textos(a_la_vista)
    assert "Abductores" in textos and "Prensa de piernas" not in textos


def test_sin_ficha_no_se_ofrece_como_se_hace(app):  # noqa: F811
    app.empezar(1, 0)

    def enlace():
        pila, halladas = [app.zona.content], []
        while pila:
            c = pila.pop()
            hijos = [*(getattr(c, "controls", None) or []), getattr(c, "content", None)]
            if getattr(getattr(c, "content", None), "value", None) == "CÓMO SE HACE":
                halladas.append(c)
            pila += [h for h in hijos if isinstance(h, ft.Control)]
        return halladas[0]

    assert enlace().visible
    app.pantallas["maquinas"]._anadir("Thigh Abductor")
    assert not enlace().visible


def test_anadir_al_entreno_de_hoy(app):  # noqa: F811
    p = app.pantallas["maquinas"]
    app.empezar(1, 0)
    antes = len(app.sesion.ejercicios)
    p.abrir("entreno")
    p._ver(M.por_id("abductores"))
    p._anadir("Thigh Abductor")
    assert app.actual == "entreno"
    assert len(app.sesion.ejercicios) == antes + 1
    assert app.sesion.ejercicios[app.sesion.actual].clave == "Thigh Abductor"


@pytest.mark.parametrize("paleta", ["papel", "tinta"])
def test_se_lee_en_los_dos_temas(app, paleta):  # noqa: F811
    from theme import C

    app.cambiar_tema(paleta)
    try:
        app.empezar(1, 0)
        p = app.pantallas["maquinas"]
        p.abrir("hoy")
        assert not _texto_ilegible(app.zona.content, C.bg_page)
        for m in M.MAQUINAS:
            p._ver(m)
            assert not _texto_ilegible(app.zona.content, C.bg_page)
    finally:
        app.cambiar_tema("papel")
