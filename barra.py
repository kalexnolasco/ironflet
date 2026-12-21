"""La barra: qué discos van en cada lado y con qué pesos se calienta.

La cuenta la hace `gym_tools`; aquí se decide en qué ejercicios tiene sentido y
con qué barra, que cada uno puede cambiar y se recuerda por ejercicio. Sin Flet.
"""

from __future__ import annotations

import json
from typing import Any

import gym_tools as G
from exercises import exercise_key
from progression import Equipment, classify_equipment

#: Preferencia: {ejercicio: kilos de la barra}, solo las que alguien cambió.
BARRAS_PREF = "barras"

#: Las barras que se ofrecen, de más a menos peso.
BARRAS: tuple[G.Bar, ...] = G.BARS

#: Se cargan por un solo extremo: «por lado» no significa nada.
_UN_EXTREMO = ("t-bar", "landmine")


def lleva_barra(clave: str) -> bool:
    nombre = exercise_key(clave or "").lower()
    return classify_equipment(clave) is Equipment.BARBELL and not any(
        x in nombre for x in _UN_EXTREMO
    )


def _elegidas(store: Any) -> dict:
    try:
        datos = json.loads(store.get_pref(BARRAS_PREF) or "{}")
    except Exception:
        return {}
    return datos if isinstance(datos, dict) else {}


def barra_de(store: Any, clave: str) -> G.Bar:
    """La barra elegida para ese ejercicio o, si no se ha tocado, la habitual."""
    kg = _elegidas(store).get(clave)
    return next((b for b in BARRAS if b.weight == kg), None) or G.bar_for_exercise(clave)


def elegir_barra(store: Any, clave: str, kg: float) -> None:
    datos = _elegidas(store)
    datos[clave] = float(kg)
    store.set_pref(BARRAS_PREF, json.dumps(datos))


def _kg(valor: float) -> str:
    return f"{valor:.2f}".rstrip("0").rstrip(".").replace(".", ",")


def linea(peso: float | None, barra: G.Bar) -> str:
    """«Por lado: 20 + 5 (barra de 20 kg)». Vacía si no hay peso o es menor que la barra."""
    if not peso or peso < barra.weight:
        return ""
    s = G.plate_breakdown(peso, barra)
    if s is None:
        return ""
    if s.bar_only:
        texto = f"Solo la barra de {_kg(barra.weight)} kg"
    else:
        discos = " + ".join(_kg(p) for p in s.per_side)
        texto = f"Por lado: {discos} (barra de {_kg(barra.weight)} kg)"
    return texto if s.exact else f"{texto}. Lo más cerca: {_kg(s.total)} kg"


def calentamiento(peso: float | None, barra: G.Bar) -> list[G.WarmupSet]:
    """Las series de aproximación hasta `peso`, todas montables. Vacía si no hace falta.

    Sin discos de 1,25: para calentar nadie busca medio kilo, y se monta antes.
    """
    return G.warmup_plan(peso, barra, G.NO_MICRO_INVENTORY) if peso else []
