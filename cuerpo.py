"""Las cuentas sobre tu cuerpo: edad, IMC, peso sano y el historial de peso y medidas.

Sin interfaz. Los datos viven donde siempre (`perfil`, `pesos` y `medidas`, que ya van en la copia);
la pantalla es `pantallas/cuerpo.py`.
"""

from __future__ import annotations

import math
import re
from datetime import date
from typing import Any

#: Los cortes de la OMS para adultos. Por debajo de 18 años no valen: ahí van por edad y sexo.
IMC_SANO = (18.5, 25.0)
_CORTES = ((18.5, "Peso bajo"), (25.0, "Peso sano"), (30.0, "Sobrepeso"), (math.inf, "Obesidad"))

#: Lo que se admite al escribir. Fuera de aquí es una errata, no un cuerpo.
KG = (25.0, 350.0)
ALTURA_CM = (100.0, 230.0)
EDAD = (8, 110)

NOMBRES = (
    ("waist", "Cintura"),
    ("hip", "Cadera"),
    ("chest", "Pecho"),
    ("arm", "Brazo"),
    ("thigh", "Muslo"),
)


def leer_fecha(texto: Any) -> date | None:
    """«5/3/1999» → fecha. También con guiones, puntos o espacios. Lo que no exista, None."""
    m = re.fullmatch(r"(\d{1,2})[/\-. ](\d{1,2})[/\-. ](\d{4})", str(texto or "").strip())
    if not m:
        return None
    dia, mes, anio = (int(x) for x in m.groups())
    try:
        return date(anio, mes, dia)
    except ValueError:
        return None


def _iso(texto: str | None) -> date | None:
    try:
        return date.fromisoformat(texto or "")
    except ValueError:
        return None


def fecha_txt(iso: str | None) -> str:
    """Lo guardado (ISO) como se escribe aquí: «05/03/1999»."""
    d = _iso(iso)
    return d.strftime("%d/%m/%Y") if d else ""


def leer_altura(texto: Any) -> float | None:
    """«170», «170 cm» o «1,70» → 170.0. Fuera de lo posible, None."""
    t = str(texto or "").lower().replace("cm", "").replace("m", "").replace(",", ".").strip()
    try:
        valor = float(t)
    except ValueError:
        return None
    if valor < 3:
        valor *= 100
    return round(valor, 1) if ALTURA_CM[0] <= valor <= ALTURA_CM[1] else None


def edad(nacimiento: str | None, hoy: date | None = None) -> int | None:
    nacio, hoy = _iso(nacimiento), hoy or date.today()
    if nacio is None or nacio > hoy:
        return None
    return hoy.year - nacio.year - ((hoy.month, hoy.day) < (nacio.month, nacio.day))


def imc(kg: float | None, altura_cm: float | None) -> float | None:
    if not kg or not altura_cm:
        return None
    return round(kg / (altura_cm / 100) ** 2, 1)


def categoria(valor: float | None, anios: int | None = None) -> str | None:
    """El tramo de la OMS. A un menor no se le pone etiqueta de adulto."""
    if valor is None or (anios is not None and anios < 18):
        return None
    return next(nombre for corte, nombre in _CORTES if valor < corte)


def peso_sano(altura_cm: float | None) -> tuple[int, int] | None:
    """Los kilos enteros que dan un IMC sano con esa estatura."""
    if not altura_cm:
        return None
    m2 = (altura_cm / 100) ** 2
    return math.ceil(IMC_SANO[0] * m2), math.ceil(IMC_SANO[1] * m2) - 1


def registros(store: Any) -> list[dict]:
    """Peso y medidas juntos, un registro por día, el más reciente primero."""
    dias: dict[str, dict] = {}
    for p in store.get_weights(limit=100_000):
        dias.setdefault(p["date"], {})["kg"] = p["kg"]
    for m in store.get_measurements(limit=100_000):
        for campo, _ in NOMBRES:
            if m.get(campo) is not None:
                dias.setdefault(m["date"], {})[campo] = m[campo]
    return [{"date": d, **dias[d]} for d in sorted(dias, reverse=True)]


def guardar_perfil(store: Any, *, nacimiento: str, altura_cm: float) -> None:
    """Cambia la edad y la estatura y deja lo demás del perfil como estaba."""
    p = store.get_profile()
    store.set_profile(p["name"], nacimiento, altura_cm, p["sex"], p["activity_level"])


def borrar_dia(store: Any, iso: str) -> None:
    store.delete_weight(iso)
    store.delete_measurements(iso)
