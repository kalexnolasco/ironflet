"""The exercise key is a contract, not a formatting detail.

`exercise_key()` turns `"Squat [5×12,10,8,8,8]"` into `"Squat"`. That stripped
name is what lands in `entrenos.ejercicio`, and the Telegram coach in
`../agente/` writes and reads the very same column through its own
`a_canonico()` mapping.

If the normalisation drifts, nothing raises: rows simply stop matching. The
history splits in two — the app writing one key, the bot another — and the
progression the whole plan depends on quietly stops aggregating.

These tests freeze the behaviour so that any change has to be deliberate.
They survived the English-only refactor that moved `exercise_key` into
`exercises.py`, which is exactly what they were written to guard.
"""

from __future__ import annotations

import ast
from pathlib import Path

import pytest

from data import ROUTINES
from exercises import exercise_key

RAIZ = Path(__file__).resolve().parent.parent
BOT = RAIZ.parent / "agente" / "entrenador" / "entrenos.py"

# Measured over the routines in `data.ROUTINES` on 2026-08-17, after the four
# `women-*` routines were dropped: 282 strings / 104 keys over 8 routines became
# 219 / 100 over 4. The four keys that stopped being prescribed are
# `HIIT Intervals`, `Hyperextensions`, `Leg Raises` and `Triceps Kickback`; all
# four remain in EXERCISE_CATALOG, so nothing became unreachable.
#
# Recalculate — never edit these to make a red test go green:
#   .venv/bin/python -c "from data import ROUTINES; from exercises import exercise_key; \
#     c = {e for r in ROUTINES for p in r.phases \
#          for d in r.days_for_phase(p.id) for e in d.exercises}; \
#     print(len(c), len({exercise_key(x) for x in c}))"
#
# Reading a failure: both numbers rising means exercises were added. CADENAS
# steady while CLAVES moves means the normalisation drifted — that is the
# data-integrity incident this file exists to catch.
# 0.18: las cuatro rutinas nuevas (PHUL, StrongLifts, Arnold, Full Body) suben
# CADENAS de 219 a 275 y dejan CLAVES **exactamente igual**. Eso no es suerte:
# se escribieron a propósito con los nombres que la app ya usaba —PHUL empieza
# por «Bench Press» y aquí es `Barbell Bench Press`— para que una sentadilla
# hecha en PHUL caiga en el mismo historial que la de CambiaTuFísico. Si
# CLAVES hubiera subido, alguna rutina habría abierto una historia paralela.
# 2026-12-14: los seis planes de IronFlet (planes.py) suben CADENAS de 275 a 358 y CLAVES de 100 a 103: casi todo
# con los nombres de siempre (una sentadilla de cualquier plan cae en el mismo historial); los tres nuevos,
# `Close-Grip Bench Press`, `Flat Machine Press` y `Machine Row`, ya estaban en el catálogo y en EXERCISE_IMAGE.
# 2026-12-17: el plan Super Saiyajin sube CADENAS de 358 a 382 y deja CLAVES igual: ningún nombre nuevo.
# 2026-12-30: el plan Guerrera sube CADENAS de 382 a 409 y CLAVES de 103 a 106: `Hyperextensions`, `Leg Raises` y
# `V-Grip Lat Pulldown`, que ya estaban en el catálogo, con su técnica y su dibujo.
CADENAS_ESPERADAS = 409
CLAVES_ESPERADAS = 106


def cadenas_de_ejercicio() -> set[str]:
    return {
        ejercicio
        for rutina in ROUTINES
        for fase in rutina.phases
        for dia in rutina.days_for_phase(fase.id)
        for ejercicio in dia.exercises
    }


@pytest.mark.parametrize(
    ("entrada", "esperado"),
    [
        ("Barbell Row", "Barbell Row"),
        ("Squat [5×12,10,8,8,8]", "Squat"),
        ("Pec Deck *", "Pec Deck"),
        ("Hanging Abs [5×max]", "Hanging Abs"),
        ("V-Pulldown + V-Row [comp] [4×8+8]", "V-Pulldown + V-Row"),
        ("Cable Curl [triple drop] [2×10+10+10]", "Cable Curl"),
        ("Barbell Bench Press [4×10,10,8,6+12↓]", "Barbell Bench Press"),
    ],
)
def test_formas_conocidas(entrada, esperado):
    assert exercise_key(entrada) == esperado


def test_es_idempotente():
    """Aplicarla dos veces no puede cambiar el resultado."""
    for cadena in cadenas_de_ejercicio():
        una = exercise_key(cadena)
        assert exercise_key(una) == una, cadena


def test_nunca_deja_corchetes_ni_asterisco():
    for clave in map(exercise_key, cadenas_de_ejercicio()):
        assert "[" not in clave and "]" not in clave, clave
        assert not clave.endswith("*"), clave
        assert clave == clave.strip(), repr(clave)


def test_el_colapso_de_variantes_se_mantiene():
    """Las variantes de un ejercicio deben caer en la MISMA clave.

    Es lo que agrega la progresión entre fases: `Squat [4×8-10]` de la fase 2 y
    `Squat [5×5]` de la fase 6 son el mismo ejercicio.
    """
    cadenas = cadenas_de_ejercicio()
    claves = {exercise_key(c) for c in cadenas}
    assert len(cadenas) == CADENAS_ESPERADAS, (
        f"{len(cadenas)} cadenas, esperaba {CADENAS_ESPERADAS}: "
        "si has añadido ejercicios, actualiza la constante a conciencia"
    )
    assert len(claves) == CLAVES_ESPERADAS, (
        f"{len(claves)} claves, esperaba {CLAVES_ESPERADAS}: la normalización cambió"
    )


def nombres_canonicos_del_bot() -> list[str]:
    """Lee EJERCICIOS del bot SIN importarlo.

    Importar `entrenador.entrenos` arrastra `config.py`, que hace
    `os.environ.setdefault` con el `.env` de producción: eso metería la
    contraseña real y la URL de producción en el proceso de pytest.
    Se parsea con `ast` para no ejecutar nada.
    """
    arbol = ast.parse(BOT.read_text(encoding="utf-8"))
    for nodo in arbol.body:
        if isinstance(nodo, ast.Assign) and any(
            getattr(t, "id", None) == "EJERCICIOS" for t in nodo.targets
        ):
            return [k.value for k in nodo.value.keys]
    raise AssertionError("No encontré EJERCICIOS en entrenos.py del bot")


@pytest.mark.skipif(not BOT.is_file(), reason="el bot no está en este despliegue")
def test_el_bot_y_la_app_hablan_de_los_mismos_ejercicios():
    """El contrato cruzado: cada ejercicio que escribe el bot existe aquí.

    Si esto falla, el bot está guardando entrenos bajo claves que la app no
    reconoce, y viceversa: dos historiales paralelos sin ningún error visible.
    """
    claves = {exercise_key(c) for c in cadenas_de_ejercicio()}
    delbot = nombres_canonicos_del_bot()
    huerfanos = [n for n in delbot if n not in claves]
    assert not huerfanos, (
        f"{len(huerfanos)} ejercicios del bot no existen en las rutinas de la app: "
        f"{huerfanos}. Añádelos a data.py o corrige EJERCICIOS en "
        "agente/entrenador/entrenos.py"
    )
    # Canario, no contrato: el contrato es la asercion de huerfanos de arriba.
    # Este numero existe para que nadie amplie la lista del bot sin que alguien
    # mire. Si falla, MIRA — y solo entonces actualizalo, nunca al reves.
    #
    # 28 -> 29: el bot anadio `Bulgarian Split Squat`, que la rutina Recomp ya
    # prescribia. Verificado antes de tocar el numero: los 29 resuelven a claves
    # que existen en las rutinas de la app y la lista de huerfanos sale vacia,
    # que es justamente lo que este test protege.
    assert len(delbot) == 29, f"el bot declara {len(delbot)} ejercicios, esperaba 29"


@pytest.mark.skipif(not BOT.is_file(), reason="el bot no está en este despliegue")
def test_leer_el_bot_no_carga_su_entorno():
    """La lectura por ast no debe traerse la configuración de producción."""
    import os

    antes = os.environ.get("DATABASE_URL")
    nombres_canonicos_del_bot()
    assert os.environ.get("DATABASE_URL") == antes
