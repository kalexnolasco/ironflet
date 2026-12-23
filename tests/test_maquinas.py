"""«¿Qué máquina es?»: la lista, lo que se le acepta a la IA y el recorrido de la pantalla."""

from __future__ import annotations

import asyncio
import json
from pathlib import Path
from unittest.mock import MagicMock

import flet as ft
import httpx
import pytest

import backup
import catalogo
import foto_maquina as F
import maquinas as M
import nombres_es
from data import EXERCISE_CATALOG
from exercise_details import details_for
from exercises import exercise_key
from storage import Storage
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


# ── la IA ──
def test_solo_se_aceptan_maquinas_de_la_lista():
    r = F.leer_respuesta(
        'Creo que:\n```json\n{"maquinas": ["hack", "inventada", 3, "hack", "prensa", "jaula", "polea"]}\n```'
    )
    assert [m.id for m in r] == ["hack", "prensa", "jaula"]
    assert F.leer_respuesta('{"maquinas": []}') == ()


@pytest.mark.parametrize(
    "malo", ["", "no lo sé", "{", '{"otra": 1}', '{"maquinas": "prensa"}', None]
)
def test_una_respuesta_rara_es_un_error_que_se_entiende(malo):
    with pytest.raises(F.ErrorFoto):
        F.leer_respuesta(malo)


def _cliente(responde):
    return httpx.Client(transport=httpx.MockTransport(responde))


def test_la_peticion_lleva_la_foto_la_lista_y_la_clave_solo_en_la_cabecera():
    visto = {}

    def responde(req):
        visto["url"], visto["auth"] = str(req.url), req.headers["authorization"]
        visto["cuerpo"] = req.content.decode()
        return httpx.Response(
            200, json={"choices": [{"message": {"content": '{"maquinas": ["prensa"]}'}}]}
        )

    r = F.reconocer(b"jpeg", "clave-de-prueba", cliente=_cliente(responde))
    assert [m.id for m in r] == ["prensa"]
    assert visto["url"] == F.URL and visto["auth"] == "Bearer clave-de-prueba"
    assert "clave-de-prueba" not in visto["cuerpo"]
    datos = json.loads(visto["cuerpo"])
    assert datos["messages"][1]["content"][1]["image_url"]["url"].startswith(
        "data:image/jpeg;base64,"
    )
    assert all(m.id in datos["messages"][0]["content"] for m in M.MAQUINAS)


@pytest.mark.parametrize(
    ("estado", "dice"), [(401, "clave"), (402, "saldo"), (429, "Espera"), (500, "500")]
)
def test_cada_fallo_de_la_ia_se_explica(estado, dice):
    with pytest.raises(F.ErrorFoto, match=dice):
        F.reconocer(b"x", "k", cliente=_cliente(lambda _: httpx.Response(estado)))


def test_sin_conexion_tarde_o_con_otra_forma():
    def cae(req):
        raise httpx.ConnectError("x", request=req)

    def tarda(req):
        raise httpx.ReadTimeout("x", request=req)

    with pytest.raises(F.ErrorFoto, match="Sin conexión"):
        F.reconocer(b"x", "k", cliente=_cliente(cae))
    with pytest.raises(F.ErrorFoto, match="tarda"):
        F.reconocer(b"x", "k", cliente=_cliente(tarda))
    with pytest.raises(F.ErrorFoto):
        F.reconocer(b"x", "k", cliente=_cliente(lambda _: httpx.Response(200, json={"a": 1})))
    with pytest.raises(F.ErrorFoto):  # una clave pegada con una tilde
        F.reconocer(b"x", "clavé\n", cliente=_cliente(lambda _: httpx.Response(200)))


# ── la foto ──
@pytest.fixture
def cache(tmp_path, monkeypatch):
    monkeypatch.setenv("FLET_APP_STORAGE_TEMP", str(tmp_path))
    return tmp_path


def test_la_foto_se_recoge_una_vez_y_se_borra(cache):
    assert F.recoger() is None
    (cache / "foto_maquina.jpg").write_bytes(b"foto")
    assert F.recoger() == b"foto"
    assert list(cache.iterdir()) == []
    (cache / "foto_maquina.no").write_text("cancelada")
    assert F.recoger() == b""
    (cache / "foto_maquina.no").write_text("error")
    with pytest.raises(F.ErrorFoto):
        F.recoger()
    assert F.recoger() is None


def test_python_y_android_hablan_de_lo_mismo():
    """Dos lenguajes y ningún compilador entre ellos: los nombres se comparan aquí."""
    kotlin = next(ANDROID.glob("kotlin/*/FotoActivity.kt")).read_text(encoding="utf-8")
    manifiesto = (ANDROID / "AndroidManifest.xml").read_text(encoding="utf-8")
    assert '"foto_maquina.jpg"' in kotlin and '"foto_maquina.no"' in kotlin
    assert F.CAMARA.split("://")[0] == F.GALERIA.split("://")[0] == "ironflet-foto"
    assert 'android:scheme="ironflet-foto"' in manifiesto
    assert f'"{F.GALERIA.split("://")[1]}"' in kotlin
    assert "${applicationId}.fotos" in manifiesto and "$packageName.fotos" in kotlin
    assert "permission.CAMERA" not in manifiesto  # declararlo obligaría a pedirlo


# ── la clave ──
def test_la_clave_no_viaja_en_la_copia_y_las_maquinas_si(app):  # noqa: F811
    F.guardar_clave(app.store, "  clave-de-prueba ")
    assert F.clave(app.store) == "clave-de-prueba"
    M.marcar_mia(app.store, "prensa")
    copia = str(backup.export_all(app.store))
    assert "clave-de-prueba" not in copia
    assert M.PREF_MIAS in copia


# ── la pantalla ──
def _espera(p):
    """La tarea que la pantalla mandó a `run_task`, ejecutada de verdad."""
    fn, *args = p.app.page.run_task.call_args[0]
    asyncio.run(fn(*args))


def _con_clave(app):  # noqa: F811
    F.guardar_clave(app.store, "k")
    p = app.pantallas["maquinas"]
    p.abrir("hoy")
    return p


def test_sin_clave_la_pide_y_luego_sigue(app, cache):  # noqa: F811
    p = app.pantallas["maquinas"]
    p.abrir("hoy")
    app.page.open.reset_mock()
    p._pedir_foto(F.CAMARA)
    app.page.launch_url.assert_not_called()
    dlg = app.page.open.call_args[0][0]
    campo = next(c for c in dlg.content.content.controls if isinstance(c, ft.TextField))
    assert campo.password
    campo.value = "k"
    dlg.actions[-1].on_click(None)
    app.page.launch_url.assert_called_once_with(F.CAMARA)


def test_de_la_foto_a_los_ejercicios(app, cache, monkeypatch):  # noqa: F811
    p = _con_clave(app)
    monkeypatch.setattr(F, "reconocer", lambda foto, k: (M.por_id("hack"), M.por_id("prensa")))
    p._pedir_foto(F.CAMARA)
    assert "Esperando la foto…" in _textos(app.zona.content)
    (cache / "foto_maquina.jpg").write_bytes(b"x")
    _espera(p)
    assert "¿Es una de estas?" in _textos(app.zona.content)
    assert M.mias(app.store) == ()  # proponer no es acertar
    p._ver(M.por_id("prensa"), de_la_foto=True)
    assert "Prensa de piernas" in _textos(app.zona.content)
    assert [m.id for m in M.mias(app.store)] == ["prensa"]
    p.atras()
    assert app.actual == "maquinas"
    p.atras()
    assert app.actual == "hoy"


def test_cancelar_la_camara_no_llama_a_la_ia(app, cache, monkeypatch):  # noqa: F811
    p = _con_clave(app)
    monkeypatch.setattr(F, "reconocer", lambda *a: pytest.fail("no había foto"))
    p._pedir_foto(F.GALERIA)
    (cache / "foto_maquina.no").write_text("cancelada")
    _espera(p)
    assert p.estado == "" and p.propuestas is None and p.fallo == ""


def test_nada_reconocido_y_fallo_se_dicen(app, cache, monkeypatch):  # noqa: F811
    p = _con_clave(app)
    monkeypatch.setattr(F, "reconocer", lambda *a: ())
    p._pedir_foto(F.CAMARA)
    (cache / "foto_maquina.jpg").write_bytes(b"x")
    _espera(p)
    assert any("No la reconozco" in t for t in _textos(app.zona.content))

    def falla(*a):
        raise F.ErrorFoto("Sin conexión.")

    monkeypatch.setattr(F, "reconocer", falla)
    p._pedir_foto(F.CAMARA)
    (cache / "foto_maquina.jpg").write_bytes(b"x")
    _espera(p)
    assert "Sin conexión." in _textos(app.zona.content)


def test_una_respuesta_que_llega_tarde_no_mueve_nada(app, cache, monkeypatch):  # noqa: F811
    p = _con_clave(app)

    def mientras_se_va(*a):
        app.ir("historial")
        return (M.por_id("prensa"),)

    monkeypatch.setattr(F, "reconocer", mientras_se_va)
    p._pedir_foto(F.CAMARA)
    (cache / "foto_maquina.jpg").write_bytes(b"x")
    _espera(p)
    assert app.actual == "historial" and p.propuestas is None and p.estado == ""


def test_el_buscador_filtra_la_lista_que_se_ve(app):  # noqa: F811
    """Al volver de la cámara se pintaba dos veces a la vez y el buscador filtraba la lista de la otra."""
    p = app.pantallas["maquinas"]
    p.abrir("hoy")
    a_la_vista = app.zona.content
    p.build()  # la otra pintada, que no llega a verse
    campo = next(c for c in a_la_vista.controls if isinstance(c, ft.TextField))
    campo.value = "abduc"
    campo.on_change(MagicMock(control=campo))
    textos = _textos(a_la_vista)
    assert "Abductores" in textos and "Prensa de piernas" not in textos


def test_volver_de_la_camara_no_repinta_dos_veces():
    from unittest.mock import patch

    import main

    page = MagicMock()
    page.overlay = []
    page.width, page.height = 412, 900
    with patch.object(main, "Storage", lambda: Storage("sqlite+pysqlite:///:memory:")):
        main.main(page)
    a = page.data["app"]
    vuelve = MagicMock(state="AppLifecycleState.RESUME")
    with patch.object(a, "refrescar") as pinta:
        a.pantallas["maquinas"].estado = "foto"
        page.on_app_lifecycle_state_change(vuelve)
        pinta.assert_not_called()
        a.pantallas["maquinas"].estado = ""
        page.on_app_lifecycle_state_change(vuelve)
        pinta.assert_called_once()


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
        for estado, propuestas, fallo in (
            ("", None, ""),
            ("foto", None, ""),
            ("ia", None, ""),
            ("", (M.por_id("prensa"),), ""),
            ("", (), ""),
            ("", None, "Sin conexión."),
        ):
            p.estado, p.propuestas, p.fallo = estado, propuestas, fallo
            app.refrescar()
            assert not _texto_ilegible(app.zona.content, C.bg_page)
        for m in M.MAQUINAS:
            p._ver(m)
            assert not _texto_ilegible(app.zona.content, C.bg_page)
        app.page.open.reset_mock()
        from pantallas.maquinas import pedir_clave

        F.guardar_clave(app.store, "clave-de-prueba")
        pedir_clave(app)
        dlg = app.page.open.call_args[0][0]
        assert not _texto_ilegible(dlg.content, C.bg_surface)
        assert "clave-de-prueba" not in str(_textos(dlg.content))
    finally:
        app.cambiar_tema("papel")
