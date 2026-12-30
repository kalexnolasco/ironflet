"""Los planes de IronFlet (planes.py): todo lo que prescriben lo entiende la app."""

import data  # noqa: F401 - primero: data registra los planes
import planes
from exercise_images import EXERCISE_IMAGE
from exercises import exercise_key
from progression import parse_scheme
from tecnica import tecnica_de


def _ejercicios():
    for r in planes.PLANES:
        for f in r.phases:
            for d in r.days_for_phase(f.id):
                for x in d.exercises:
                    yield r, f, x


def test_estan_en_la_app_y_delante():
    assert [r.id for r in data.ROUTINES[: len(planes.PLANES)]] == [r.id for r in planes.PLANES]


def test_cada_ejercicio_tiene_su_tecnica_y_su_esquema():
    malos = [
        x
        for _, f, x in _ejercicios()
        if exercise_key(x) not in EXERCISE_IMAGE
        or not tecnica_de(exercise_key(x))
        or "[" not in x
        or not parse_scheme(x, f.scheme).is_known()
    ]
    assert malos == []


def test_cada_plan_tiene_para_quien_y_dias_por_semana():
    ids = {r.id for r in planes.PLANES}
    assert set(planes.PARA_QUIEN) == ids == set(planes.DIAS_SEMANA)


def test_las_fases_van_seguidas():
    for r in planes.PLANES:
        siguiente = 1
        for f in r.phases:
            primera, _, ultima = f.weeks.partition("-")
            assert int(primera) == siguiente, (r.id, f.weeks)
            siguiente = int(ultima or primera) + 1


def test_la_app_solo_ofrece_nuestros_planes():
    """Las rutinas viejas siguen en el código (historial, copias), pero no se eligen."""
    ofrecidas = [r.id for r in data.ofrecidas()]
    assert ofrecidas == [r.id for r in planes.PLANES]
    assert "cambiatufisico" in data.RETIRADAS
    assert not any("cambia" in r.name.lower() for r in data.ofrecidas())


def test_una_rutina_retirada_pasa_al_plan_por_defecto():
    assert data.rutina_vigente("cambiatufisico") == data.PLAN_POR_DEFECTO
    assert data.rutina_vigente(None) == data.PLAN_POR_DEFECTO
    assert data.rutina_vigente("no-existe") == data.PLAN_POR_DEFECTO
    assert data.rutina_vigente("if-fuerza") == "if-fuerza"
    assert data.PLAN_POR_DEFECTO in {r.id for r in planes.PLANES}


def test_la_descarga_de_super_saiyajin_son_dos_series():
    r = planes.SAIYAJIN
    descargas = [f for f in r.phases if f.weeks in ("6", "12")]
    assert len(descargas) == 2
    for fase in descargas:
        for d in r.days_for_phase(fase.id):
            assert [parse_scheme(x, fase.scheme).sets for x in d.exercises] == [2] * len(
                d.exercises
            ), (fase.id, d.name)


def test_super_saiyajin_va_a_tope_desde_la_semana_1():
    """Alex lo quiere así: duro desde el primer día. No se suaviza sin preguntarle."""
    r = planes.SAIYAJIN
    assert [f.weeks for f in r.phases] == ["1-5", "6", "7-11", "12"]
    series = [
        sum(parse_scheme(x, f.scheme).sets for d in r.days_for_phase(f.id) for x in d.exercises)
        for f in r.phases
    ]
    assert series == [93, 56, 93, 56]


def test_guerrera_ensena_tres_dias_y_despues_aprieta():
    r = planes.GUERRERA
    assert [f.weeks for f in r.phases] == ["1-3", "4-7", "8", "9-12"]
    assert [len(r.days_for_phase(f.id)) for f in r.phases] == [3, 4, 4, 4]
    series = [
        sum(parse_scheme(x, f.scheme).sets for d in r.days_for_phase(f.id) for x in d.exercises)
        for f in r.phases
    ]
    assert series == [47, 75, 48, 75]
