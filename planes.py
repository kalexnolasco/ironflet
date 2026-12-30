"""Los planes de IronFlet: los nuestros, uno por perfil.

Escritos para la app y para la web del plan (gym.kalexnolasco.com). Ninguno copia un programa publicado (el
reparto de Super Saiyajin sí viene de uno, citado en su sección): siguen las
reglas que tienen respaldo para hipertrofia y fuerza (cada músculo dos veces por semana, 10-20 series semanales por
grupo, casi todo a 1-3 repeticiones de reserva, progresión doble y una semana de descarga cada 4-6), cada uno con el
tiempo y el nivel de su perfil.

Cada ejercicio es un nombre canónico de la app (`exercise_images.EXERCISE_IMAGE`, con su técnica en `tecnica.py`) y
lleva su esquema entre corchetes, como el resto de rutinas (`progression.parse_scheme`).
"""

from __future__ import annotations

import re

from data import Phase, Routine, TrainingDay

#: El color de la app para lo nuestro (theme.py: verde primero).
VERDE = "#0B7A3E"


def _fase(
    n: int, semanas: str, nombre: str, subtitulo: str, esquema: str, descanso: str, notas: str
) -> Phase:
    return Phase(n, semanas, nombre, subtitulo, VERDE, esquema, descanso, notas, "low")


# ── 1. Empezar desde cero ────────────────────────────────────────────────
# Tres días de cuerpo entero, A y B alternos (A-B-A una semana, B-A-B la siguiente). Máquinas y básicos sencillos.

DESDE_CERO_FASES = [
    _fase(
        1,
        "1-4",
        "Aprende",
        "Técnica primero",
        "3×10-12",
        "1'30\" entre series",
        "Pesos cómodos: acaba cada serie sabiendo que podrías hacer 3 más. Si algo duele, cambia de ejercicio.",
    ),
    _fase(
        2,
        "5-8",
        "Asienta",
        "Sube cargas poco a poco",
        "3×8-10",
        "1'30\"-2' entre series",
        "Cuando completes 10 en todas las series, sube el peso lo mínimo posible.",
    ),
    _fase(
        3,
        "9-12",
        "Progresa",
        "Primeros básicos con barra",
        "4×6-10",
        "2' básicos / 1'30\" el resto",
        "Sentadilla y peso muerto rumano con barra. Deja 1-2 repeticiones en reserva.",
    ),
]
_A1 = TrainingDay(
    "Cuerpo entero A",
    [
        "Leg Press [3×10-12]",
        "Flat Machine Press [3×10-12]",
        "Front Lat Pulldown [3×10-12]",
        "Seated DB Press [2×10-12]",
        "Lying Leg Curl [2×10-12]",
        "Plank [3×30-45]",
    ],
)
_B1 = TrainingDay(
    "Cuerpo entero B",
    [
        "DB Lunges [2×10]",
        "Machine Row [3×10-12]",
        "Incline Machine Press [3×10-12]",
        "Machine Lateral Raises [2×12-15]",
        "DB Curl [2×10-12]",
        "Triceps Pushdown [2×10-12]",
    ],
)
_A3 = TrainingDay(
    "Cuerpo entero A",
    [
        "Squat [4×6-10]",
        "Barbell Bench Press [4×6-10]",
        "Front Lat Pulldown [3×8-10]",
        "DB Shoulder Press [3×8-10]",
        "Lying Leg Curl [3×10-12]",
        "Plank [3×40-60]",
    ],
)
_B3 = TrainingDay(
    "Cuerpo entero B",
    [
        "Romanian Deadlift [4×6-10]",
        "Seated Cable Row [3×8-10]",
        "Incline DB Press [3×8-10]",
        "Lateral Raises [3×12-15]",
        "EZ Bar Curl [2×10-12]",
        "Rope Pushdown [2×10-12]",
    ],
)
DESDE_CERO = Routine(
    id="if-desde-cero",
    name="Empezar desde cero",
    description="Principiante · 3 días · 12 semanas · cuerpo entero",
    phases=DESDE_CERO_FASES,
    days_by_phase={1: [_A1, _B1], 2: [_A1, _B1], 3: [_A3, _B3]},
)


# ── 2. Ganar músculo, intermedio ─────────────────────────────────────────
# Torso / pierna 4 días. Acumulación, intensificación y descarga, dos veces: 10 + 2 semanas.

INTERMEDIO_FASES = [
    _fase(
        1,
        "1-5",
        "Acumula",
        "Volumen",
        "3-4×8-12",
        "2' básicos / 1'-1'30\" aislamiento",
        "RIR 2 en los básicos, 1 en el aislamiento. Una serie más al primer ejercicio cada semana desde la 3.",
    ),
    _fase(
        2,
        "6",
        "Descarga",
        "Recupera",
        "2×8-12",
        "1'30\" entre series",
        "Mismos pesos, la mitad de series, nada al fallo.",
    ),
    _fase(
        3,
        "7-11",
        "Intensifica",
        "Más carga, menos reps",
        "4×5-8 / 3×8-12",
        "2'-3' básicos / 1'30\" aislamiento",
        "Los básicos pesados primero; el último aislamiento de cada día, al fallo técnico.",
    ),
    _fase(
        4,
        "12",
        "Descarga",
        "Recupera y mide",
        "2×5-8",
        "2' entre series",
        "Media sesión. Anota tus mejores series: son la base del siguiente bloque.",
    ),
]
_TORSO_A = TrainingDay(
    "Torso A",
    [
        "Barbell Bench Press [4×6-10]",
        "Barbell Row [4×8-10]",
        "Seated DB Press [3×8-12]",
        "Front Lat Pulldown [3×10-12]",
        "Cable Lateral Raises [3×12-15]",
        "EZ Bar Curl [3×10-12]",
        "Rope Pushdown [3×10-12]",
    ],
)
_PIERNA_A = TrainingDay(
    "Pierna A",
    [
        "Squat [4×6-10]",
        "Romanian Deadlift [3×8-10]",
        "Leg Press [3×10-12]",
        "Leg Extensions [3×12-15]",
        "Standing Calf Raise [4×10-15]",
        "Cable Crunch [3×12-15]",
    ],
)
_TORSO_B = TrainingDay(
    "Torso B",
    [
        "Incline DB Press [4×8-12]",
        "Pull-ups [4×6-10]",
        "Machine Row [3×10-12]",
        "Pec Deck [3×12-15]",
        "Face Pull [3×12-15]",
        "Incline DB Curl [3×10-12]",
        "Overhead Extension [3×10-12]",
    ],
)
_PIERNA_B = TrainingDay(
    "Pierna B",
    [
        "Deadlift [3×5-6]",
        "Hip Thrust [3×8-12]",
        "DB Lunges [3×10]",
        "Seated Leg Curl [3×10-12]",
        "Seated Calf Raise [4×12-15]",
        "Hanging Abs [3×10-15]",
    ],
)
_TORSO_A_I = TrainingDay(
    "Torso A",
    [
        "Barbell Bench Press [4×5-8]",
        "Barbell Row [4×5-8]",
        "Barbell Military Press [3×6-8]",
        "V-Grip Lat Pulldown [3×8-12]",
        "Lateral Raises [3×12-20]",
        "Barbell Curl [3×8-12]",
        "Skull Crushers [3×8-12]",
    ],
)
_PIERNA_A_I = TrainingDay(
    "Pierna A",
    [
        "Squat [4×5-8]",
        "Romanian Deadlift [3×6-8]",
        "Leg Press [3×8-12]",
        "Leg Extensions [3×10-15]",
        "Standing Calf Raise [4×8-12]",
        "Cable Crunch [3×10-15]",
    ],
)
INTERMEDIO = Routine(
    id="if-intermedio",
    name="Ganar músculo · intermedio",
    description="1-3 años entrenando · 4 días torso/pierna · 12 semanas",
    phases=INTERMEDIO_FASES,
    days_by_phase={
        1: [_TORSO_A, _PIERNA_A, _TORSO_B, _PIERNA_B],
        2: [_TORSO_A, _PIERNA_A, _TORSO_B, _PIERNA_B],
        3: [_TORSO_A_I, _PIERNA_A_I, _TORSO_B, _PIERNA_B],
        4: [_TORSO_A_I, _PIERNA_A_I, _TORSO_B, _PIERNA_B],
    },
)


# ── 3. Ganar músculo, avanzado ───────────────────────────────────────────
# 5 días: empuje, tirón, pierna, torso, pierna-glúteo. Cada músculo dos veces, con ejercicios distintos cada vez
# (otro ángulo, otro rango) para quien ya tiene la rutina de siempre aprendida.

AVANZADO_FASES = [
    _fase(
        1,
        "1-4",
        "Bloque 1",
        "Volumen en rangos medios",
        "3-4×8-12",
        "2' básicos / 1'-1'30\" aislamiento",
        "RIR 1-2. Sube una serie a los dos primeros ejercicios de cada día en las semanas 3 y 4.",
    ),
    _fase(
        2,
        "5",
        "Descarga",
        "Recupera",
        "2×8-12",
        "1'30\" entre series",
        "Mitad de series, mismos pesos.",
    ),
    _fase(
        3,
        "6-9",
        "Bloque 2",
        "Fuerza y estiramiento",
        "4×5-8 / 3×10-15",
        "2'-3' básicos / 1'30\" aislamiento",
        "Básicos más pesados; en el aislamiento, pausa de un segundo en el punto de máximo estiramiento.",
    ),
    _fase(4, "10", "Descarga", "Recupera", "2×6-10", "2' entre series", "Mitad de series."),
    _fase(
        5,
        "11-14",
        "Bloque 3",
        "Densidad",
        "3×10-15 + series descendentes",
        "1'-1'30\" entre series",
        "Última serie del último ejercicio de cada músculo: baja un 25 % el peso y sigue hasta el fallo técnico.",
    ),
    _fase(
        6,
        "15-16",
        "Pico y medida",
        "Mejores series",
        "3×4-6 en los básicos",
        "3' básicos / 1'30\" el resto",
        "Busca tus mejores series en los básicos con buena técnica. Es la medida del ciclo.",
    ),
]
_EMPUJE = TrainingDay(
    "Empuje",
    [
        "Incline Barbell Bench Press [4×6-10]",
        "Seated DB Press [3×8-12]",
        "Machine Flyes [3×12-15]",
        "Cable Lateral Raises [4×12-20]",
        "Parallel Bar Dips [3×8-12]",
        "Overhead Extension [3×10-15]",
    ],
)
_TIRON = TrainingDay(
    "Tirón",
    [
        "Pull-ups [4×6-10]",
        "T-Bar Row [4×8-10]",
        "Seated Cable Row [3×10-12]",
        "Cable Rear Delts [3×12-20]",
        "Incline DB Curl [3×10-12]",
        "Hammer Curl [3×10-12]",
    ],
)
_PIERNA = TrainingDay(
    "Pierna",
    [
        "Squat [4×6-10]",
        "Leg Press [3×10-15]",
        "Leg Extensions [3×12-15]",
        "Seated Leg Curl [3×10-15]",
        "Standing Calf Raise [4×10-15]",
    ],
)
_TORSO = TrainingDay(
    "Torso",
    [
        "Barbell Bench Press [4×6-8]",
        "Barbell Row [4×6-10]",
        "Arnold Press [3×8-12]",
        "Cable Crossover [3×12-15]",
        "V-Grip Lat Pulldown [3×10-12]",
        "Cable Curl [2×12-15]",
        "Rope Pushdown [2×12-15]",
    ],
)
_GLUTEO = TrainingDay(
    "Pierna y glúteo",
    [
        "Romanian Deadlift [4×6-10]",
        "Hip Thrust [4×8-12]",
        "Barbell Lunges [3×8-10]",
        "Lying Leg Curl [3×10-12]",
        "Seated Calf Raise [4×12-20]",
        "Hanging Abs [3×10-15]",
    ],
)
_AVANZADO_DIAS = [_EMPUJE, _TIRON, _PIERNA, _TORSO, _GLUTEO]
AVANZADO = Routine(
    id="if-avanzado",
    name="Ganar músculo · avanzado",
    description="3 años o más · 5 días · 16 semanas en tres bloques",
    phases=AVANZADO_FASES,
    days_by_phase=dict.fromkeys(range(1, 7), _AVANZADO_DIAS),
)


# ── 4. Fuerza ────────────────────────────────────────────────────────────
# Cuatro días: dos de sentadilla y press, dos de peso muerto y press militar. Ondulación por semana, 12 semanas.

FUERZA_FASES = [
    _fase(
        1,
        "1-4",
        "Base",
        "Técnica con carga",
        "5×5",
        "3'-4' básicos / 2' accesorios",
        "Empieza con el 75 % de tu mejor serie de 5. Sube 2,5 kg en torso y 5 kg en pierna cada semana que completes todo. La sentadilla del tercer día, al 80 % de la del primero.",
    ),
    _fase(
        2,
        "5-8",
        "Fuerza",
        "Menos reps, más peso",
        "5×3 / 3×6-8",
        "3'-5' básicos / 2' accesorios",
        "Los básicos a 1-2 repeticiones de reserva; nunca falles una repetición de sentadilla o peso muerto. La sentadilla del tercer día es ligera: el 80 % de la del primero.",
    ),
    _fase(
        3,
        "9-11",
        "Pico",
        "Series pesadas",
        "4×2 / 3×5",
        "4'-5' básicos / 2' accesorios",
        "Calienta en escalera hasta tu peso de trabajo. Los accesorios bajan a 2 series.",
    ),
    _fase(
        4,
        "12",
        "Prueba",
        "Mide tus marcas",
        "1-3 rep. pesadas",
        "5' entre intentos",
        "Sentadilla, banca y peso muerto: sube hasta una serie de 3 muy dura o un máximo de 1, con alguien que te ayude.",
    ),
]
_F_SENT = TrainingDay(
    "Sentadilla y banca",
    [
        "Squat [5×5]",
        "Barbell Bench Press [5×5]",
        "Barbell Row [3×6-8]",
        "Leg Press [2×10-12]",
        "Plank [3×45-60]",
    ],
)
_F_PM = TrainingDay(
    "Peso muerto y militar",
    [
        "Deadlift [3×5]",
        "Barbell Military Press [5×5]",
        "Pull-ups [3×5-8]",
        "Romanian Deadlift [2×8]",
        "Hanging Abs [3×10]",
    ],
)
_F_BANCA = TrainingDay(
    "Banca y sentadilla ligera",
    [
        "Barbell Bench Press [4×6-8]",
        "Squat [3×6]",
        "Close-Grip Bench Press [3×6-8]",
        "Seated Cable Row [3×8-10]",
        "Face Pull [3×12-15]",
    ],
)
_F_MILITAR = TrainingDay(
    "Militar y espalda",
    [
        "Barbell Military Press [4×6-8]",
        "Romanian Deadlift [3×6-8]",
        "Front Lat Pulldown [3×8-10]",
        "Hip Thrust [3×8-10]",
        "Barbell Curl [2×8-10]",
    ],
)
_FUERZA_DIAS = [_F_SENT, _F_PM, _F_BANCA, _F_MILITAR]
FUERZA = Routine(
    id="if-fuerza",
    name="Fuerza",
    description="Sentadilla, banca y peso muerto · 4 días · 12 semanas",
    phases=FUERZA_FASES,
    days_by_phase=dict.fromkeys(range(1, 5), _FUERZA_DIAS),
)


# ── 5. Perder grasa sin perder músculo ───────────────────────────────────
# Mantener la carga es lo que protege el músculo en déficit: el volumen baja un poco, la intensidad no.

DEFINIR_FASES = [
    _fase(
        1,
        "1-4",
        "Mantén la fuerza",
        "Déficit suave",
        "3×6-10",
        "2' básicos / 1'-1'30\" el resto",
        "Pesos de antes del déficit; si cae una repetición, no pasa nada. 8.000-10.000 pasos al día y 20' de bici suave al acabar la pierna.",
    ),
    _fase(
        2,
        "5-8",
        "Aprieta",
        "Más densidad",
        "3×8-12 + superseries",
        "1'-1'30\" entre series",
        "Brazos y hombro en superserie (dos ejercicios seguidos). Al acabar el empuje, 10' de intervalos en bici; tras el tirón, 20' de cinta inclinada.",
    ),
]
_D_TORSO = TrainingDay(
    "Torso",
    [
        "Barbell Bench Press [3×6-10]",
        "Barbell Row [3×6-10]",
        "Seated DB Press [3×8-10]",
        "Front Lat Pulldown [3×8-12]",
        "Lateral Raises [3×12-15]",
        "Triceps Pushdown [2×10-12]",
        "DB Curl [2×10-12]",
    ],
)
_D_PIERNA = TrainingDay(
    "Pierna",
    [
        "Squat [3×6-10]",
        "Romanian Deadlift [3×8-10]",
        "Leg Press [2×10-12]",
        "Lying Leg Curl [2×10-12]",
        "Standing Calf Raise [3×12-15]",
    ],
)
_D_EMPUJE = TrainingDay(
    "Empuje y core",
    [
        "Incline DB Press [3×8-12]",
        "DB Shoulder Press [3×8-12]",
        "Pec Deck [2×12-15]",
        "Parallel Bar Dips [2×8-12]",
        "Cable Crunch [3×12-15]",
    ],
)
_D_TIRON = TrainingDay(
    "Tirón y glúteo",
    [
        "Pull-ups [3×6-10]",
        "Seated Cable Row [3×10-12]",
        "Hip Thrust [3×8-12]",
        "Face Pull [2×12-15]",
        "Hammer Curl [2×10-12]",
    ],
)
DEFINIR = Routine(
    id="if-definir",
    name="Perder grasa sin perder músculo",
    description="Para la fase de déficit · 4 días + cardio · 8 semanas",
    phases=DEFINIR_FASES,
    days_by_phase={
        1: [_D_TORSO, _D_PIERNA, _D_EMPUJE, _D_TIRON],
        2: [_D_TORSO, _D_PIERNA, _D_EMPUJE, _D_TIRON],
    },
)


# ── 6. Poco tiempo ───────────────────────────────────────────────────────
# Tres sesiones de unos 45 minutos con ejercicios por parejas: mientras uno descansa, trabaja el otro.

EXPRES_FASES = [
    _fase(
        1,
        "1-4",
        "Por parejas",
        "Superseries antagonistas",
        "3×8-12",
        "1' entre parejas",
        "Haz los dos ejercicios de cada pareja seguidos y descansa un minuto. Toda la sesión, unos 45'.",
    ),
    _fase(
        2,
        "5-8",
        "Más carga",
        "Parejas pesadas",
        "4×6-10",
        "1'30\" entre parejas",
        "Sube el peso de los dos primeros ejercicios; el resto igual.",
    ),
]
_X1 = TrainingDay(
    "Día 1",
    [
        "Squat [3×8-10]",
        "Pull-ups [3×6-10]",
        "Barbell Bench Press [3×8-10]",
        "Seated Cable Row [3×10-12]",
        "Lateral Raises [2×12-15]",
        "Cable Crunch [2×12-15]",
    ],
)
_X2 = TrainingDay(
    "Día 2",
    [
        "Romanian Deadlift [3×8-10]",
        "Seated DB Press [3×8-12]",
        "Leg Press [3×10-12]",
        "Front Lat Pulldown [3×10-12]",
        "EZ Bar Curl [2×10-12]",
        "Rope Pushdown [2×10-12]",
    ],
)
_X3 = TrainingDay(
    "Día 3",
    [
        "DB Lunges [3×10]",
        "Incline DB Press [3×8-12]",
        "Hip Thrust [3×10-12]",
        "Barbell Row [3×8-10]",
        "Face Pull [2×12-15]",
        "Plank [2×45-60]",
    ],
)
EXPRES = Routine(
    id="if-expres",
    name="Poco tiempo",
    description="3 días de 45 minutos · 8 semanas · por parejas",
    phases=EXPRES_FASES,
    days_by_phase={1: [_X1, _X2, _X3], 2: [_X1, _X2, _X3]},
)


# ── 7. Super Saiyajin ────────────────────────────────────────────────────
# El reparto (torso, pierna, empuje, tirón, pierna) y las 12 semanas vienen de «Super Saiyan: ULPPL», de Roshen T.
# (Boostcamp). Los ejercicios, las series y las fases son nuestros: más hombro lateral, espalda y pecho alto, que es lo
# que ensancha la figura. En las descargas cada ejercicio baja a 2 series de verdad, no solo en la nota.

SAIYAJIN_FASES = [
    _fase(
        1,
        "1-5",
        "Base",
        "Volumen",
        "3-4×8-12",
        "2'-3' básicos / 1'-1'30\" aislamiento",
        "Deja 2 repeticiones en reserva en los básicos y 1 en el aislamiento. La semana 1 es para encontrar tus pesos.",
    ),
    _fase(
        2,
        "6",
        "Descarga",
        "Recupera",
        "2×8-12",
        "1'30\" entre series",
        "Mismos pesos y solo 2 series por ejercicio. Nada cerca del fallo.",
    ),
    _fase(
        3,
        "7-11",
        "Transformación",
        "Más peso en los básicos",
        "4×5-8 / 3×10-15",
        "3' básicos / 1'30\" aislamiento",
        "Deja 1-2 repeticiones en reserva en los básicos. La última serie del último ejercicio de cada día, al fallo técnico.",
    ),
    _fase(
        4,
        "12",
        "Descarga y medida",
        "Recupera y compara",
        "2×8-12",
        "1'30\" entre series",
        "Solo 2 series por ejercicio. Al final de la semana, mide peso, cintura y fotos, y compáralos con la semana 1.",
    ),
]
_S_TORSO = TrainingDay(
    "Torso",
    [
        "Incline Barbell Bench Press [4×6-10]",
        "Pull-ups [4×6-10]",
        "Machine Row [3×8-12]",
        "Cable Lateral Raises [4×12-20]",
        "Incline DB Curl [3×10-15]",
        "Rope Pushdown [3×10-15]",
    ],
)
_S_PIERNA_A = TrainingDay(
    "Pierna A",
    [
        "Squat [4×6-10]",
        "Leg Press [3×10-15]",
        "Seated Leg Curl [3×10-15]",
        "Standing Calf Raise [4×10-15]",
        "Cable Crunch [3×10-15]",
    ],
)
_S_EMPUJE = TrainingDay(
    "Empuje",
    [
        "Incline DB Press [4×8-12]",
        "Seated DB Press [3×8-12]",
        "Machine Flyes [3×12-15]",
        "Lateral Raises [4×12-20]",
        "Overhead Extension [3×10-15]",
    ],
)
_S_TIRON = TrainingDay(
    "Tirón",
    [
        "Front Lat Pulldown [4×8-12]",
        "Seated Cable Row [3×10-12]",
        "DB Row [3×8-12]",
        "Face Pull [3×12-20]",
        "EZ Bar Curl [3×8-12]",
        "Hammer Curl [2×10-15]",
    ],
)
_S_PIERNA_B = TrainingDay(
    "Pierna B",
    [
        "Romanian Deadlift [4×6-10]",
        "Hip Thrust [3×8-12]",
        "Leg Extensions [3×12-15]",
        "Lying Leg Curl [3×10-15]",
        "Seated Calf Raise [4×12-20]",
        "Hanging Abs [3×10-15]",
    ],
)
_S_BASE = [_S_TORSO, _S_PIERNA_A, _S_EMPUJE, _S_TIRON, _S_PIERNA_B]


def _dias(dias: list[TrainingDay], cambio) -> list[TrainingDay]:
    return [TrainingDay(d.name, [cambio(x) for x in d.exercises]) for d in dias]


# En la descarga, todo a 2 series; en la transformación, los básicos de 6-10 pasan a 5-8.
_S_DESCARGA = _dias(_S_BASE, lambda x: re.sub(r"\[\d+×", "[2×", x))
_S_FUERTE = _dias(_S_BASE, lambda x: x.replace("[4×6-10]", "[4×5-8]"))
SAIYAJIN = Routine(
    id="if-super-saiyajin",
    name="Super Saiyajin",
    description="Intermedio o avanzado · 5 días · 12 semanas",
    phases=SAIYAJIN_FASES,
    days_by_phase={1: _S_BASE, 2: _S_DESCARGA, 3: _S_FUERTE, 4: _S_DESCARGA},
)


# ── 8. Guerrera ──────────────────────────────────────────────────────────
# Para quien empieza y quiere caña: tres semanas de cuerpo entero para aprender y luego cuatro días, dos de glúteo y
# pierna y dos de espalda y hombro (lo que dibuja la silueta). La dureza llega con la carga, no con la primera semana.

GUERRERA_FASES = [
    _fase(
        1,
        "1-3",
        "Despierta",
        "3 días: aprende y coge el hábito",
        "2-3×10-12",
        "1'30\" entre series",
        "Tres días, uno sí y uno no. Acaba cada serie sabiendo que podrías hacer 2 o 3 más. Al terminar, 15' de cinta con cuesta, andando.",
    ),
    _fase(
        2,
        "4-7",
        "Enciende",
        "4 días: más series, más peso",
        "3-4×8-15",
        "2' los dos primeros / 1' el resto",
        "Deja 1 o 2 repeticiones en reserva. Cuando llegues arriba en todas las series, sube el peso. Tras el torso, 20' de cinta con cuesta. Cada día, 8.000 pasos.",
    ),
    _fase(
        3,
        "8",
        "Descarga",
        "Recupera para lo que viene",
        "2×8-15",
        "1'30\" entre series",
        "Mismos pesos y solo 2 series por ejercicio. Mide cintura y cadera, y hazte una foto.",
    ),
    _fase(
        4,
        "9-12",
        "Revienta",
        "Pesado y con intervalos",
        "4×6-10 / 3×10-15",
        "2'-3' los dos primeros / 1' el resto",
        'Deja 1 repetición en reserva; en los dos últimos ejercicios, ve al límite sin perder la técnica. Tras el torso, 10\' de intervalos en bici: 20" fuerte y 40" suave. Cada día, 10.000 pasos.',
    ),
]
_W_1 = TrainingDay(
    "Cuerpo entero 1",
    [
        "Leg Press [3×10-12]",
        "Front Lat Pulldown [3×10-12]",
        "Hip Thrust [3×10-12]",
        "Flat Machine Press [2×10-12]",
        "Seated Leg Curl [2×10-12]",
        "Plank [3×20-40]",
    ],
)
_W_2 = TrainingDay(
    "Cuerpo entero 2",
    [
        "Romanian Deadlift [3×10-12]",
        "Machine Row [3×10-12]",
        "Leg Extensions [2×12-15]",
        "Seated DB Press [2×10-12]",
        "Hyperextensions [2×10-12]",
        "Floor Crunch [3×12-15]",
    ],
)
_W_3 = TrainingDay(
    "Cuerpo entero 3",
    [
        "Hip Thrust [3×10-12]",
        "Seated Cable Row [3×10-12]",
        "Leg Press [3×10-12]",
        "DB Lunges [2×8-10]",
        "Machine Lateral Raises [2×12-15]",
        "Plank [3×20-40]",
    ],
)
_W_GLUTEO_A = TrainingDay(
    "Glúteo y pierna A",
    [
        "Hip Thrust [4×8-12]",
        "Leg Press [3×10-12]",
        "DB Lunges [3×10-12]",
        "Seated Leg Curl [3×10-15]",
        "Standing Calf Raise [3×12-15]",
        "Cable Crunch [3×12-15]",
    ],
)
_W_TORSO_A = TrainingDay(
    "Espalda y hombro A",
    [
        "Front Lat Pulldown [4×8-12]",
        "Incline DB Press [3×8-12]",
        "Seated Cable Row [3×10-12]",
        "Lateral Raises [4×12-20]",
        "Rope Pushdown [2×12-15]",
        "Plank [3×30-60]",
    ],
)
_W_GLUTEO_B = TrainingDay(
    "Glúteo y pierna B",
    [
        "Squat [4×8-12]",
        "Romanian Deadlift [4×8-12]",
        "Hip Thrust [3×12-15]",
        "Leg Extensions [3×12-15]",
        "Hyperextensions [3×12-15]",
        "Leg Raises [3×10-15]",
    ],
)
_W_TORSO_B = TrainingDay(
    "Espalda y hombro B",
    [
        "Machine Row [3×10-12]",
        "Seated DB Press [3×8-12]",
        "V-Grip Lat Pulldown [3×10-12]",
        "Cable Lateral Raises [3×12-20]",
        "Face Pull [3×12-20]",
        "DB Curl [2×12-15]",
    ],
)
_W_BASE = [_W_GLUTEO_A, _W_TORSO_A, _W_GLUTEO_B, _W_TORSO_B]
GUERRERA = Routine(
    id="if-guerrera",
    name="Guerrera",
    description="Empezar fuerte · 3 días y luego 4 · 12 semanas · glúteo, pierna y espalda",
    phases=GUERRERA_FASES,
    days_by_phase={
        1: [_W_1, _W_2, _W_3],
        2: _W_BASE,
        3: _dias(_W_BASE, lambda x: re.sub(r"\[\d+×", "[2×", x)),
        4: _dias(_W_BASE, lambda x: x.replace("[4×8-12]", "[4×6-10]")),
    },
)


#: Los planes de IronFlet, del más sencillo al más exigente.
PLANES: list[Routine] = [
    DESDE_CERO,
    GUERRERA,
    INTERMEDIO,
    AVANZADO,
    SAIYAJIN,
    FUERZA,
    DEFINIR,
    EXPRES,
]

#: Días de gimnasio a la semana (Empezar desde cero alterna sus dos días A y B en tres sesiones).
DIAS_SEMANA: dict[str, int] = {
    "if-desde-cero": 3,
    "if-guerrera": 4,
    "if-intermedio": 4,
    "if-avanzado": 5,
    "if-super-saiyajin": 5,
    "if-fuerza": 4,
    "if-definir": 4,
    "if-expres": 3,
}

#: Para quién es cada plan, en la web y en la app.
PARA_QUIEN: dict[str, str] = {
    "if-desde-cero": "Nunca has entrenado con pesas, o hace años. Aprendes los movimientos con máquinas y llegas a los básicos con barra.",
    "if-guerrera": "Empiezas ahora, quieres perder grasa y ganar glúteo, pierna y espalda, y no te asusta sudar. Tres semanas para aprender, y después cuatro días de verdad.",
    "if-intermedio": "Llevas uno a tres años y ya no avanzas con la rutina de siempre. Cuatro días y bloques que cambian el estímulo.",
    "if-avanzado": "Tienes la técnica y tu cuerpo se sabe tus rutinas. Cinco días, cada músculo dos veces y con ejercicios distintos.",
    "if-super-saiyajin": "Ya entrenas, estás en forma y quieres un cambio que se note. Más hombro, espalda y pecho alto, con su guía de comida.",
    "if-fuerza": "Quieres mover más kilos en sentadilla, banca y peso muerto. Pocas repeticiones, descansos largos y una prueba al final.",
    "if-definir": "Vas a comer menos para perder grasa. Mantienes las cargas para no perder lo ganado y sumas cardio.",
    "if-expres": "Tienes tres huecos de tres cuartos de hora. Ejercicios por parejas para que no sobre ni un minuto.",
}
