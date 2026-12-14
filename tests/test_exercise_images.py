"""Cada ejercicio de las rutinas tiene su dibujo, y el dibujo es nuestro.

Las fotos de la Free Exercise DB se quitaron (su README avisa de que no son de dominio público). Lo que queda es el
mapa nombre → slug y un clip dibujado por `scripts/dibujar_ejercicios.py` para cada slug. Estos tests fijan que no
falte ninguno y que el generador sepa dibujar todos.
"""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

import movimiento
from data import ROUTINES
from exercise_images import EXERCISE_IMAGE, required_slugs
from exercises import exercise_key

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / "scripts"))
import dibujar_ejercicios  # noqa: E402

# A composite entry ("SS: Squat + Lying Leg Curl") is one line in the routine
# but two movements, so no single drawing is right. Those render blank on purpose.
COMPUESTO = ("+", "SS:", "Bi-set", "Triset")


def es_compuesto(nombre: str) -> bool:
    return any(t in nombre for t in COMPUESTO)


def claves_de_rutina() -> set[str]:
    return {
        exercise_key(ejercicio)
        for rutina in ROUTINES
        for dias in rutina.days_by_phase.values()
        for dia in dias
        for ejercicio in dia.exercises
    }


def test_cada_slug_tiene_su_dibujo():
    faltan = [s for s in required_slugs() if not (movimiento.DIR / f"{s}.webp").is_file()]
    assert not faltan, f"sin clip: {faltan}; corre scripts/dibujar_ejercicios.py"


def test_el_generador_sabe_dibujar_cada_slug():
    sabe = set(dibujar_ejercicios.EJ) | dibujar_ejercicios.CICLOS
    assert set(required_slugs()) <= sabe


@pytest.mark.parametrize("slug", ["Barbell_Squat", "Jogging_Treadmill"])
def test_un_clip_ida_y_vuelta_tiene_el_tamano_de_la_app(slug):
    cuadros = dibujar_ejercicios.clip(slug)
    assert len(cuadros) > 8
    assert {c.size for c in cuadros} == {(dibujar_ejercicios.ANCHO, dibujar_ejercicios.ALTO)}


def test_un_ejercicio_sin_mapeo_no_tiene_clip():
    assert movimiento.ruta_clip("Exercise That Does Not Exist") is None
    assert movimiento.clip_props("") == {}


def test_los_ejercicios_simples_de_las_rutinas_estan_mapeados():
    """Anything that is one movement should have a drawing mapped.

    Bulgarian Split Squat is the single exception: it does not exist in the
    500-exercise source, and mapping it to a different movement would show a
    confidently wrong drawing, which is worse than none.
    """
    SIN_ORIGEN = {"Bulgarian Split Squat"}
    faltan = {
        clave
        for clave in claves_de_rutina()
        if not es_compuesto(clave) and clave not in EXERCISE_IMAGE and clave not in SIN_ORIGEN
    }
    assert not faltan, f"ejercicios simples sin imagen mapeada: {sorted(faltan)}"


@pytest.mark.parametrize(
    ("nombre", "slug"),
    [
        # A lat pulldown used to point at a bent-over row: the picture showed a
        # different exercise entirely. Pinned so it cannot drift back.
        ("Behind-Neck Lat Pulldown", "Full_Range-Of-Motion_Lat_Pulldown"),
        ("Front Lat Pulldown", "Wide-Grip_Lat_Pulldown"),
        ("Hip Thrust", "Barbell_Hip_Thrust"),
    ],
)
def test_mapeos_que_ya_estuvieron_mal(nombre, slug):
    assert EXERCISE_IMAGE.get(nombre) == slug
