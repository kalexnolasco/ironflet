"""Miles de toques al azar, como los de un usuario, y ni una serie perdida.

Cada semilla abre un entreno sobre un historial de varias semanas y hace lo que
se le ocurre: marcar, desmarcar, editar, añadir, quitar, cambiar de ejercicio,
de fecha, cerrar la app a medias… Tras cada toque se comprueba lo único que no
puede fallar:

- lo marcado en pantalla es lo que hay en el historial de ese día;
- lo de los demás días no cambia nunca;
- el borrador devuelve la misma sesión;
- «Descartar» deja la base exactamente como estaba.

Mover un entreno a otro día borraba lo que hubiera allí (hasta la 1.3.0): ningún
test con un flujo escrito a mano lo había visto.
"""

from __future__ import annotations

import random
from datetime import date, timedelta

import pytest

import barra as B
import catalogo
import data
import sesion as S
from exercises import exercise_key
from storage import Storage, WorkoutEntry

HOY = date.today()


def _foto(store) -> dict[tuple[str, str], tuple]:
    """El historial entero: (día, ejercicio) → series y nota."""
    filas = store.get_all()
    foto = {(w.date, w.exercise): (w.sets, w.note, w.muscle_group, w.phase) for w in filas}
    assert len(foto) == len(filas), "dos filas del mismo ejercicio el mismo día"
    return foto


def _con_historial(tmp_path, azar: random.Random, rid: str) -> Storage:
    data.set_active_routine(rid)
    store = Storage(f"sqlite+pysqlite:///{tmp_path}/azar.db")
    rutina = data.active_routine()
    dias = rutina.days_for_phase(rutina.phases[0].id)
    for atras in range(0, 21):
        if azar.random() < 0.5:
            continue
        dia = azar.choice(dias)
        for raw in dia.exercises:
            if azar.random() < 0.7:
                store.save_workout(
                    WorkoutEntry(
                        date=(HOY - timedelta(days=atras)).isoformat(),
                        exercise=exercise_key(raw),
                        muscle_group=dia.name,
                        phase=rutina.phases[0].id,
                        sets=[{"weight": 20.0 + azar.randrange(20), "reps": 10}] * 3,
                        note=azar.choice([None, "molesta el hombro"]),
                    )
                )
    return store


def _toque(azar: random.Random, store, ses: S.Sesion) -> str:
    i = azar.randrange(len(ses.ejercicios))
    e = ses.ejercicios[i]
    j = azar.randrange(len(e.series)) if e.series else None
    accion = azar.choice(
        ["marcar"] * 6
        + ["editar"] * 3
        + ["serie", "quitar", "tipo", "nota", "mover", "sustituir", "anadir", "calentar", "ir"]
    )
    if accion == "marcar" and j is not None:
        try:
            S.marcar(store, ses, i, j)
        except S.SerieInvalida:
            e.series[j].reps = "8"
            S.marcar(store, ses, i, j)
    elif accion == "editar" and j is not None:
        campo = azar.choice(["peso", "reps"])
        S.editar(store, ses, i, j, campo, azar.choice(["", "12", "62,5", "0", "-3", "hola", "999"]))
    elif accion == "serie":
        S.anadir_serie(store, ses, i)
    elif accion == "quitar" and j is not None:
        S.quitar_serie(store, ses, i, j)
    elif accion == "tipo" and j is not None:
        S.cambiar_tipo(store, ses, i, j)
    elif accion == "nota":
        S.poner_nota(store, ses, i, azar.choice(["", "  bien ", "banco al 4"]))
    elif accion == "mover":
        destino = HOY - timedelta(days=azar.randrange(0, 25))
        antes = _foto(store)
        try:
            S.mover_fecha(store, ses, destino)
        except S.FechaOcupada:
            assert _foto(store) == antes
    elif accion == "sustituir":
        opciones = S.sustitutos(ses, i)
        if opciones:
            S.sustituir(store, ses, i, azar.choice(opciones).key)
    elif accion == "anadir":
        S.anadir_ejercicio(store, ses, azar.choice(NOMBRES))
    elif accion == "calentar":
        S.anadir_calentamiento(store, ses, i, B.calentamiento(60, B.barra_de(store, e.clave)))
    else:
        ses.ir_a(azar.randrange(-2, 20))
    S.guardar_borrador(store, ses)
    return accion


NOMBRES = [
    x if isinstance(x, str) else getattr(x, "name", None) or getattr(x, "nombre", "")
    for x in catalogo.buscar("")[:40]
]


def _comprobar(store, ses: S.Sesion, original: dict) -> None:
    foto = _foto(store)
    for e in ses.ejercicios:
        hechas = [s.como_dict() for s in e.series if s.hecha]
        guardado = foto.pop((ses.fecha, e.clave), None)
        assert (guardado[0] if guardado else []) == hechas, e.clave
        if guardado:
            assert guardado[1] == (e.nota.strip() or None)
    propias = {(p["fecha"], c) for c, p in ses.previas.items()}
    for llave, valor in original.items():
        if llave in foto:
            assert foto.pop(llave) == valor
        else:
            assert llave in propias or llave[0] == ses.fecha, f"se perdió {llave}"
    assert not foto, f"filas de más: {list(foto)}"


@pytest.mark.parametrize("rid", ["if-intermedio", "if-super-saiyajin", "cambiatufisico"])
@pytest.mark.parametrize("semilla", range(12))
def test_ningun_toque_pierde_una_serie(tmp_path, rid, semilla):
    azar = random.Random(f"{rid}-{semilla}")
    store = _con_historial(tmp_path, azar, rid)
    rutina = data.active_routine()
    fase = rutina.phases[0].id
    dias = rutina.days_for_phase(fase)
    idx = azar.randrange(len(dias))
    original = _foto(store)
    ses = S.nueva_sesion(store, dias[idx], fase_id=fase, dia_idx=idx)
    hechos = []
    for _ in range(60):
        hechos.append(_toque(azar, store, ses))
        _comprobar(store, ses, original)
        if azar.random() < 0.1:  # Android mata la app y se vuelve a abrir
            otra = S.cargar_borrador(store)
            assert otra == ses
            ses = otra
    S.descartar(store, ses)
    assert _foto(store) == original, hechos
    assert S.cargar_borrador(store) is None
