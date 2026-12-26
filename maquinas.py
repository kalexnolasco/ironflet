"""Las máquinas de un gimnasio y qué ejercicios se hacen en cada una.

Para añadir una máquina: una entrada más en `MAQUINAS`. La pantalla, el buscador y los tests la recogen solos.

Los ejercicios van con **su clave** (el nombre en inglés con el que se guarda la serie, `exercise_key`); lo que se
pinta es `nombres_es.ejercicio`. `tests/test_maquinas.py` comprueba que todas existen y están en español.
"""

from __future__ import annotations

import json
import unicodedata
from dataclasses import dataclass
from typing import Any

#: Las máquinas marcadas como «de mi gimnasio»: una lista JSON de ids. Viaja en la copia de seguridad.
PREF_MIAS = "mis_maquinas"


@dataclass(frozen=True)
class Maquina:
    id: str
    nombre: str
    grupo: str
    #: Cómo reconocerla. Sale en su ficha.
    pista: str
    ejercicios: tuple[str, ...]
    #: Otros nombres: los del cartel (muchas veces en inglés) y los de aquí.
    alias: tuple[str, ...] = ()


GRUPOS: tuple[str, ...] = (
    "Pierna y glúteo",
    "Pecho",
    "Espalda",
    "Hombro",
    "Brazo",
    "Abdomen y lumbar",
    "Poleas y barras",
    "Cardio",
)

_PIERNA, _PECHO, _ESPALDA, _HOMBRO, _BRAZO, _ABDOMEN, _LIBRE, _CARDIO = GRUPOS

MAQUINAS: tuple[Maquina, ...] = (
    # ── pierna y glúteo ──
    Maquina(
        "prensa",
        "Prensa de piernas",
        _PIERNA,
        "Asiento reclinado y una plataforma grande que empujas con los pies.",
        ("Leg Press", "Calf Press", "Narrow Stance Leg Press"),
        ("leg press", "prensa 45", "prensa inclinada", "prensa horizontal"),
    ),
    Maquina(
        "hack",
        "Sentadilla hack",
        _PIERNA,
        "Respaldo inclinado sobre raíles, con hombreras; estás de pie en una plataforma.",
        ("Hack Squat", "Narrow Stance Hack Squats"),
        ("hack squat", "jaca", "v squat", "sentadilla pendular"),
    ),
    Maquina(
        "extension-cuadriceps",
        "Extensión de cuádriceps",
        _PIERNA,
        "Sentado, con un rodillo por delante de los tobillos que subes estirando las rodillas.",
        ("Leg Extensions", "Single-Leg Leg Extension"),
        ("leg extension", "silla de cuádriceps"),
    ),
    Maquina(
        "femoral-tumbado",
        "Femoral tumbado",
        _PIERNA,
        "Te tumbas boca abajo y llevas un rodillo hacia el glúteo con los talones.",
        ("Lying Leg Curl",),
        ("lying leg curl", "prone leg curl", "curl femoral tumbado"),
    ),
    Maquina(
        "femoral-sentado",
        "Femoral sentado",
        _PIERNA,
        "Sentado, con un tope sobre los muslos y un rodillo detrás de los tobillos que bajas.",
        ("Seated Leg Curl",),
        ("seated leg curl", "curl femoral sentado"),
    ),
    Maquina(
        "femoral-de-pie",
        "Femoral de pie",
        _PIERNA,
        "De pie, una pierna cada vez: doblas la rodilla contra un rodillo.",
        ("Standing Leg Curl",),
        ("standing leg curl",),
    ),
    Maquina(
        "abductores",
        "Abductores",
        _PIERNA,
        "Sentado, con almohadillas por fuera de las rodillas: abres las piernas.",
        ("Thigh Abductor",),
        ("hip abduction", "abductor", "abrir piernas"),
    ),
    Maquina(
        "aductores",
        "Aductores",
        _PIERNA,
        "Sentado, con almohadillas por dentro de las rodillas: cierras las piernas.",
        ("Thigh Adductor",),
        ("hip adduction", "adductor", "cerrar piernas"),
    ),
    Maquina(
        "empuje-cadera",
        "Empuje de cadera",
        _PIERNA,
        "Apoyas la espalda en un respaldo bajo y subes la cadera contra un cinturón o rodillo.",
        ("Hip Thrust",),
        ("hip thrust", "glute drive", "glute bridge", "máquina de glúteo"),
    ),
    Maquina(
        "gemelo-de-pie",
        "Gemelo de pie",
        _PIERNA,
        "De pie bajo dos hombreras, con las puntas de los pies en un escalón.",
        ("Standing Calf Raise", "Calf-Machine Shoulder Shrug"),
        ("standing calf raise", "calf raise", "pantorrilla de pie"),
    ),
    Maquina(
        "gemelo-sentado",
        "Gemelo sentado",
        _PIERNA,
        "Sentado, con un tope sobre las rodillas y las puntas de los pies en un escalón.",
        ("Seated Calf Raise",),
        ("seated calf raise", "sóleo", "pantorrilla sentado"),
    ),
    # ── pecho ──
    Maquina(
        "press-pecho",
        "Press de pecho",
        _PECHO,
        "Sentado, empujas dos agarres hacia delante a la altura del pecho.",
        ("Flat Machine Press",),
        ("chest press", "press plano", "press horizontal"),
    ),
    Maquina(
        "press-inclinado",
        "Press inclinado",
        _PECHO,
        "Como el press de pecho, pero empujas hacia delante y hacia arriba.",
        ("Incline Machine Press",),
        ("incline chest press", "incline press"),
    ),
    Maquina(
        "contractora",
        "Contractora de pecho",
        _PECHO,
        "Sentado, juntas dos brazos delante del pecho. En muchas te giras y trabajas el hombro de atrás.",
        ("Pec Deck", "Machine Flyes", "Reverse Machine Flyes"),
        ("pec deck", "pec fly", "chest fly", "butterfly", "mariposa", "rear delt"),
    ),
    # ── espalda ──
    Maquina(
        "jalon",
        "Jalón al pecho",
        _ESPALDA,
        "Sentado, con los muslos bajo un tope: tiras hacia abajo de una barra colgada de una polea alta.",
        (
            "Front Lat Pulldown",
            "V-Grip Lat Pulldown",
            "Underhand Cable Pulldowns",
            "One Arm Lat Pulldown",
            "Straight-Arm Pulldown",
        ),
        ("lat pulldown", "polea al pecho", "dorsalera"),
    ),
    Maquina(
        "remo-polea",
        "Remo en polea baja",
        _ESPALDA,
        "Sentado en un banco largo, con los pies apoyados: tiras de un agarre hacia el abdomen.",
        ("Seated Cable Row", "Seated One-arm Cable Pulley Rows"),
        ("seated cable row", "low row", "remo gironda"),
    ),
    Maquina(
        "remo-maquina",
        "Remo en máquina",
        _ESPALDA,
        "Sentado, con el pecho contra una almohadilla: tiras de dos agarres hacia ti.",
        ("Machine Row",),
        ("seated row", "row machine", "remo sentado", "iso row"),
    ),
    Maquina(
        "remo-alto",
        "Remo alto",
        _ESPALDA,
        "Sentado, con los agarres por encima de la cabeza: tiras hacia abajo y hacia atrás.",
        ("Leverage High Row",),
        ("high row",),
    ),
    Maquina(
        "remo-t",
        "Remo en T",
        _ESPALDA,
        "De pie o apoyando el pecho, tiras de una barra con discos que gira por un extremo.",
        ("T-Bar Row", "Lying T-Bar Row"),
        ("t-bar row", "t bar", "remo en punta"),
    ),
    Maquina(
        "dominadas-asistidas",
        "Dominadas y fondos asistidos",
        _ESPALDA,
        "Barra alta y paralelas con una plataforma para las rodillas. Ojo: más peso es más ayuda.",
        ("Pull-ups", "Dips"),
        ("assisted chin dip", "assisted pull up", "gravitron"),
    ),
    # ── hombro ──
    Maquina(
        "press-hombro",
        "Press de hombro",
        _HOMBRO,
        "Sentado, empujas dos agarres por encima de la cabeza.",
        ("Machine Shoulder (Military) Press",),
        ("shoulder press", "overhead press", "press militar"),
    ),
    Maquina(
        "laterales",
        "Elevaciones laterales",
        _HOMBRO,
        "Con los brazos pegados al cuerpo, los subes hacia los lados contra dos almohadillas.",
        ("Machine Lateral Raises",),
        ("lateral raise", "deltoides"),
    ),
    # ── brazo ──
    Maquina(
        "biceps",
        "Bíceps en máquina",
        _BRAZO,
        "Sentado, con los brazos sobre un apoyo inclinado: doblas los codos con dos agarres.",
        ("Machine Preacher Curls",),
        ("biceps curl", "arm curl", "preacher curl machine"),
    ),
    Maquina(
        "banco-predicador",
        "Banco predicador",
        _BRAZO,
        "Un banco con un apoyo inclinado para los brazos, sin placas: se usa con barra o mancuerna.",
        ("EZ Bar Preacher Curl",),
        ("preacher bench", "banco scott"),
    ),
    Maquina(
        "triceps",
        "Tríceps en máquina",
        _BRAZO,
        "Sentado, con los codos apoyados: estiras los brazos contra dos agarres.",
        ("Machine Triceps Extension",),
        ("triceps extension", "arm extension"),
    ),
    Maquina(
        "fondos-maquina",
        "Fondos en máquina",
        _BRAZO,
        "Sentado, empujas dos agarres hacia abajo, a los lados del cuerpo.",
        ("Dip Machine",),
        ("seated dip", "triceps press", "dip machine"),
    ),
    # ── abdomen y lumbar ──
    Maquina(
        "abdominales",
        "Abdominales en máquina",
        _ABDOMEN,
        "Sentado, encoges el tronco hacia delante contra una almohadilla o unos agarres.",
        ("Ab Crunch Machine",),
        ("abdominal crunch", "ab crunch", "crunch"),
    ),
    Maquina(
        "paralelas",
        "Paralelas y silla romana",
        _ABDOMEN,
        "Una torre con respaldo, apoyabrazos y dos barras paralelas; te quedas en el aire.",
        ("Leg Raises", "Hanging Abs", "Parallel Bar Dips"),
        ("captain's chair", "vertical knee raise", "power tower", "dip station"),
    ),
    Maquina(
        "banco-lumbar",
        "Banco lumbar",
        _ABDOMEN,
        "Apoyas las caderas en una almohadilla y sujetas los tobillos: bajas y subes el tronco.",
        ("Hyperextensions", "Glute Ham Raise"),
        ("back extension", "roman chair", "hiperextensiones", "ghd"),
    ),
    # ── poleas y barras ──
    Maquina(
        "polea",
        "Polea ajustable",
        _LIBRE,
        "Una columna con cable y un carro que sube y baja; cambias el agarre: cuerda, barra o asa.",
        (
            "Rope Pushdown",
            "Triceps Pushdown",
            "Cable Rope Overhead Triceps Extension",
            "Cable Curl",
            "Cable Lateral Raises",
            "Face Pull",
            "Straight-Arm Pulldown",
            "Cable Crunch",
            "Pallof Press",
            "Pull Through",
            "One-Legged Cable Kickback",
            "Cable Hip Adduction",
            "Standing One-Arm Cable Curl",
            "Cable Hammer Curls - Rope Attachment",
            "Reverse Pushdown",
            "Front Cable Raise",
            "Upright Cable Row",
            "Cable Internal Rotation",
            "External Rotation with Cable",
            "Standing Cable Wood Chop",
        ),
        ("cable machine", "adjustable pulley", "polea alta", "polea baja"),
    ),
    Maquina(
        "cruce-poleas",
        "Cruce de poleas",
        _LIBRE,
        "Dos columnas de polea separadas, unidas por arriba; te colocas en medio.",
        (
            "Cable Crossover",
            "Low Cable Crossover",
            "Cable Rear Delts",
            "Cable Lateral Raises",
            "Single-Arm Cable Crossover",
            "Cable Chest Press",
            "Overhead Cable Curl",
        ),
        ("cable crossover", "dual pulley", "poleas cruzadas"),
    ),
    Maquina(
        "multipower",
        "Multipower",
        _LIBRE,
        "Una barra fija a dos raíles, que sube y baja recta y se engancha a cualquier altura.",
        (
            "Smith Machine Squat",
            "Smith Bench Press",
            "Smith Military Press",
            "Smith Machine Bent Over Row",
            "Smith Machine Stiff-Legged Deadlift",
            "Smith Single-Leg Split Squat",
            "Smith Machine Calf Raise",
            "Decline Smith Press",
            "Smith Machine Close-Grip Bench Press",
            "Smith Machine Upright Row",
        ),
        ("smith machine", "máquina smith", "barra guiada"),
    ),
    Maquina(
        "jaula",
        "Jaula de sentadillas",
        _LIBRE,
        "Postes con agujeros, ganchos para la barra y barras de seguridad. La barra está suelta.",
        ("Squat", "Barbell Military Press", "Barbell Bench Press", "Pull-ups"),
        ("power rack", "squat rack", "rack", "half rack"),
    ),
    Maquina(
        "banco-press",
        "Banco de press banca",
        _LIBRE,
        "Un banco plano con dos soportes para dejar la barra.",
        ("Barbell Bench Press", "Close-Grip Bench Press"),
        ("bench press", "banca plana"),
    ),
    # ── cardio ──
    Maquina(
        "cinta",
        "Cinta de correr",
        _CARDIO,
        "Una cinta que se mueve bajo tus pies, con pantalla y barandillas.",
        ("Treadmill",),
        ("treadmill", "caminadora"),
    ),
    Maquina(
        "eliptica",
        "Elíptica",
        _CARDIO,
        "Dos pedales largos y dos palos que mueves a la vez, de pie.",
        ("Elliptical",),
        ("elliptical", "cross trainer"),
    ),
    Maquina(
        "bicicleta",
        "Bicicleta estática",
        _CARDIO,
        "Una bicicleta fija, vertical, reclinada o de ciclo.",
        ("Bike",),
        ("stationary bike", "spinning", "recumbent bike"),
    ),
    Maquina(
        "remo-cardio",
        "Remo de cardio",
        _CARDIO,
        "Un asiento que se desliza por un raíl y un tirador con cable o cadena, sin placas de peso.",
        ("Rowing, Stationary",),
        ("rowing machine", "remoergómetro", "concept2"),
    ),
    Maquina(
        "escaleras",
        "Máquina de escaleras",
        _CARDIO,
        "Unos escalones que bajan solos mientras subes.",
        ("Stairmaster",),
        ("stairmaster", "stair climber", "step mill"),
    ),
)

_POR_ID = {m.id: m for m in MAQUINAS}


def por_id(ident: str) -> Maquina | None:
    return _POR_ID.get(ident)


def _plano(texto: str) -> str:
    nfd = unicodedata.normalize("NFD", texto.lower())
    return "".join(c for c in nfd if unicodedata.category(c) != "Mn")


def buscar(consulta: str = "") -> tuple[Maquina, ...]:
    """Las máquinas en las que aparecen todas las palabras: en su nombre, sus otros nombres o sus ejercicios."""
    import nombres_es

    palabras = _plano(consulta).split()
    if not palabras:
        return MAQUINAS
    salida = []
    for m in MAQUINAS:
        ejercicios = [nombres_es.ejercicio(e) for e in m.ejercicios]
        todo = _plano(" ".join([m.nombre, m.grupo, *m.alias, *ejercicios]))
        if all(p in todo for p in palabras):
            nombre = _plano(m.nombre)
            salida.append((not all(p in nombre for p in palabras), len(salida), m))
    return tuple(t[2] for t in sorted(salida, key=lambda t: t[:2]))


# ── las de mi gimnasio ──
def mias(store: Any) -> tuple[Maquina, ...]:
    """Las marcadas, en el orden de la lista. Lo que no se entienda se ignora."""
    try:
        ids = json.loads(store.get_pref(PREF_MIAS) or "[]")
    except (ValueError, TypeError):
        return ()
    if not isinstance(ids, list):
        return ()
    return tuple(m for m in MAQUINAS if m.id in ids)


def marcar_mia(store: Any, ident: str, si: bool = True) -> None:
    ids = {m.id for m in mias(store)}
    if si and ident in _POR_ID:
        ids.add(ident)
    else:
        ids.discard(ident)
    store.set_pref(PREF_MIAS, json.dumps(sorted(ids)))
