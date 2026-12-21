"""Cómo se hace cada ejercicio, corto y en español: la ficha del ejercicio y los vídeos de TikTok.

Resumen a mano de las instrucciones de `exercise_details.py` (Free Exercise DB, dominio público, en inglés): una
frase y tres claves cortas (≤ 33 caracteres, caben en la ficha y en el vídeo). La clave del diccionario es el slug
de la foto (`exercise_images.EXERCISE_IMAGE`), igual que en `exercise_details`. Un ejercicio que no esté aquí no
pinta la sección: no hay traducción automática.

Es también la fuente de los vídeos de la rutina (tiktok/estilo/rutina_video.py lo carga de aquí).
"""

from __future__ import annotations


def tecnica_de(key: str) -> tuple[str, list[str]] | None:
    """(frase, claves) del ejercicio `key` (nombre canónico en inglés), o None."""
    from exercise_images import EXERCISE_IMAGE

    slug = EXERCISE_IMAGE.get(key)
    return POR_NOMBRE.get(key) or (TECNICA.get(slug) if slug else None)


#: Los que comparten slug con otro ejercicio, pero no se hacen igual: aquí manda el nombre.
POR_NOMBRE: dict[str, tuple[str, list[str]]] = {
    "Leg Raises": (
        "Tumbado, baja las piernas juntas sin despegar la zona lumbar.",
        ["Zona lumbar pegada al suelo", "Baja despacio", "Para si la espalda se despega"],
    ),
    "Hammer Curl": (
        "Palmas mirándose: sube las dos mancuernas sin mover los codos.",
        ["Palmas mirándose", "Codos quietos junto al cuerpo", "Baja en 3 segundos"],
    ),
    "Machine Lateral Raises": (
        "Empuja las almohadillas con los brazos hasta la altura del hombro.",
        ["Espalda en el respaldo", "Empuja con los brazos, no la mano", "Baja en 3 segundos"],
    ),
}


TECNICA: dict[str, tuple[str, list[str]]] = {
    "Smith_Machine_Bench_Press": (
        "Baja lento hasta el pecho y empuja sin rebotar.",
        [
            "Agarre algo más ancho que hombros",
            "Baja lento a mitad del pecho",
            "Sube en uno, baja en dos",
        ],
    ),
    "Incline_Dumbbell_Flyes": (
        "Codos un poco doblados, abre en arco y cierra apretando el pecho.",
        ["Banco a 30° como mucho", "Codos un poco doblados", "Abre en arco, cierra apretando"],
    ),
    "Incline_Dumbbell_Press": (
        "Baja controlando hasta los lados del pecho y empuja arriba.",
        [
            "Banco inclinado, espalda pegada",
            "Baja hasta los lados del pecho",
            "Empuja y junta arriba",
        ],
    ),
    "Butterfly": (
        "Brazos a la altura del hombro, junta despacio y aprieta un segundo.",
        [
            "Espalda pegada al respaldo",
            "Brazos a la altura del hombro",
            "Aprieta un segundo al cerrar",
        ],
    ),
    "Barbell_Curl": (
        "Codos pegados al cuerpo: solo se mueven los antebrazos.",
        ["Agarre al ancho de hombros", "Codos pegados, sin balanceo", "Aprieta arriba, baja lento"],
    ),
    "Preacher_Curl": (
        "Brazos apoyados en el banco, sube apretando y baja hasta casi estirar.",
        ["Brazos apoyados en el banco", "Sube apretando el bíceps", "Baja lento, casi estirado"],
    ),
    "Hammer_Curls": (
        "Palmas mirándose, sube un brazo y luego el otro sin mover el codo.",
        ["Palmas mirándose", "Codo quieto junto al cuerpo", "Alterna brazo y brazo"],
    ),
    "Wide-Grip_Lat_Pulldown": (
        "Pecho arriba y lleva la barra a la parte alta del pecho.",
        ["Agarre ancho, palmas al frente", "Pecho arriba, leve arco", "Barra al pecho alto"],
    ),
    "One-Arm_Dumbbell_Row": (
        "Espalda recta y tira de la mancuerna hacia la cadera.",
        ["Rodilla y mano en el banco", "Espalda recta, paralela al suelo", "Tira hacia la cadera"],
    ),
    "Full_Range-Of-Motion_Lat_Pulldown": (
        "Mejor haz el jalón al pecho: trabaja lo mismo y cuida el hombro.",
        ["Con muy poco peso", "Para a la altura de las orejas", "Déjalo si el hombro tira"],
    ),
    "Seated_Cable_Rows": (
        "Espalda neutra y lleva el agarre al abdomen juntando escápulas.",
        ["Rodillas un poco dobladas", "Espalda recta, sin balanceo", "Junta escápulas al tirar"],
    ),
    "EZ-Bar_Skullcrusher": (
        "Brazos quietos, baja la barra hacia la frente y extiende el codo.",
        ["Agarre cerrado, codos dentro", "Baja la barra hacia la frente", "Solo se mueve el codo"],
    ),
    "Close-Grip_Barbell_Bench_Press": (
        "Agarre cerrado y codos pegados al cuerpo todo el recorrido.",
        ["Agarre al ancho de hombros", "Codos pegados al cuerpo", "Baja a mitad del pecho"],
    ),
    "Triceps_Pushdown": (
        "Codos pegados a los costados, empuja hasta estirar del todo.",
        ["Codos pegados a los costados", "Empuja hasta estirar", "Sube controlando"],
    ),
    "Seated_Dumbbell_Press": (
        "Espalda apoyada, empuja arriba hasta juntar y baja a los hombros.",
        ["Espalda en el respaldo", "Palmas al frente, a los hombros", "Empuja hasta juntar arriba"],
    ),
    "Arnold_Dumbbell_Press": (
        "Empieza con las palmas hacia ti y gíralas mientras empujas.",
        ["Palmas hacia ti al empezar", "Gira las palmas al subir", "Deshaz el giro al bajar"],
    ),
    "Side_Lateral_Raise": (
        "Sin balanceo, sube a los lados hasta la altura de los hombros.",
        ["Torso quieto, sin balanceo", "Codos un poco doblados", "Sube hasta los hombros"],
    ),
    "Reverse_Flyes": (
        "Pecho apoyado, abre los brazos en arco apretando la espalda alta.",
        ["Pecho apoyado en el banco", "Codos un poco doblados", "Abre en arco hacia los lados"],
    ),
    "Leg_Extensions": (
        "Rodilla a noventa grados, estira la pierna y baja despacio.",
        ["Rodillas a 90°", "Almohadilla sobre el tobillo", "Estira, aprieta y baja lento"],
    ),
    "Leg_Press": (
        "Pies al ancho de hombros, baja hasta noventa grados y empuja con talones.",
        [
            "Pies al ancho de hombros",
            "Baja hasta 90° de rodilla",
            "Empuja con talones, sin bloquear",
        ],
    ),
    "Romanian_Deadlift": (
        "Espalda recta y cadera atrás: baja la barra pegada a las piernas.",
        ["Rodillas un poco dobladas", "Cadera atrás, espalda recta", "Barra pegada a las piernas"],
    ),
    "Lying_Leg_Curls": (
        "Cadera pegada al banco, sube los talones hacia los glúteos.",
        ["Almohadilla bajo los gemelos", "Cadera pegada al banco", "Talones a los glúteos"],
    ),
    "Bodyweight_Walking_Lunge": (
        "Paso largo, baja hasta que la rodilla de atrás casi toque el suelo.",
        ["Torso recto", "Rodilla delantera sobre el pie", "Empuja con el talón"],
    ),
    "Standing_Barbell_Calf_Raise": (
        "Sube de puntillas todo lo que puedas y baja despacio.",
        ["Hombros bajo las almohadillas", "Sube de puntillas al máximo", "Baja lento, estira"],
    ),
    "Seated_Calf_Raise": (
        "Talones fuera de la plataforma: sube alto y baja estirando.",
        ["Puntas en la plataforma", "Sube los talones al máximo", "Baja estirando el gemelo"],
    ),
    "Air_Bike": (
        "Codo hacia la rodilla contraria, pedaleando sin tirar del cuello.",
        ["Lumbar pegada al suelo", "Manos junto a la cabeza", "Codo a la rodilla contraria"],
    ),
    "Alternate_Incline_Dumbbell_Curl": (
        "Brazos colgando del banco inclinado, sube un brazo y luego el otro.",
        ["Banco inclinado, espalda pegada", "Codos quietos atrás", "Alterna, baja lento"],
    ),
    "Barbell_Bench_Press_-_Medium_Grip": (
        "Baja la barra a mitad del pecho y empuja sin despegar la espalda.",
        ["Escápulas juntas y abajo", "Barra a mitad del pecho", "Pies firmes en el suelo"],
    ),
    "Barbell_Deadlift": (
        "Barra pegada a las piernas: empuja el suelo y estira la cadera.",
        ["Barra sobre mitad del pie", "Espalda recta, pecho arriba", "Barra pegada a las piernas"],
    ),
    "Barbell_Hip_Thrust": (
        "Espalda en el banco, sube la cadera y aprieta glúteos arriba.",
        ["Escápulas en el banco", "Barra sobre la cadera", "Aprieta glúteos arriba"],
    ),
    "Barbell_Squat": (
        "Pecho arriba, baja como sentándote y sube empujando con todo el pie.",
        ["Barra sobre los trapecios", "Rodillas hacia las puntas", "Baja a paralelo, sube fuerte"],
    ),
    "Barbell_Walking_Lunge": (
        "Paso largo con la barra, baja recto y avanza con la otra pierna.",
        [
            "Barra en la espalda, torso recto",
            "Rodilla de atrás casi al suelo",
            "Empuja con el talón",
        ],
    ),
    "Bent_Over_Barbell_Row": (
        "Torso inclinado y espalda recta: lleva la barra al ombligo.",
        ["Inclínate unos 45°", "Espalda recta, rodillas flex.", "Barra al ombligo"],
    ),
    "Bent_Over_Two-Dumbbell_Row": (
        "Pecho en el apoyo: tira de las asas llevando los codos atrás.",
        ["Pecho pegado al apoyo", "Codos cerca del cuerpo", "Junta escápulas, vuelve lento"],
    ),
    "Bicycling_Stationary": (
        "Ajusta el sillín y pedalea a ritmo constante.",
        ["Sillín a la altura de cadera", "Rodilla casi estirada abajo", "Ritmo constante"],
    ),
    "Cable_Crossover": (
        "Codos un poco doblados, junta las manos delante en arco.",
        ["Un paso adelante, torso firme", "Codos un poco doblados", "Junta en arco y aprieta"],
    ),
    "Cable_Crunch": (
        "De rodillas, enrolla la columna llevando los codos a los muslos.",
        ["Cuerda junto a la cabeza", "Cadera quieta", "Enrolla codos a muslos"],
    ),
    "Calf_Press": (
        "Puntas en la plataforma: empuja de puntillas y baja estirando.",
        ["Puntas en el borde", "Piernas casi estiradas", "Sube alto, baja estirando"],
    ),
    "Crunches": (
        "Sube los hombros del suelo apretando el abdomen, sin tirar del cuello.",
        ["Pies en el suelo, rodillas flex.", "Sube solo los hombros", "Suelta el aire al subir"],
    ),
    "Decline_Dumbbell_Bench_Press": (
        "En banco declinado, baja a los lados del pecho y empuja.",
        ["Pies sujetos en el banco", "Baja a los lados del pecho", "Empuja y junta arriba"],
    ),
    "Dips_-_Triceps_Version": (
        "Cuerpo recto y codos atrás: baja a 90° y sube estirando.",
        ["Torso recto, sin inclinarte", "Codos pegados atrás", "Baja a 90°, sube estirando"],
    ),
    "Dumbbell_Bicep_Curl": (
        "Codos pegados y palmas arriba: sube sin balancear el cuerpo.",
        ["Codos pegados al cuerpo", "Gira la palma al subir", "Baja lento, sin balanceo"],
    ),
    "Dumbbell_Lunges": (
        "Paso adelante con mancuernas, baja recto y vuelve empujando.",
        ["Torso recto, mancuernas abajo", "Rodilla delantera sobre el pie", "Vuelve con el talón"],
    ),
    "EZ-Bar_Curl": (
        "Barra Z con codos quietos: sube apretando y baja despacio.",
        ["Agarre en la curva de la barra", "Codos quietos", "Aprieta arriba, baja lento"],
    ),
    "Elliptical_Trainer": (
        "Espalda recta y ritmo constante, empujando con brazos y piernas.",
        ["Espalda recta", "Talones apoyados", "Ritmo constante"],
    ),
    "Face_Pull": (
        "Cuerda a la altura de la cara: tira separando las manos.",
        ["Polea a la altura de la cara", "Codos altos", "Separa las manos al final"],
    ),
    "Front_Plate_Raise": (
        "Disco con los brazos casi rectos, sube a la altura de los ojos.",
        ["Brazos casi estirados", "Sube a la altura de los ojos", "Sin balancear el cuerpo"],
    ),
    "Hanging_Leg_Raise": (
        "Colgado sin balancearte, sube las piernas con el abdomen.",
        ["Cuelga quieto de la barra", "Sube con el abdomen", "Baja controlando"],
    ),
    "Hyperextensions_Back_Extensions": (
        "Baja con la espalda recta y sube hasta alinear el cuerpo.",
        ["Cadera en el borde del banco", "Espalda recta siempre", "Sube hasta alinear, no más"],
    ),
    "Incline_Dumbbell_Curl": (
        "Brazos colgando en el banco inclinado: sube las dos mancuernas.",
        ["Banco inclinado, brazos atrás", "Codos quietos", "Aprieta arriba, baja lento"],
    ),
    "Jogging_Treadmill": (
        "Ritmo suave y constante, pisando con todo el pie.",
        ["Mira al frente", "Zancada corta", "Ritmo que te deje hablar"],
    ),
    "Lying_Triceps_Press": (
        "Tumbado, baja la barra hacia la frente moviendo solo los codos.",
        ["Brazos verticales al empezar", "Codos quietos y cerrados", "Barra hacia la frente"],
    ),
    "Machine_Bench_Press": (
        "Asiento a la altura del pecho, empuja sin bloquear los codos.",
        ["Asas a la altura del pecho", "Espalda pegada al respaldo", "Empuja sin bloquear"],
    ),
    "Oblique_Crunches": (
        "De lado, sube el hombro hacia la cadera apretando el oblicuo.",
        ["Tumbado de lado", "Mano junto a la cabeza", "Hombro hacia la cadera"],
    ),
    "Plank": (
        "Cuerpo recto de cabeza a talones, apretando abdomen y glúteos.",
        ["Codos bajo los hombros", "Cuerpo en línea recta", "Aprieta abdomen y glúteos"],
    ),
    "Pullups": (
        "Cuelga con los brazos estirados y sube hasta pasar la barbilla.",
        ["Agarre algo más ancho", "Pecho hacia la barra", "Baja hasta estirar"],
    ),
    "Pushups": (
        "Cuerpo recto: baja el pecho casi al suelo y empuja.",
        ["Manos bajo los hombros", "Cuerpo en línea recta", "Pecho casi al suelo"],
    ),
    "Reverse_Barbell_Curl": (
        "Palmas hacia abajo, sube la barra con los codos quietos.",
        ["Agarre prono, palmas abajo", "Codos pegados", "Baja lento"],
    ),
    "Reverse_Grip_Bent-Over_Rows": (
        "Palmas arriba, inclinado, lleva la barra al ombligo.",
        ["Agarre supino", "Torso inclinado, espalda recta", "Barra al ombligo"],
    ),
    "Reverse_Grip_Triceps_Pushdown": (
        "Palmas arriba, estira los brazos hacia abajo con los codos fijos.",
        ["Agarre supino", "Codos pegados al cuerpo", "Estira del todo abajo"],
    ),
    "Seated_Leg_Curl": (
        "Sentado, lleva los talones hacia abajo y atrás, y vuelve lento.",
        ["Rodilla alineada con la máquina", "Talones abajo y atrás", "Vuelve despacio"],
    ),
    "Smith_Machine_Incline_Bench_Press": (
        "Banco inclinado: baja la barra a la parte alta del pecho.",
        ["Banco a 30-45°", "Barra a la parte alta del pecho", "Empuja sin rebotar"],
    ),
    "Smith_Machine_Overhead_Shoulder_Press": (
        "Sentado en multipower, baja a la barbilla y empuja arriba.",
        ["Espalda pegada al respaldo", "Baja a la barbilla", "Empuja sin bloquear"],
    ),
    "Standing_Biceps_Cable_Curl": (
        "De pie en la polea, sube la barra con los codos quietos.",
        ["Codos pegados al cuerpo", "Sube apretando", "Baja lento, tensión siempre"],
    ),
    "Standing_Dumbbell_Triceps_Extension": (
        "Mancuerna detrás de la cabeza, estira los brazos hacia arriba.",
        ["Codos cerca de la cabeza", "Baja detrás de la nuca", "Estira del todo arriba"],
    ),
    "Standing_Military_Press": (
        "De pie, empuja la barra desde la clavícula hasta arriba.",
        ["Abdomen y glúteos firmes", "Barra desde la clavícula", "Cabeza atrás al pasar"],
    ),
    "T-Bar_Row_with_Handle": (
        "Inclinado y con la espalda recta, tira del asa hacia el pecho.",
        ["Pies firmes, rodillas flex.", "Espalda recta", "Asa hacia el pecho"],
    ),
    "Tricep_Dumbbell_Kickback": (
        "Codo pegado y quieto: estira el brazo hacia atrás.",
        ["Torso inclinado, espalda recta", "Codo pegado al cuerpo", "Estira atrás y aprieta"],
    ),
    "Upright_Barbell_Row": (
        "Barra pegada al cuerpo, sube los codos hasta los hombros.",
        ["Agarre al ancho de hombros", "Barra pegada al cuerpo", "Codos más altos que manos"],
    ),
    "V-Bar_Pulldown": (
        "Agarre en V, tira hacia la parte alta del pecho sacando pecho.",
        ["Muslos bajo los rodillos", "Saca pecho al tirar", "Asa a la parte alta del pecho"],
    ),
}
