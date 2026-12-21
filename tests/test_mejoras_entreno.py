"""Cambiar la fecha sin perder nada, sustituir, discos, calentamiento, récords y el porqué del peso."""

from __future__ import annotations

import random
import time
from datetime import date, datetime, timedelta
from unittest.mock import MagicMock

import flet as ft
import pytest

import barra as B
import data
import movimiento
import nombres_es
import sesion as S
from exercises import exercise_key
from storage import Storage, WorkoutEntry
from tests.test_pantallas import _campos, _clics, _fila_check, _textos

HOY = date.today()
AYER = HOY - timedelta(days=1)


@pytest.fixture
def store(tmp_path):
    data.set_active_routine("if-intermedio")
    return Storage(f"sqlite+pysqlite:///{tmp_path}/m.db")


@pytest.fixture
def app(store):
    from main import App

    page = MagicMock()
    page.overlay = []
    page.width, page.height = 412, 900
    a = App(page, store)
    a.ir("hoy")
    return a


def _abrir(store, idx=0):
    dia = data.active_routine().days_for_phase(1)[idx]
    return S.nueva_sesion(store, dia, fase_id=1, dia_idx=idx)


def _hacer(store, ses, i, j, peso, reps):
    s = ses.ejercicios[i].series[j]
    s.peso, s.reps = str(peso), str(reps)
    S.marcar(store, ses, i, j)


def _antes(store, clave, peso, reps, dias=7, series=3, tipo=None):
    una = {"weight": float(peso), "reps": reps} | ({"type": tipo} if tipo else {})
    store.save_workout(
        WorkoutEntry(
            date=(HOY - timedelta(days=dias)).isoformat(),
            exercise=clave,
            sets=[dict(una) for _ in range(series)],
            muscle_group="Otro día",
            phase=1,
        )
    )


def _series(store, dia, clave):
    return next((w.sets for w in store.get_workouts_on(dia) if w.exercise == clave), None)


def _avisos(app) -> str:
    return " ".join(
        " ".join(_textos(c[0][0].content)) for c in app.page.open.call_args_list if c[0]
    )


# ── cambiar la fecha ──


def test_mover_a_un_dia_ocupado_no_borra_lo_de_aquel_dia(store):
    ses = _abrir(store)
    clave = ses.ejercicios[0].clave
    _antes(store, clave, 80, 5, dias=1)
    _hacer(store, ses, 0, 0, 40, 10)
    with pytest.raises(S.FechaOcupada) as err:
        S.mover_fecha(store, ses, AYER)
    assert err.value.claves == [clave]
    assert _series(store, AYER, clave) == [{"weight": 80.0, "reps": 5}] * 3
    assert _series(store, HOY, clave) == [{"weight": 40.0, "reps": 10}]
    assert ses.fecha == HOY.isoformat()


def test_tampoco_si_el_ejercicio_ocupado_aun_no_se_ha_hecho(store):
    """Marcarlo después lo habría reescrito."""
    ses = _abrir(store)
    _antes(store, ses.ejercicios[2].clave, 80, 5, dias=1)
    _hacer(store, ses, 0, 0, 40, 10)
    with pytest.raises(S.FechaOcupada):
        S.mover_fecha(store, ses, AYER)


def test_mover_a_un_dia_libre_y_descartar(store):
    ses = _abrir(store)
    clave = ses.ejercicios[0].clave
    _hacer(store, ses, 0, 0, 40, 10)
    S.mover_fecha(store, ses, AYER)
    assert _series(store, HOY, clave) is None
    assert _series(store, AYER, clave) == [{"weight": 40.0, "reps": 10}]
    assert S.cargar_borrador(store).fecha == AYER.isoformat()
    S.descartar(store, ses)
    assert store.get_all() == []


def test_si_falla_a_medias_el_dia_viejo_sigue_entero(store, monkeypatch):
    ses = _abrir(store)
    _hacer(store, ses, 0, 0, 40, 10)
    _hacer(store, ses, 1, 0, 30, 10)
    antes = [(w.date, w.exercise, w.sets) for w in store.get_all()]
    bueno, veces = store.replace_workout, []

    def rompe(entry):
        veces.append(entry)
        if len(veces) == 2:
            raise OSError("disco lleno")
        return bueno(entry)

    monkeypatch.setattr(store, "replace_workout", rompe)
    with pytest.raises(OSError):
        S.mover_fecha(store, ses, AYER)
    assert ses.fecha == HOY.isoformat()
    assert [(w.date, w.exercise, w.sets) for w in store.get_all()] == antes


def test_la_pantalla_explica_por_que_no_cambia_la_fecha(app):
    app.empezar(1, 0)
    clave = app.sesion.ejercicios[0].clave
    _antes(app.store, clave, 80, 5, dias=1)
    app.pantallas["entreno"]._mover_fecha(AYER)
    assert nombres_es.ejercicio(clave) in _avisos(app)
    assert app.sesion.fecha == HOY.isoformat()


# ── máquina ocupada ──


def _claves_ofrecidas():
    return sorted(
        {
            exercise_key(raw)
            for r in data.ofrecidas()
            for p in r.phases
            for d in r.days_for_phase(p.id)
            for raw in d.exercises
        }
    )


@pytest.mark.parametrize("clave", _claves_ofrecidas())
def test_cada_sustituto_esta_en_espanol_y_tiene_dibujo(store, clave):
    ses = _abrir(store)
    ses.ejercicios = [S.EjercicioSesion(clave=clave, raw=clave)]
    opciones = S.sustitutos(ses, 0)
    # El empuje de cadera no tiene otro que valga: la pantalla lo dice.
    assert opciones or clave == "Hip Thrust", clave
    for a in opciones:
        assert movimiento.ruta_clip(a.key), a.key
        assert nombres_es.ejercicio(a.key) != a.key, a.key


def test_sustituir_sin_nada_hecho_ocupa_su_sitio(store):
    ses = _abrir(store)
    antes = ses.ejercicios[0]
    nueva = S.sustitutos(ses, 0)[0].key
    assert S.sustituir(store, ses, 0, nueva) == 0
    e = ses.ejercicios[0]
    assert e.clave == nueva
    assert (len(e.series), e.objetivo) == (len(antes.series), antes.objetivo)
    assert antes.clave not in [x.clave for x in ses.ejercicios]


def test_sustituir_a_medias_conserva_lo_hecho(store):
    ses = _abrir(store)
    vieja, total = ses.ejercicios[0].clave, len(ses.ejercicios[0].series)
    _hacer(store, ses, 0, 0, 40, 10)
    nueva = S.sustitutos(ses, 0)[0].key
    assert S.sustituir(store, ses, 0, nueva) == 1
    assert [len(e.series) for e in ses.ejercicios[:2]] == [1, total - 1]
    assert ses.ejercicios[0].completo
    _hacer(store, ses, 1, 0, 30, 10)
    assert _series(store, HOY, vieja) == [{"weight": 40.0, "reps": 10}]
    assert _series(store, HOY, nueva) == [{"weight": 30.0, "reps": 10}]


def test_no_se_ofrece_uno_que_ya_esta_en_el_entreno(store):
    ses = _abrir(store)
    nueva = S.sustitutos(ses, 0)[0].key
    S.anadir_ejercicio(store, ses, nueva)
    assert nueva not in [a.key for a in S.sustitutos(ses, 0)]
    with pytest.raises(ValueError):
        S.sustituir(store, ses, 0, nueva)


def test_el_plan_no_cambia_al_sustituir(app):
    app.empezar(1, 0)
    plan = list(data.active_routine().days_for_phase(1)[0].exercises)
    app.pantallas["entreno"]._cambiar_ejercicio()
    hoja = app.page.open.call_args[0][0]
    _clics(hoja.content)[0].on_click(None)
    assert app.sesion.ejercicios[0].clave != exercise_key(plan[0])
    assert data.active_routine().days_for_phase(1)[0].exercises == plan
    assert "Solo por hoy" in _avisos(app)


# ── discos y calentamiento ──


@pytest.mark.parametrize(
    ("clave", "si"),
    [
        ("Barbell Bench Press", True),
        ("Squat", True),
        ("Leg Press", False),
        ("Lateral Raises", False),
        ("Pull-ups", False),
        ("T-Bar Row", False),
        ("Smith Bench Press", False),
    ],
)
def test_que_ejercicios_llevan_barra(clave, si):
    assert B.lleva_barra(clave) is si


@pytest.mark.parametrize(
    ("peso", "barra", "texto"),
    [
        (70, 20, "Por lado: 20 + 5 (barra de 20 kg)"),
        (62.5, 20, "Por lado: 20 + 1,25 (barra de 20 kg)"),
        (20, 20, "Solo la barra de 20 kg"),
        (61, 20, "Por lado: 20 (barra de 20 kg). Lo más cerca: 60 kg"),
        (10, 20, ""),
        (None, 20, ""),
        (27.5, 7.5, "Por lado: 10 (barra de 7,5 kg)"),
    ],
)
def test_linea_de_discos(peso, barra, texto):
    from gym_tools import Bar

    assert B.linea(peso, Bar("x", barra)) == texto


def test_los_discos_suman_siempre_el_peso():
    from gym_tools import plate_breakdown

    for barra in B.BARRAS:
        for k in range(0, 121):
            total = barra.weight + 2.5 * k
            s = plate_breakdown(total, barra)
            if s.exact:
                assert barra.weight + 2 * sum(s.per_side) == pytest.approx(total)
                assert list(s.per_side) == sorted(s.per_side, reverse=True)


def test_la_barra_elegida_se_recuerda_por_ejercicio(store):
    B.elegir_barra(store, "Squat", 15)
    assert B.barra_de(store, "Squat").weight == 15
    assert B.barra_de(store, "Barbell Bench Press").weight == 20
    store.set_pref(B.BARRAS_PREF, "{roto")
    assert B.barra_de(store, "Squat").weight == 20
    store.set_pref(B.BARRAS_PREF, "[]")
    assert B.barra_de(store, "Squat").weight == 20


def test_el_calentamiento_va_delante_y_no_se_repite(store):
    ses = _abrir(store)
    total = len(ses.ejercicios[0].series)
    rampa = B.calentamiento(80, B.BARRAS[0])
    pesos = [w.weight for w in rampa]
    assert pesos == sorted(pesos) and pesos[-1] < 80
    for _ in range(2):
        assert S.anadir_calentamiento(store, ses, 0, rampa) == len(rampa)
        assert [s.tipo for s in ses.ejercicios[0].series] == ["warmup"] * len(rampa) + [
            "normal"
        ] * total
    assert store.get_all() == []  # nada se guarda sin marcarlo


def test_el_calentamiento_no_pide_discos_de_1_25():
    for kg in range(25, 200, 5):
        for w in B.calentamiento(kg, B.BARRAS[0]):
            assert 1.25 not in w.plates.per_side
            assert w.weight < kg


def test_el_peso_de_la_calculadora_pasa_a_las_series_sin_peso(store):
    ses = _abrir(store)
    rampa = B.calentamiento(80, B.BARRAS[0])
    ses.ejercicios[0].series[0].peso = "75"
    S.anadir_calentamiento(store, ses, 0, rampa, 80)
    trabajo = [s for s in ses.ejercicios[0].series if s.tipo == "normal"]
    assert [s.peso_final() for s in trabajo] == [75] + [80] * (len(trabajo) - 1)


@pytest.mark.parametrize("tipo", ["warmup", "normal"])
def test_marcar_un_peldano_no_aplana_la_rampa(store, tipo):
    """Lo vio el emulador: marcar 30 dejaba 30 en todo el calentamiento."""
    ses = _abrir(store)
    ses.ejercicios[0].series = [
        S.Serie(tipo=tipo, peso_sug=p, reps_sug="5") for p in ("30", "40", "55")
    ]
    for j in range(3):
        S.marcar(store, ses, 0, j)
    assert [s.peso for s in ses.ejercicios[0].series] == ["30", "40", "55"]


def test_si_cambias_el_peso_las_siguientes_iguales_lo_siguen(store):
    ses = _abrir(store)
    ses.ejercicios[0].series = [S.Serie(peso_sug="60", reps_sug="8") for _ in range(3)]
    _hacer(store, ses, 0, 0, "62,5", 8)
    assert [s.peso_sug for s in ses.ejercicios[0].series[1:]] == ["62,5", "62,5"]


def test_la_linea_de_discos_sigue_a_lo_que_escribes(app):
    i = next(
        k
        for k, d in enumerate(data.active_routine().days_for_phase(1))
        if B.lleva_barra(exercise_key(d.exercises[0]))
    )
    app.empezar(1, i)
    ent = app.pantallas["entreno"]
    peso, _ = _campos(app, 0)
    peso.value = "70"
    peso.on_change(MagicMock(control=peso))
    assert "Por lado: 20 + 5" in " ".join(_textos(ent._discos))


# ── récords ──


def test_la_primera_vez_no_es_record(store):
    ses = _abrir(store)
    _hacer(store, ses, 0, 0, 100, 10)
    assert S.record_de_serie(store, ses, 0, 0) is None


def test_record_de_peso_y_de_mejor_serie(store):
    ses = _abrir(store)
    _antes(store, ses.ejercicios[0].clave, 60, 8)
    _hacer(store, ses, 0, 0, 60, 8)
    assert S.record_de_serie(store, ses, 0, 0) is None  # igualar no es batir
    _hacer(store, ses, 0, 1, 60, 10)
    assert "tu mejor serie" in S.record_de_serie(store, ses, 0, 1).texto
    _hacer(store, ses, 0, 2, 62.5, 6)
    assert S.record_de_serie(store, ses, 0, 2).texto == "¡Récord! 62,5 kg × 6: tu peso más alto."
    assert S.records_de_sesion(store, ses) == [ses.ejercicios[0].clave]


def test_el_calentamiento_y_el_peso_corporal_no_dan_record(store):
    ses = _abrir(store)
    _antes(store, ses.ejercicios[0].clave, 60, 8)
    ses.ejercicios[0].series[0].tipo = "warmup"
    _hacer(store, ses, 0, 0, 100, 8)
    assert S.record_de_serie(store, ses, 0, 0) is None
    _hacer(store, ses, 0, 1, "", 30)
    assert S.record_de_serie(store, ses, 0, 1) is None


def test_el_record_se_celebra_y_sale_al_terminar(app):
    clave = exercise_key(data.active_routine().days_for_phase(1)[0].exercises[0])
    _antes(app.store, clave, 40, 8)
    app.empezar(1, 0)
    peso, reps = _campos(app, 0)
    peso.value, reps.value = "50", "8"
    _fila_check(app, 0).on_click(None)
    assert "¡Récord!" in _avisos(app)
    app.pantallas["entreno"]._pedir_terminar()
    dlg = app.page.open.call_args[0][0]
    assert "Récords de hoy: " + nombres_es.ejercicio(clave) in " ".join(_textos(dlg))


# ── por qué ese peso ──


@pytest.mark.parametrize(
    ("dias", "peso", "reps", "dice"),
    [
        (7, 40, 30, "Sube a "),
        (7, 40, None, "Mismo peso"),
        (90, 40, 30, "Vuelves después de 90 días"),
    ],
)
def test_el_motivo_del_peso(store, dias, peso, reps, dice):
    raw = data.active_routine().days_for_phase(1)[0].exercises[0]
    from progression import parse_scheme

    esquema = parse_scheme(raw, data.active_routine().phases[0].scheme)
    _antes(
        store,
        exercise_key(raw),
        peso,
        reps or esquema.reps_low,
        dias=dias,
        series=esquema.sets or 3,
    )
    motivo = _abrir(store).ejercicios[0].motivo
    assert motivo.startswith(dice), motivo


def test_sin_historial_no_hay_motivo(store):
    assert not any(e.motivo for e in _abrir(store).ejercicios)


def test_un_borrador_de_la_version_anterior_se_abre(store):
    """La 1.3.0 no guardaba `motivo` ni la fecha de `previas`."""
    import json

    ses = _abrir(store)
    _hacer(store, ses, 0, 0, 40, 10)
    viejo = json.loads(ses.a_json())
    for e in viejo["ejercicios"]:
        e.pop("motivo")
    viejo["previas"] = {
        ses.ejercicios[1].clave: {"sets": [{"weight": 1.0, "reps": 1}], "note": "", "grupo": "x"}
    }
    store.set_pref(S.SESION_PREF, json.dumps(viejo))
    otra = S.cargar_borrador(store)
    assert otra is not None and otra.series_hechas == 1
    S.descartar(store, otra)
    assert _series(store, HOY, ses.ejercicios[0].clave) is None
    assert _series(store, HOY, ses.ejercicios[1].clave) == [{"weight": 1.0, "reps": 1}]


def test_un_borrador_viejo_que_se_mueve_no_inventa_entrenos(store):
    """Lo vio el emulador: al descartar, lo de otro entreno de hoy aparecía también ayer."""
    import json

    _antes(store, "Squat", 60, 6, dias=0, series=1)
    ses = _abrir(store)
    _hacer(store, ses, 0, 0, 40, 10)
    viejo = json.loads(ses.a_json())
    for p in viejo["previas"].values():
        p.pop("fecha")
    store.set_pref(S.SESION_PREF, json.dumps(viejo))
    otra = S.cargar_borrador(store)
    S.mover_fecha(store, otra, AYER)
    S.descartar(store, otra)
    assert [(w.date, w.exercise) for w in store.get_all()] == [(HOY.isoformat(), "Squat")]


# ── un entreno abierto ──


def test_empezar_otro_dia_pregunta_si_hay_series_marcadas(app):
    app.empezar(1, 0)
    peso, reps = _campos(app, 0)
    peso.value, reps.value = "40", "10"
    _fila_check(app, 0).on_click(None)
    app.empezar(1, 1)
    assert app.sesion.dia_idx == 0
    dlg = app.page.open.call_args[0][0]
    _clics(dlg.actions[0])[-1].on_click(None)
    assert app.sesion.dia_idx == 1
    assert len(app.store.get_all()) == 1


def test_lo_borrado_en_historial_no_vuelve(app):
    app.empezar(1, 0)
    ses, clave = app.sesion, app.sesion.ejercicios[0].clave
    _hacer(app.store, ses, 0, 0, 40, 10)
    app.ir("historial")
    app.pantallas["historial"]._borrar(ses.fecha, clave)
    _clics(app.page.open.call_args[0][0].actions[0])[-1].on_click(None)
    assert app.store.get_all() == []
    _hacer(app.store, ses, 0, 1, 40, 8)
    assert _series(app.store, HOY, clave) == [{"weight": 40.0, "reps": 8}]


def test_lo_que_pinta_flutter_tambien_va_en_espanol(tmp_path, monkeypatch):
    import main

    monkeypatch.setattr(main, "Storage", lambda: Storage(f"sqlite+pysqlite:///{tmp_path}/l.db"))
    page = MagicMock()
    page.overlay = []
    page.width, page.height = 412, 900
    main.main(page)
    conf = page.locale_configuration
    assert conf.current_locale.language_code == "es"
    assert [x.language_code for x in conf.supported_locales] == ["es"]


# ── tocar todo ──


def _se_puede_tocar(app) -> list:
    if app.page.open.call_args_list:
        ultimo = app.page.open.call_args_list[-1][0][0]
        partes = [getattr(ultimo, "content", None), *(getattr(ultimo, "actions", None) or [])]
        abiertos = [c for p in partes if isinstance(p, ft.Control) for c in _clics(p)]
        if abiertos and not isinstance(ultimo, ft.SnackBar):
            return abiertos
    return _clics(app.zona.content) + _clics(app.barra.content)


@pytest.mark.parametrize("semilla", range(8))
def test_tocar_botones_al_azar_nunca_rompe_una_pantalla(app, semilla, tmp_path, monkeypatch):
    """Un mono con el móvil: cualquier botón visible, en cualquier orden."""
    from theme import C

    monkeypatch.setenv("FLET_APP_STORAGE_DATA", str(tmp_path))  # «Guardar copia» escribe ahí
    azar = random.Random(semilla)
    try:
        for _ in range(120):
            control = azar.choice(_se_puede_tocar(app))
            app.page.open.reset_mock()
            evento = MagicMock(control=control, files=None)
            control.on_click(evento)
            visto = " ".join(_textos(app.zona.content))
            assert "Algo ha fallado" not in visto, visto
            filas = app.store.get_all()
            assert len({(w.date, w.exercise) for w in filas}) == len(filas)
            if app.sesion is not None:
                assert sum(len(w.sets) for w in app.store.get_workouts_on(app.sesion.fecha)) >= (
                    app.sesion.series_hechas
                )
    finally:
        app.cambiar_tema("papel")
        assert C.palette.name == "papel"


def test_con_tres_anos_de_historial_sigue_agil(app):
    """150 entrenos al año durante tres: ninguna pantalla puede tardar un segundo en un PC."""
    dias = data.active_routine().days_for_phase(1)
    from sqlalchemy.orm import Session

    from storage import Entreno

    with Session(app.store._engine) as s:
        for n in range(450):
            d = dias[n % len(dias)]
            for raw in d.exercises:
                s.add(
                    Entreno(
                        fecha=HOY - timedelta(days=2 + n * 2),
                        ejercicio=exercise_key(raw),
                        grupo=d.name,
                        creado=datetime.now(),
                        fase=1,
                        series=[{"weight": 40.0 + n % 20, "reps": 10}] * 4,
                    )
                )
        s.commit()
    tiempos = {}
    for paso, hacer in {
        "hoy": lambda: app.ir("hoy"),
        "plan": lambda: app.ir("plan"),
        "historial": lambda: app.ir("historial"),
        "empezar": lambda: app.empezar(1, 0),
        "marcar": lambda: _fila_check(app, 0).on_click(None),
        "siguiente": lambda: app.pantallas["entreno"]._siguiente(),
    }.items():
        t = time.perf_counter()
        hacer()
        tiempos[paso] = round(time.perf_counter() - t, 3)
    print(tiempos)
    assert max(tiempos.values()) < 1.0, tiempos


# ── empezar el plan ──


def _plan_elegido(store, dia):
    data.set_active_routine("if-super-saiyajin")
    S.empezar_programa(store, dia)


def _entreno_de(store, dia, nombre, ejercicio="Leg Press", series=3, peso=60, reps=8):
    store.save_workout(
        WorkoutEntry(
            date=dia.isoformat(),
            exercise=ejercicio,
            sets=[{"weight": float(peso), "reps": reps}] * series,
            muscle_group=nombre,
            phase=1,
        )
    )


def test_al_empezar_de_nuevo_toca_el_dia_1_aunque_haya_historial(store):
    _entreno_de(store, AYER, "Empuje")
    data.set_active_routine("if-super-saiyajin")
    assert S.dia_siguiente(store, 1) == 3
    _plan_elegido(store, HOY)
    assert S.dia_siguiente(store, 1) == 0
    assert S.fase_actual(store) == 1
    _entreno_de(store, HOY, "Torso")
    assert S.dia_siguiente(store, 1) == 1


def test_la_semana_del_plan_se_dice(store):
    lunes = HOY - timedelta(days=HOY.weekday())
    _plan_elegido(store, lunes)
    assert S.semana_del_plan(store) == "Semana 1 de 12"
    _plan_elegido(store, lunes - timedelta(weeks=5))
    assert S.semana_del_plan(store) == "Semana 6 de 12"
    S.fijar_fase(store, 1)
    assert S.semana_del_plan(store) == ""


# ── cambiar de plan con un entreno abierto ──


def _elegir_plan(app, nombre):
    app.ir("ajustes")
    app.page.open.reset_mock()
    app.pantallas["ajustes"]._elegir_rutina()
    dlg = app.page.open.call_args[0][0]
    fila = next(f for f in dlg.content.content.controls if nombre in _textos(f))
    app.page.open.reset_mock()
    fila.on_click(None)


def _si(app):
    """Pulsa el botón de aceptar del último diálogo abierto."""
    dlg = app.page.open.call_args_list[-1][0][0]
    dlg.actions[0].controls[1].on_click(None)


def _plan_en_hoy(app):
    from exercises import exercise_key as clave

    esperado = data.active_routine().days_for_phase(1)[0].exercises[0]
    return app.actual == "hoy" and nombres_es.ejercicio(clave(esperado)) in _textos(
        app.zona.content
    )


def test_un_entreno_sin_marcar_no_impide_cambiar_de_plan(app):
    app.empezar(1, 0)
    _elegir_plan(app, "Super Saiyajin")
    assert data.active_routine().id == "if-super-saiyajin"
    assert app.store.get_pref("routine") == "if-super-saiyajin"
    assert app.sesion is None and S.cargar_borrador(app.store) is None
    assert _plan_en_hoy(app)


def test_con_series_marcadas_pregunta_y_las_conserva(app):
    app.empezar(1, 0)
    _hacer(app.store, app.sesion, 0, 0, 40, 10)
    _elegir_plan(app, "Super Saiyajin")
    assert data.active_routine().id == "if-intermedio"
    assert app.sesion is not None
    _si(app)
    assert data.active_routine().id == "if-super-saiyajin"
    assert app.sesion is None
    assert [w.sets[0]["weight"] for w in app.store.get_all()] == [40.0]
    assert app.actual == "hoy"


def test_volver_a_la_semana_1_con_un_entreno_abierto(app):
    app.empezar(1, 0)
    app.ir("ajustes")
    app.page.open.reset_mock()
    app.pantallas["ajustes"]._empezar_de_nuevo()
    _si(app)
    assert app.sesion is None
    assert _plan_en_hoy(app)
