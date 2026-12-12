"""La sesión de entreno: cada ✓ guarda, moverse nunca se bloquea.

Son las dos quejas de la gente que usa la app, convertidas en tests: «el
historial no se guarda bien» y «a veces no puedo pasar al siguiente ejercicio».
"""

from __future__ import annotations

import time
from datetime import date, timedelta

import pytest

import data
import sesion as S
from storage import Storage, WorkoutEntry


@pytest.fixture
def store(tmp_path):
    st = Storage(f"sqlite+pysqlite:///{tmp_path}/s.db")
    data.set_active_routine("cambiatufisico")
    return st


def _dia(fase=1, idx=0):
    return data.active_routine().days_for_phase(fase)[idx]


def _abrir(store, fase=1, idx=0, fecha=None):
    return S.nueva_sesion(store, _dia(fase, idx), fase_id=fase, dia_idx=idx, fecha=fecha)


# ── números ──


@pytest.mark.parametrize(
    ("texto", "esperado"),
    [("62,5", 62.5), ("60", 60.0), (" 40 kg", 40.0), ("", None), ("abc", None), ("-5", None)],
)
def test_leer_peso(texto, esperado):
    assert S.leer_peso(texto) == esperado


@pytest.mark.parametrize(("texto", "esperado"), [("12", 12), ("0", None), ("", None), ("x", None)])
def test_leer_reps(texto, esperado):
    assert S.leer_reps(texto) == esperado


def test_fmt_peso():
    assert S.fmt_peso(62.5) == "62,5"
    assert S.fmt_peso(60.0) == "60"
    assert S.fmt_peso(None) == ""


# ── la regla: cada ✓ guarda ──


def test_abrir_un_dia_trae_todos_sus_ejercicios(store):
    s = _abrir(store)
    assert [e.raw for e in s.ejercicios] == _dia().exercises
    assert all(e.series for e in s.ejercicios)
    assert s.dia == _dia().name


def test_marcar_una_serie_la_escribe_ya_en_el_historial(store):
    s = _abrir(store)
    serie = s.ejercicios[0].series[0]
    serie.peso, serie.reps = "60", "10"
    assert S.marcar(store, s, 0, 0) is True
    hoy = store.get_workouts_on(s.fecha)
    assert len(hoy) == 1
    assert hoy[0].exercise == s.ejercicios[0].clave
    assert hoy[0].sets == [{"weight": 60.0, "reps": 10}]
    assert hoy[0].muscle_group == _dia().name


def test_marcar_con_campos_vacios_usa_la_sugerencia(store):
    s = _abrir(store)
    serie = s.ejercicios[0].series[0]
    serie.peso, serie.reps, serie.peso_sug, serie.reps_sug = "", "", "50", "12"
    S.marcar(store, s, 0, 0)
    assert serie.peso == "50" and serie.reps == "12"
    assert store.get_workouts_on(s.fecha)[0].sets == [{"weight": 50.0, "reps": 12}]


def test_sin_reps_ni_sugerencia_no_se_puede_marcar(store):
    s = _abrir(store)
    serie = s.ejercicios[0].series[0]
    serie.reps = serie.reps_sug = ""
    with pytest.raises(S.SerieInvalida):
        S.marcar(store, s, 0, 0)
    assert store.get_workouts_on(s.fecha) == []


def test_lo_sugerido_sin_marcar_nunca_llega_al_historial(store):
    s = _abrir(store)
    for e in s.ejercicios:
        for x in e.series:
            x.peso_sug, x.reps_sug = "40", "10"
    S.guardar_borrador(store, s)
    assert store.get_workouts_on(s.fecha) == []


def test_varias_series_son_una_sola_fila_sin_duplicar(store):
    s = _abrir(store)
    e = s.ejercicios[0]
    for j in range(len(e.series)):
        e.series[j].peso, e.series[j].reps = "60", "10"
        S.marcar(store, s, 0, j)
    filas = [w for w in store.get_workouts_on(s.fecha) if w.exercise == e.clave]
    assert len(filas) == 1
    assert len(filas[0].sets) == len(e.series)


def test_desmarcar_la_ultima_serie_borra_la_fila(store):
    s = _abrir(store)
    x = s.ejercicios[0].series[0]
    x.peso, x.reps = "60", "10"
    S.marcar(store, s, 0, 0)
    S.marcar(store, s, 0, 0)
    assert store.get_workouts_on(s.fecha) == []


def test_editar_una_serie_hecha_reescribe(store):
    s = _abrir(store)
    x = s.ejercicios[0].series[0]
    x.peso, x.reps = "60", "10"
    S.marcar(store, s, 0, 0)
    S.editar(store, s, 0, 0, "peso", "62,5")
    assert store.get_workouts_on(s.fecha)[0].sets[0]["weight"] == 62.5


def test_editar_reps_a_vacio_desmarca(store):
    s = _abrir(store)
    x = s.ejercicios[0].series[0]
    x.peso, x.reps, x.reps_sug = "60", "10", ""
    S.marcar(store, s, 0, 0)
    S.editar(store, s, 0, 0, "reps", "")
    assert x.hecha is False
    assert store.get_workouts_on(s.fecha) == []


def test_una_serie_mas_despues_de_guardar_tambien_se_guarda(store):
    """La app vieja decía «ya guardado, no se puede registrar dos veces»."""
    s = _abrir(store)
    e = s.ejercicios[0]
    e.series[0].peso, e.series[0].reps = "60", "10"
    S.marcar(store, s, 0, 0)
    j = S.anadir_serie(store, s, 0)
    e.series[j].peso, e.series[j].reps = "60", "8"
    S.marcar(store, s, 0, j)
    assert len(store.get_workouts_on(s.fecha)[0].sets) == 2


def test_calentamiento_se_guarda_con_su_tipo_y_no_cuenta_volumen(store):
    s = _abrir(store)
    x = s.ejercicios[0].series[0]
    x.tipo = "normal"
    assert S.cambiar_tipo(store, s, 0, 0) == "warmup"
    x.peso, x.reps = "20", "15"
    S.marcar(store, s, 0, 0)
    assert store.get_workouts_on(s.fecha)[0].sets[0]["type"] == "warmup"
    assert s.volumen() == 0


def test_quitar_una_serie_hecha_reescribe(store):
    s = _abrir(store)
    e = s.ejercicios[0]
    for j in (0, 1):
        e.series[j].peso, e.series[j].reps = "60", "10"
        S.marcar(store, s, 0, j)
    S.quitar_serie(store, s, 0, 0)
    assert len(store.get_workouts_on(s.fecha)[0].sets) == 1


def test_la_nota_viaja_con_la_fila(store):
    s = _abrir(store)
    x = s.ejercicios[0].series[0]
    x.peso, x.reps = "60", "10"
    S.marcar(store, s, 0, 0)
    S.poner_nota(store, s, 0, "molestia en el hombro")
    assert store.get_workouts_on(s.fecha)[0].note == "molestia en el hombro"


def test_la_fecha_atrasada_va_a_ese_dia(store):
    ayer = date.today() - timedelta(days=1)
    s = _abrir(store, fecha=ayer)
    x = s.ejercicios[0].series[0]
    x.peso, x.reps = "60", "10"
    S.marcar(store, s, 0, 0)
    assert store.get_workouts_on(ayer)
    assert store.get_workouts_on(date.today()) == []


# ── moverse nunca se bloquea ──


def test_siguiente_y_anterior_siempre_funcionan_sin_marcar_nada(store):
    s = _abrir(store)
    n = len(s.ejercicios)
    for i in range(1, n):
        assert s.siguiente() == i
    assert s.siguiente() == n - 1  # en el último se queda, no rompe
    assert s.es_ultimo
    for i in range(n - 2, -1, -1):
        assert s.anterior() == i
    assert s.anterior() == 0


def test_ir_a_cualquier_ejercicio(store):
    s = _abrir(store)
    assert s.ir_a(2) == 2
    assert s.ir_a(99) == len(s.ejercicios) - 1
    assert s.ir_a(-3) == 0


def test_siguiente_pendiente_salta_los_completos(store):
    s = _abrir(store)
    e0 = s.ejercicios[0]
    for j in range(len(e0.series)):
        e0.series[j].peso, e0.series[j].reps = "60", "10"
        S.marcar(store, s, 0, j)
    s.ir_a(len(s.ejercicios) - 1)
    assert s.siguiente_pendiente() == 1


# ── borrador ──


def test_el_borrador_vuelve_tal_cual(store):
    s = _abrir(store)
    s.ejercicios[1].series[0].peso = "33"
    s.ir_a(1)
    S.guardar_borrador(store, s)
    otra = S.cargar_borrador(store)
    assert otra is not None
    assert otra.actual == 1
    assert otra.ejercicios[1].series[0].peso == "33"


def test_borrador_caducado_o_roto_no_vuelve(store):
    s = _abrir(store)
    S.guardar_borrador(store, s)
    assert S.cargar_borrador(store, ahora=time.time() + S.CADUCA_S + 10) is None
    store.set_pref(S.SESION_PREF, "{roto")
    assert S.cargar_borrador(store) is None


def test_cerrar_olvida_el_borrador_pero_no_el_historial(store):
    s = _abrir(store)
    x = s.ejercicios[0].series[0]
    x.peso, x.reps = "60", "10"
    S.marcar(store, s, 0, 0)
    S.cerrar(store)
    assert S.cargar_borrador(store) is None
    assert len(store.get_workouts_on(s.fecha)) == 1


def test_descartar_borra_lo_de_hoy(store):
    s = _abrir(store)
    x = s.ejercicios[0].series[0]
    x.peso, x.reps = "60", "10"
    S.marcar(store, s, 0, 0)
    assert S.descartar(store, s) == 1
    assert store.get_workouts_on(s.fecha) == []


def test_volver_a_abrir_el_mismo_dia_retoma_lo_hecho(store):
    s = _abrir(store)
    x = s.ejercicios[0].series[0]
    x.peso, x.reps = "60", "10"
    S.marcar(store, s, 0, 0)
    S.cerrar(store)
    otra = _abrir(store)
    assert otra.ejercicios[0].series[0].hecha
    assert otra.ejercicios[0].series[0].peso == "60"
    # y marcar otra serie no duplica la fila
    y = otra.ejercicios[0].series[1]
    y.peso, y.reps = "60", "9"
    S.marcar(store, otra, 0, 1)
    assert len(store.get_workouts_on(otra.fecha)) == 1
    assert len(store.get_workouts_on(otra.fecha)[0].sets) == 2


# ── qué toca hoy ──


def test_dia_siguiente_sin_historial_es_el_primero(store):
    assert S.dia_siguiente(store, 1) == 0


def test_dia_siguiente_sigue_al_ultimo_entrenado(store):
    dias = data.active_routine().days_for_phase(1)
    ayer = (date.today() - timedelta(days=1)).isoformat()
    store.save_workout(WorkoutEntry(ayer, "x", dias[0].name, 1, [{"weight": 1, "reps": 1}]))
    assert S.dia_siguiente(store, 1) == 1
    store.save_workout(WorkoutEntry(ayer, "y", dias[-1].name, 1, [{"weight": 1, "reps": 1}]))
    assert S.dia_siguiente(store, 1) == 0


def test_terminado_hoy_la_proxima_vez_toca_el_siguiente(store):
    """En el emulador: terminar el Día 1 y que Hoy volviera a ofrecer el Día 1."""
    dias = data.active_routine().days_for_phase(1)
    assert S.hecho_hoy(store, 1) is None
    hoy = date.today().isoformat()
    store.save_workout(WorkoutEntry(hoy, "x", dias[1].name, 1, [{"weight": 1, "reps": 1}]))
    assert S.hecho_hoy(store, 1) == 1
    assert S.dia_siguiente(store, 1) == 2 % len(dias)


def test_anadir_ejercicio_no_duplica(store):
    s = _abrir(store)
    n = len(s.ejercicios)
    assert S.anadir_ejercicio(store, s, s.ejercicios[0].raw) == 0
    i = S.anadir_ejercicio(store, s, "Plank")
    assert i == n and len(s.ejercicios) == n + 1


def test_la_copia_de_seguridad_no_arrastra_el_entreno_a_medias():
    from workout_draft import EPHEMERAL_PREF_KEYS

    assert S.SESION_PREF in EPHEMERAL_PREF_KEYS


def test_lo_que_levantas_se_propone_en_las_series_que_faltan(store):
    s = _abrir(store)
    e = s.ejercicios[0]
    assert len(e.series) >= 3
    e.series[0].peso, e.series[0].reps = "40", "12"
    e.series[2].peso = "45"  # lo ya escrito no se toca
    S.marcar(store, s, 0, 0)
    assert e.series[1].peso_sug == "40"
    assert e.series[2].peso == "45"
    # Marcar la 2 sin escribir nada usa los 40 propuestos.
    e.series[1].reps = "12"
    S.marcar(store, s, 0, 1)
    assert store.get_workouts_on(s.fecha)[0].sets[1]["weight"] == 40.0


def test_una_serie_sin_peso_se_reabre_vacia_no_a_cero(store):
    s = _abrir(store)
    serie = s.ejercicios[0].series[0]
    serie.peso, serie.reps = "", "12"
    S.marcar(store, s, 0, 0)
    otra = _abrir(store)
    assert otra.ejercicios[0].series[0].hecha
    assert otra.ejercicios[0].series[0].peso == ""


def test_descartar_al_volver_a_un_dia_terminado_no_borra_lo_que_ya_habia(store):
    """«Añadir series a hoy» y luego «Descartar»: el entreno de antes sigue entero."""
    s = _abrir(store)
    serie = s.ejercicios[0].series[0]
    serie.peso, serie.reps = "40", "12"
    S.marcar(store, s, 0, 0)
    S.poner_nota(store, s, 0, "banco 3")
    S.cerrar(store)
    antes = store.get_workouts_on(s.fecha)

    otra = _abrir(store)
    assert otra.ejercicios[0].nota == "banco 3"
    otra.ejercicios[0].series[1].peso, otra.ejercicios[0].series[1].reps = "45", "10"
    S.marcar(store, otra, 0, 1)
    otra.ejercicios[1].series[0].reps = "12"
    S.marcar(store, otra, 1, 0)
    assert len(store.get_workouts_on(s.fecha)) == 2

    S.descartar(store, otra)
    despues = store.get_workouts_on(s.fecha)
    assert [(w.exercise, w.sets, w.note) for w in despues] == [
        (w.exercise, w.sets, w.note) for w in antes
    ]


def test_marcar_al_volver_conserva_la_nota(store):
    s = _abrir(store)
    s.ejercicios[0].series[0].peso, s.ejercicios[0].series[0].reps = "40", "12"
    S.marcar(store, s, 0, 0)
    S.poner_nota(store, s, 0, "agarre ancho")
    S.cerrar(store)
    otra = _abrir(store)
    otra.ejercicios[0].series[1].reps = "10"
    S.marcar(store, otra, 0, 1)
    assert store.get_workouts_on(s.fecha)[0].note == "agarre ancho"


def test_anadir_un_ejercicio_que_ya_tiene_fila_hoy_la_retoma(store):
    s = _abrir(store, idx=0)
    clave = s.ejercicios[0].clave
    s.ejercicios[0].series[0].peso, s.ejercicios[0].series[0].reps = "40", "12"
    S.marcar(store, s, 0, 0)
    S.cerrar(store)
    otra = _abrir(store, idx=1)
    i = S.anadir_ejercicio(store, otra, clave)
    assert otra.ejercicios[i].hechas == 1
    otra.ejercicios[i].series[1].reps = "10"
    S.marcar(store, otra, i, 1)
    fila = next(w for w in store.get_workouts_on(s.fecha) if w.exercise == clave)
    assert len(fila.sets) == 2
