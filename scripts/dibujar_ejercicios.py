"""Los clips de los ejercicios, dibujados por nosotros: un muñeco de líneas que hace una repetición.

Sustituyen a las fotos de Free Exercise DB, cuyo README avisa de que sus imágenes no son de dominio público. Cada
ejercicio es una postura A y una postura B (ángulos de cada segmento y dónde se apoya el cuerpo); el clip va de A a B
y vuelve, con pausas en los extremos. El muñeco mira a la derecha (vista de lado) o de frente cuando así se entiende
mejor (presses de hombro, jalones, elevaciones laterales, aperturas). Tinta para el cuerpo, gris para los miembros de
atrás, verde para el material: la paleta de la app (theme.py).

Escribe `assets/movimiento/<slug>.webp` para cada slug de `exercise_images.EXERCISE_IMAGE` y una hoja de contacto en
`dist/dibujos.png` para revisarlos de un vistazo.

    .venv/bin/python scripts/dibujar_ejercicios.py [slug…]

Ángulos en grados, sentido de la pantalla (y hacia abajo): 0 derecha, 90 abajo, 180 izquierda, -90 (o 270) arriba.
"""

from __future__ import annotations

import math
import sys
from collections.abc import Callable
from pathlib import Path

from PIL import Image, ImageDraw

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))

ANCHO, ALTO = 300, 210
SUELO = 196
ESCALA = 3  # se dibuja a 3× y se reduce: bordes suaves
PAPEL = (243, 244, 241)
TINTA = (11, 15, 12)
ATRAS = (138, 145, 139)
VERDE = (11, 122, 62)
MUEBLE = (201, 206, 198)
MUEBLE_BORDE = (150, 156, 149)

# largos de los segmentos
CUELLO, CABEZA = 15, 10
TRONCO, BRAZO, ANTEBRAZO, MUSLO, PIERNA, PIE = 48, 28, 26, 38, 36, 13
HOMBROS, CADERAS = 16, 9  # medio ancho, vista de frente
GROSOR = {"tronco": 9, "brazo": 6, "antebrazo": 5, "muslo": 8, "pierna": 6, "pie": 5}

DE_PIE = {"tronco": -90, "brazo": 90, "antebrazo": 90, "muslo": 90, "pierna": 90, "pie": 0}


def _v(angulo: float, largo: float) -> tuple[float, float]:
    r = math.radians(angulo)
    return largo * math.cos(r), largo * math.sin(r)


def _suma(p, v, k: float = 1.0):
    return p[0] + k * v[0], p[1] + k * v[1]


def articulaciones(pose: dict) -> dict:
    """Los puntos del cuerpo de una postura.

    `tobillo` (x, y) apoya el pie y deja que la cadera salga de las piernas; `punta` apoya la punta del pie (gemelos);
    `cadera` coloca la cadera directamente. Los miembros de atrás (`brazo2`, `muslo2`…) copian a los de delante si no
    se dan. De frente, el lado izquierdo es el espejo del derecho salvo que se dé el suyo.
    """
    p = {**DE_PIE, **pose}
    frente = p.get("vista") == "frente"
    lado2 = {k: p.get(f"{k}2", p[k]) for k in ("brazo", "antebrazo", "muslo", "pierna", "pie")}
    if frente:
        lado2 = {k: 180 - v if f"{k}2" not in p else v for k, v in lado2.items()}
    muslo, pierna = _v(p["muslo"], MUSLO), _v(p["pierna"], PIERNA)
    if "punta" in p:
        tobillo = _suma(p["punta"], _v(p["pie"], PIE), -1)
        cadera = _suma(_suma(tobillo, pierna, -1), muslo, -1)
    elif "tobillo" in p:
        cadera = _suma(_suma(p["tobillo"], pierna, -1), muslo, -1)
    else:
        cadera = p["cadera"]
    if frente:
        cadera = (cadera[0] - CADERAS * 0, cadera[1])
    hombro = _suma(cadera, _v(p["tronco"], TRONCO))
    cabeza = _suma(hombro, _v(p.get("cuello", p["tronco"]), CUELLO))
    j = {"cadera": cadera, "hombro": hombro, "cabeza": cabeza, "frente": frente}
    lados = [("", p), ("2", lado2)]
    for suf, a in lados:
        dx_h = (HOMBROS if suf == "" else -HOMBROS) if frente else 0
        dx_c = (CADERAS if suf == "" else -CADERAS) if frente else 0
        h = (hombro[0] + dx_h, hombro[1])
        c = (cadera[0] + dx_c, cadera[1])
        codo = _suma(h, _v(a["brazo"], BRAZO))
        mano = _suma(codo, _v(a["antebrazo"], ANTEBRAZO))
        rodilla = _suma(c, _v(a["muslo"], MUSLO))
        tob = _suma(rodilla, _v(a["pierna"], PIERNA))
        punta = _suma(tob, _v(a["pie"], PIE))
        j.update(
            {
                f"hombro{suf}": h,
                f"cadera{suf}": c,
                f"codo{suf}": codo,
                f"mano{suf}": mano,
                f"rodilla{suf}": rodilla,
                f"tobillo{suf}": tob,
                f"punta{suf}": punta,
            }
        )
    return j


class Lienzo:
    def __init__(self):
        self.img = Image.new("RGB", (ANCHO * ESCALA, ALTO * ESCALA), PAPEL)
        self.d = ImageDraw.Draw(self.img)

    def _p(self, p):
        return p[0] * ESCALA, p[1] * ESCALA

    def linea(self, a, b, color=TINTA, grosor: float = 5):
        w = grosor * ESCALA
        self.d.line([self._p(a), self._p(b)], fill=color, width=round(w))
        for q in (a, b):
            x, y = self._p(q)
            self.d.ellipse([x - w / 2, y - w / 2, x + w / 2, y + w / 2], fill=color)

    def circulo(self, c, r, color=TINTA, borde=None, grosor: float = 0):
        x, y = self._p(c)
        r *= ESCALA
        self.d.ellipse(
            [x - r, y - r, x + r, y + r], fill=color, outline=borde, width=round(grosor * ESCALA)
        )

    def rect(self, x0, y0, x1, y1, color=MUEBLE, borde=MUEBLE_BORDE):
        self.d.rounded_rectangle(
            [x0 * ESCALA, y0 * ESCALA, x1 * ESCALA, y1 * ESCALA],
            radius=2 * ESCALA,
            fill=color,
            outline=borde,
            width=ESCALA,
        )

    def poligono(self, puntos, color=MUEBLE, borde=MUEBLE_BORDE):
        self.d.polygon([self._p(p) for p in puntos], fill=color, outline=borde, width=ESCALA)

    def final(self) -> Image.Image:
        return self.img.resize((ANCHO, ALTO), Image.LANCZOS)


def cuerpo(lz: Lienzo, j: dict) -> None:
    """El muñeco: primero lo de atrás en gris, luego el tronco, la cabeza y lo de delante en tinta."""
    color2 = TINTA if j["frente"] else ATRAS
    for suf, color in (("2", color2), ("", TINTA)):
        lz.linea(j[f"cadera{suf}"], j[f"rodilla{suf}"], color, GROSOR["muslo"])
        lz.linea(j[f"rodilla{suf}"], j[f"tobillo{suf}"], color, GROSOR["pierna"])
        lz.linea(j[f"tobillo{suf}"], j[f"punta{suf}"], color, GROSOR["pie"])
        if suf == "2":
            lz.linea(j["hombro2"], j["codo2"], color, GROSOR["brazo"])
            lz.linea(j["codo2"], j["mano2"], color, GROSOR["antebrazo"])
    if j["frente"]:
        lz.linea(j["hombro2"], j["hombro"], TINTA, GROSOR["tronco"])
        lz.linea(j["cadera2"], j["cadera"], TINTA, GROSOR["tronco"])
    lz.linea(j["cadera"], j["hombro"], TINTA, GROSOR["tronco"] + (4 if j["frente"] else 0))
    lz.circulo(j["cabeza"], CABEZA)
    lz.linea(j["hombro"], j["codo"], TINTA, GROSOR["brazo"])
    lz.linea(j["codo"], j["mano"], TINTA, GROSOR["antebrazo"])


def D(f):
    """Marca un material que se dibuja delante del cuerpo (lo que se coge, los cables)."""
    f.delante = True
    return f


# ── el material ─────────────────────────────────────────────────────────────


def disco(lz, c, r=13):
    lz.circulo(c, r, VERDE)
    lz.circulo(c, 3, PAPEL)


@D
def barra(lz, j, lado=True):
    """Barra vista de lado: un disco en las manos; de frente: la barra entre las dos manos con sus discos."""
    if j["frente"]:
        a, b = j["mano2"], j["mano"]
        lz.linea((a[0] - 22, a[1]), (b[0] + 22, b[1]), VERDE, 3)
        for x, s in ((a[0] - 22, -1), (b[0] + 22, 1)):
            lz.rect(x - 3 + s * 3, a[1] - 13, x + 3 + s * 3, a[1] + 13, VERDE, VERDE)
    else:
        disco(lz, j["mano"])


def mancuerna(lz, p, frente=False):
    if frente:
        lz.linea((p[0], p[1] - 7), (p[0], p[1] + 7), VERDE, 3)
        lz.rect(p[0] - 4, p[1] - 11, p[0] + 4, p[1] - 6, VERDE, VERDE)
        lz.rect(p[0] - 4, p[1] + 6, p[0] + 4, p[1] + 11, VERDE, VERDE)
    else:
        lz.circulo(p, 6, VERDE)


@D
def mancuernas(lz, j):
    mancuerna(lz, j["mano2"], j["frente"])
    mancuerna(lz, j["mano"], j["frente"])


def cable(origen):
    def dibujar(lz, j):
        lz.linea(origen, j["mano"], VERDE, 1.6)
        lz.circulo(origen, 4, VERDE)
        lz.rect(
            origen[0] - 3,
            min(origen[1], 20) - 6,
            origen[0] + 3,
            max(origen[1], SUELO - 30) + 30,
            MUEBLE,
            MUEBLE_BORDE,
        )
        lz.circulo(j["mano"], 3.5, VERDE)

    return D(dibujar)


def cables_frente(y):
    def dibujar(lz, j):
        for m, x in ((j["mano"], ANCHO - 30), (j["mano2"], 30)):
            lz.rect(x - 3, 14, x + 3, SUELO, MUEBLE, MUEBLE_BORDE)
            lz.linea((x, y), m, VERDE, 1.6)
            lz.circulo(m, 3.5, VERDE)

    return D(dibujar)


def barra_fija(y, x0=90, x1=210):
    def dibujar(lz, j):
        lz.linea((x0, y), (x1, y), VERDE, 4)

    return dibujar


def jalon(y_polea):
    def dibujar(lz, j):
        a, b = j["mano2"], j["mano"]
        cx = (a[0] + b[0]) / 2
        lz.linea((cx, 10), (cx, a[1]), VERDE, 1.6)
        lz.linea((a[0] - 12, a[1]), (b[0] + 12, b[1]), VERDE, 4)

    return D(dibujar)


def banco(x0, x1, y, alto=None):
    def dibujar(lz, j):
        lz.rect(x0, y, x1, y + 8)
        for x in (x0 + 8, x1 - 12):
            lz.rect(x, y + 8, x + 4, alto or SUELO)

    return dibujar


def banco_inclinado(*_):
    """Respaldo bajo la espalda (sigue al tronco y pasa de la cabeza), asiento bajo el muslo y su pata.

    Se calcula de la postura: el tronco no se mueve en estos ejercicios, así que el banco tampoco.
    """

    def dibujar(lz, j):
        c, h = j["cadera"], j["hombro"]
        dx, dy = h[0] - c[0], h[1] - c[1]
        n = math.hypot(dx, dy)
        ux, uy = dx / n, dy / n
        px, py = (-uy, ux) if ux <= 0 else (uy, -ux)  # la normal que mira hacia abajo
        if py < 0:
            px, py = -px, -py
        a = (c[0] + px * 6 - ux * 4, c[1] + py * 6 - uy * 4)
        b = (h[0] + px * 6 + ux * 20, h[1] + py * 6 + uy * 20)
        lz.poligono([a, b, (b[0] + px * 8, b[1] + py * 8), (a[0] + px * 8, a[1] + py * 8)])
        k = j["rodilla"]
        x0, x1 = sorted((c[0], c[0] + (k[0] - c[0]) * 0.8))
        y = max(c[1], a[1]) + 6
        lz.rect(x0 - 6, y, x1 + 4, y + 7)
        lz.rect((x0 + x1) / 2 - 2, y + 7, (x0 + x1) / 2 + 2, SUELO)

    return dibujar


def asiento(x0, x1, y, respaldo=None):
    def dibujar(lz, j):
        lz.rect(x0, y, x1, y + 8)
        lz.rect((x0 + x1) / 2 - 2, y + 8, (x0 + x1) / 2 + 2, SUELO)
        if respaldo:
            rx, ry0 = respaldo
            lz.rect(rx - 4, ry0, rx + 4, y + 2)

    return dibujar


def almohadilla(punto, r=6):
    def dibujar(lz, j):
        lz.circulo(j[punto], r, MUEBLE, MUEBLE_BORDE, 1)

    return D(dibujar)


@D
def placa(lz, j):
    """La plataforma de la prensa, apoyada en los pies."""
    t, p = j["tobillo"], j["punta"]
    ang = math.atan2(p[1] - t[1], p[0] - t[0]) - math.pi / 2
    c = ((t[0] + p[0]) / 2 + 4, (t[1] + p[1]) / 2)
    dx, dy = math.cos(ang) * 22, math.sin(ang) * 22
    lz.linea((c[0] - dx, c[1] - dy), (c[0] + dx, c[1] + dy), VERDE, 5)


def paralelas(y):
    def dibujar(lz, j):
        lz.linea((90, y), (205, y), VERDE, 4)
        for x in (100, 195):
            lz.linea((x, y), (x, SUELO), MUEBLE_BORDE, 3)

    return dibujar


def suelo(lz, j):
    lz.linea((10, SUELO + 2), (ANCHO - 10, SUELO + 2), MUEBLE_BORDE, 2)


def mano_dibujo(cosa):
    return lambda lz, j: cosa(lz, j)


# ── los ejercicios ──────────────────────────────────────────────────────────

Pose = dict
Ejercicio = tuple[Pose, Pose, list[Callable]]

T = (150, SUELO - 5)  # tobillo de pie, en el centro
TF = (150, SUELO - 5)


def de_pie(**k) -> Pose:
    return {"tobillo": T, **k}


def frente(**k) -> Pose:
    return {"vista": "frente", "tobillo": TF, "muslo": 92, "pierna": 90, "pie": 0, "pie2": 180, **k}


def sentado_frente(**k) -> Pose:
    return {"vista": "frente", "cadera": (150, 150), "muslo": 80, "pierna": 92, "pie": 0, **k}


EJ: dict[str, Ejercicio] = {}

# Bíceps
_curl_a = de_pie(brazo=95, antebrazo=92)
_curl_b = de_pie(brazo=100, antebrazo=-70)
for slug in ("Barbell_Curl", "EZ-Bar_Curl", "Reverse_Barbell_Curl"):
    EJ[slug] = (_curl_a, _curl_b, [suelo, barra])
for slug in ("Dumbbell_Bicep_Curl", "Hammer_Curls"):
    EJ[slug] = (_curl_a, _curl_b, [suelo, mancuernas])
EJ["Alternate_Incline_Dumbbell_Curl"] = (
    {
        "cadera": (140, 140),
        "tronco": -125,
        "muslo": 0,
        "pierna": 90,
        "brazo": 92,
        "antebrazo": 92,
        "brazo2": 92,
        "antebrazo2": 92,
    },
    {
        "cadera": (140, 140),
        "tronco": -125,
        "muslo": 0,
        "pierna": 90,
        "brazo": 95,
        "antebrazo": -60,
        "brazo2": 92,
        "antebrazo2": 92,
    },
    [suelo, banco_inclinado((138, 146), (104, 96)), mancuernas],
)
EJ["Incline_Dumbbell_Curl"] = (
    {"cadera": (140, 140), "tronco": -125, "muslo": 0, "pierna": 90, "brazo": 92, "antebrazo": 92},
    {"cadera": (140, 140), "tronco": -125, "muslo": 0, "pierna": 90, "brazo": 95, "antebrazo": -60},
    [suelo, banco_inclinado((138, 146), (104, 96)), mancuernas],
)
EJ["Preacher_Curl"] = (
    {"cadera": (130, 140), "tronco": -80, "muslo": 0, "pierna": 90, "brazo": 40, "antebrazo": 40},
    {"cadera": (130, 140), "tronco": -80, "muslo": 0, "pierna": 90, "brazo": 40, "antebrazo": -80},
    [
        suelo,
        asiento(110, 150, 146),
        lambda lz, j: lz.poligono([(150, 96), (172, 120), (172, 128), (146, 104)]),
        lambda lz, j: lz.rect(158, 128, 162, SUELO),
        barra,
    ],
)
EJ["Standing_Biceps_Cable_Curl"] = (_curl_a, _curl_b, [suelo, cable((232, SUELO - 14))])

# Tríceps
EJ["Triceps_Pushdown"] = (
    de_pie(tronco=-84, brazo=96, antebrazo=-15),
    de_pie(tronco=-84, brazo=96, antebrazo=88),
    [suelo, cable((205, 24))],
)
EJ["Reverse_Grip_Triceps_Pushdown"] = EJ["Triceps_Pushdown"]
EJ["Standing_Dumbbell_Triceps_Extension"] = (
    de_pie(brazo=-95, antebrazo=125),
    de_pie(brazo=-95, antebrazo=270),
    [suelo, mancuerna_mano := D(lambda lz, j: mancuerna(lz, j["mano"]))],
)
_tumbado = {"cadera": (178, 138), "tronco": 180, "cuello": 180, "muslo": 40, "pierna": 95, "pie": 0}
EJ["EZ-Bar_Skullcrusher"] = (
    {**_tumbado, "brazo": -100, "antebrazo": 165},
    {**_tumbado, "brazo": -100, "antebrazo": 268},
    [suelo, banco(85, 205, 144), barra],
)
EJ["Lying_Triceps_Press"] = (
    {**_tumbado, "brazo": -100, "antebrazo": 165},
    {**_tumbado, "brazo": -100, "antebrazo": 268},
    [suelo, banco(85, 205, 144), mancuerna_mano],
)
EJ["Tricep_Dumbbell_Kickback"] = (
    de_pie(tronco=-25, muslo=60, pierna=110, brazo=170, antebrazo=90),
    de_pie(tronco=-25, muslo=60, pierna=110, brazo=170, antebrazo=168),
    [suelo, mancuerna_mano],
)
EJ["Dips_-_Triceps_Version"] = (
    {
        "cadera": (150, 104),
        "tronco": -86,
        "muslo": 100,
        "pierna": 150,
        "pie": 60,
        "brazo": 92,
        "antebrazo": 90,
    },
    {
        "cadera": (154, 126),
        "tronco": -76,
        "muslo": 100,
        "pierna": 150,
        "pie": 60,
        "brazo": 150,
        "antebrazo": 62,
    },
    [suelo, paralelas(110)],
)
EJ["Close-Grip_Barbell_Bench_Press"] = (
    {**_tumbado, "brazo": 95, "antebrazo": -88},
    {**_tumbado, "brazo": -92, "antebrazo": -90},
    [suelo, banco(85, 205, 144), barra],
)

# Pecho
EJ["Barbell_Bench_Press_-_Medium_Grip"] = (
    {**_tumbado, "brazo": 110, "antebrazo": -85},
    {**_tumbado, "brazo": -95, "antebrazo": -90},
    [suelo, banco(85, 205, 144), barra],
)
EJ["Smith_Machine_Bench_Press"] = (
    EJ["Barbell_Bench_Press_-_Medium_Grip"][0],
    EJ["Barbell_Bench_Press_-_Medium_Grip"][1],
    [suelo, lambda lz, j: lz.rect(108, 14, 113, SUELO), banco(85, 205, 144), barra],
)
EJ["Machine_Bench_Press"] = (
    {"cadera": (125, 148), "tronco": -92, "muslo": 0, "pierna": 92, "brazo": 120, "antebrazo": -5},
    {"cadera": (125, 148), "tronco": -92, "muslo": 0, "pierna": 92, "brazo": 5, "antebrazo": 0},
    [suelo, asiento(100, 150, 154, (102, 80)), D(lambda lz, j: lz.circulo(j["mano"], 5, VERDE))],
)
_inclinado = {"cadera": (172, 146), "tronco": 215, "cuello": 215, "muslo": 20, "pierna": 95}
EJ["Incline_Dumbbell_Press"] = (
    {**_inclinado, "brazo": 115, "antebrazo": -80},
    {**_inclinado, "brazo": -70, "antebrazo": -68},
    [suelo, banco_inclinado((172, 152), (118, 114)), mancuerna_mano],
)
EJ["Smith_Machine_Incline_Bench_Press"] = (
    EJ["Incline_Dumbbell_Press"][0],
    EJ["Incline_Dumbbell_Press"][1],
    [suelo, banco_inclinado((172, 152), (118, 114)), barra],
)
_declinado = {"cadera": (120, 128), "tronco": 165, "cuello": 165, "muslo": -10, "pierna": 60}
EJ["Decline_Dumbbell_Bench_Press"] = (
    {**_declinado, "brazo": 110, "antebrazo": -95},
    {**_declinado, "brazo": -105, "antebrazo": -100},
    [suelo, banco_inclinado((124, 134), (68, 150)), mancuerna_mano],
)
EJ["Incline_Dumbbell_Flyes"] = (
    {**_inclinado, "brazo": 100, "antebrazo": 105},
    {**_inclinado, "brazo": -78, "antebrazo": -72},
    [suelo, banco_inclinado((172, 152), (118, 114)), mancuerna_mano],
)
EJ["Butterfly"] = (
    sentado_frente(brazo=0, antebrazo=-88),
    sentado_frente(brazo=35, antebrazo=-135),
    [suelo, asiento(120, 180, 156, (150, 60))],
)
EJ["Cable_Crossover"] = (
    frente(brazo=-30, antebrazo=-20),
    frente(brazo=62, antebrazo=118),
    [suelo, cables_frente(26)],
)
_tabla = {"punta": (70, SUELO - 2), "pie": 80}
EJ["Pushups"] = (
    {
        **_tabla,
        "pierna": 160,
        "muslo": 160,
        "tronco": -20,
        "cuello": -20,
        "brazo": 90,
        "antebrazo": 90,
    },
    {
        **_tabla,
        "pierna": 172,
        "muslo": 172,
        "tronco": -8,
        "cuello": -8,
        "brazo": 150,
        "antebrazo": 35,
    },
    [suelo],
)

# Hombro
_press_a = {"brazo": 15, "antebrazo": -88}
_press_b = {"brazo": -72, "antebrazo": -86}
EJ["Seated_Dumbbell_Press"] = (
    sentado_frente(**_press_a),
    sentado_frente(**_press_b),
    [suelo, asiento(120, 180, 156, (150, 70)), mancuernas],
)
EJ["Arnold_Dumbbell_Press"] = (
    sentado_frente(brazo=80, antebrazo=-100),
    sentado_frente(**_press_b),
    [suelo, asiento(120, 180, 156, (150, 70)), mancuernas],
)
EJ["Standing_Military_Press"] = (frente(**_press_a), frente(**_press_b), [suelo, barra])
EJ["Smith_Machine_Overhead_Shoulder_Press"] = (
    sentado_frente(**_press_a),
    sentado_frente(**_press_b),
    [
        suelo,
        asiento(120, 180, 156),
        lambda lz, j: (lz.rect(84, 10, 89, SUELO), lz.rect(211, 10, 216, SUELO)),
        barra,
    ],
)
EJ["Side_Lateral_Raise"] = (
    frente(brazo=82, antebrazo=84),
    frente(brazo=-2, antebrazo=-4),
    [suelo, mancuernas],
)
EJ["Front_Plate_Raise"] = (
    de_pie(brazo=88, antebrazo=88),
    de_pie(brazo=-10, antebrazo=-12),
    [suelo, D(lambda lz, j: disco(lz, j["mano"], 15))],
)
EJ["Upright_Barbell_Row"] = (
    frente(brazo=100, antebrazo=96),
    frente(brazo=-18, antebrazo=125),
    [suelo, barra],
)
EJ["Reverse_Flyes"] = (
    de_pie(tronco=-20, muslo=70, pierna=105, brazo=95, antebrazo=95),
    de_pie(tronco=-20, muslo=70, pierna=105, brazo=185, antebrazo=185),
    [suelo, mancuerna_mano],
)
EJ["Face_Pull"] = (
    de_pie(brazo=-12, antebrazo=-12),
    de_pie(brazo=195, antebrazo=-40),
    [suelo, cable((235, 58))],
)

# Espalda
_jalon = {"cadera": (150, 148), "muslo": 2, "muslo2": 178, "pierna": 92, "pierna2": 88, "pie": 0}
EJ["Wide-Grip_Lat_Pulldown"] = (
    sentado_frente(brazo=-62, antebrazo=-75),
    sentado_frente(brazo=28, antebrazo=-70),
    [suelo, asiento(120, 180, 156), jalon(10)],
)
EJ["Full_Range-Of-Motion_Lat_Pulldown"] = EJ["Wide-Grip_Lat_Pulldown"]
EJ["V-Bar_Pulldown"] = (
    sentado_frente(brazo=-82, antebrazo=-88),
    sentado_frente(brazo=60, antebrazo=-95),
    [suelo, asiento(120, 180, 156), jalon(10)],
)
EJ["Pullups"] = (
    {
        "vista": "frente",
        "cadera": (150, 140),
        "muslo": 95,
        "pierna": 100,
        "pie": 30,
        "brazo": -66,
        "antebrazo": -78,
    },
    {
        "vista": "frente",
        "cadera": (150, 102),
        "muslo": 95,
        "pierna": 100,
        "pie": 30,
        "brazo": 32,
        "antebrazo": -62,
    },
    [lambda lz, j: lz.linea((70, 22), (230, 22), VERDE, 4)],
)
_remo = {"tronco": -22, "muslo": 70, "pierna": 108, "cuello": -22}
EJ["Bent_Over_Barbell_Row"] = (
    de_pie(**_remo, brazo=92, antebrazo=92),
    de_pie(**_remo, brazo=165, antebrazo=62),
    [suelo, barra],
)
EJ["Reverse_Grip_Bent-Over_Rows"] = EJ["Bent_Over_Barbell_Row"]
EJ["T-Bar_Row_with_Handle"] = (
    EJ["Bent_Over_Barbell_Row"][0],
    EJ["Bent_Over_Barbell_Row"][1],
    [
        suelo,
        D(
            lambda lz, j: (
                lz.linea((60, SUELO - 2), j["mano"], VERDE, 3),
                disco(lz, (j["mano"][0] + 14, j["mano"][1] - 3), 11),
            )
        ),
    ],
)
EJ["Bent_Over_Two-Dumbbell_Row"] = (
    de_pie(**_remo, brazo=92, antebrazo=92),
    de_pie(**_remo, brazo=165, antebrazo=62),
    [suelo, mancuernas],
)
EJ["One-Arm_Dumbbell_Row"] = (
    {
        "tobillo": (205, SUELO - 5),
        "muslo": 80,
        "pierna": 95,
        "tronco": 178,
        "cuello": 178,
        "brazo": 92,
        "antebrazo": 92,
        "brazo2": 90,
        "antebrazo2": 90,
        "muslo2": 80,
        "pierna2": 95,
    },
    {
        "tobillo": (205, SUELO - 5),
        "muslo": 80,
        "pierna": 95,
        "tronco": 178,
        "cuello": 178,
        "brazo": 20,
        "antebrazo": 115,
        "brazo2": 90,
        "antebrazo2": 90,
        "muslo2": 80,
        "pierna2": 95,
    },
    [suelo, banco(70, 150, 140), mancuerna_mano],
)
EJ["Seated_Cable_Rows"] = (
    {
        "cadera": (120, 178),
        "tronco": -80,
        "muslo": -15,
        "pierna": 20,
        "pie": -70,
        "brazo": 5,
        "antebrazo": 2,
    },
    {
        "cadera": (120, 178),
        "tronco": -95,
        "muslo": -15,
        "pierna": 20,
        "pie": -70,
        "brazo": 170,
        "antebrazo": 8,
    },
    [suelo, lambda lz, j: lz.rect(95, 184, 150, 190), cable((248, 150))],
)
EJ["Barbell_Deadlift"] = (
    de_pie(tronco=-30, muslo=35, pierna=106, brazo=90, antebrazo=90),
    de_pie(tronco=-90, muslo=90, pierna=90, brazo=90, antebrazo=90),
    [suelo, D(lambda lz, j: disco(lz, j["mano"], 15))],
)
EJ["Romanian_Deadlift"] = (
    de_pie(tronco=-90, muslo=90, pierna=90, brazo=90, antebrazo=90),
    de_pie(tronco=-12, muslo=105, pierna=88, brazo=88, antebrazo=88),
    [suelo, D(lambda lz, j: disco(lz, j["mano"], 15))],
)
EJ["Hyperextensions_Back_Extensions"] = (
    {
        "cadera": (140, 118),
        "tronco": 60,
        "cuello": 60,
        "muslo": 160,
        "pierna": 160,
        "pie": 70,
        "brazo": 225,
        "antebrazo": 75,
    },
    {
        "cadera": (140, 118),
        "tronco": -10,
        "cuello": -10,
        "muslo": 160,
        "pierna": 160,
        "pie": 70,
        "brazo": 155,
        "antebrazo": 5,
    },
    [
        suelo,
        lambda lz, j: (
            lz.poligono([(108, 130), (150, 112), (156, 124), (114, 142)]),
            lz.rect(126, 134, 130, SUELO),
            lz.circulo((86, 158), 6, MUEBLE, MUEBLE_BORDE, 1),
        ),
    ],
)

# Pierna
EJ["Barbell_Squat"] = (
    de_pie(tronco=-86, brazo=190, antebrazo=-75),
    de_pie(tronco=-52, muslo=12, pierna=112, brazo=200, antebrazo=-60),
    [suelo, D(lambda lz, j: disco(lz, j["hombro"], 14))],
)
_zancada_a = {
    "tobillo": (175, SUELO - 5),
    "muslo": 80,
    "pierna": 98,
    "muslo2": 110,
    "pierna2": 120,
    "pie2": 30,
}
_zancada_b = {
    "tobillo": (175, SUELO - 5),
    "muslo": 5,
    "pierna": 98,
    "muslo2": 100,
    "pierna2": 170,
    "pie2": 60,
}
EJ["Dumbbell_Lunges"] = (de_pie(**_zancada_a), de_pie(**_zancada_b), [suelo, mancuerna_mano])
EJ["Barbell_Walking_Lunge"] = (
    de_pie(**_zancada_a, brazo=190, antebrazo=-75),
    de_pie(**_zancada_b, brazo=190, antebrazo=-75),
    [suelo, D(lambda lz, j: disco(lz, j["hombro"], 14))],
)
EJ["Bodyweight_Walking_Lunge"] = (
    de_pie(**_zancada_a, brazo=100, antebrazo=60),
    de_pie(**_zancada_b, brazo=100, antebrazo=60),
    [suelo],
)
EJ["Leg_Press"] = (
    {
        "cadera": (110, 160),
        "tronco": 215,
        "cuello": 215,
        "muslo": -60,
        "pierna": 40,
        "pie": -50,
        "brazo": 60,
        "antebrazo": 20,
    },
    {
        "cadera": (110, 160),
        "tronco": 215,
        "cuello": 215,
        "muslo": -35,
        "pierna": -35,
        "pie": -125,
        "brazo": 60,
        "antebrazo": 20,
    },
    [suelo, banco_inclinado((112, 166), (60, 130)), placa],
)
EJ["Calf_Press"] = (
    {
        "cadera": (110, 160),
        "tronco": 215,
        "cuello": 215,
        "muslo": -35,
        "pierna": -35,
        "pie": -110,
        "brazo": 60,
        "antebrazo": 20,
    },
    {
        "cadera": (110, 160),
        "tronco": 215,
        "cuello": 215,
        "muslo": -35,
        "pierna": -35,
        "pie": -70,
        "brazo": 60,
        "antebrazo": 20,
    },
    [suelo, banco_inclinado((112, 166), (60, 130)), placa],
)
_sentado = {"cadera": (125, 140), "tronco": -95, "muslo": 0, "brazo": 95, "antebrazo": 40}
EJ["Leg_Extensions"] = (
    {**_sentado, "pierna": 95},
    {**_sentado, "pierna": 5},
    [suelo, asiento(100, 165, 146, (104, 84)), almohadilla("tobillo")],
)
EJ["Seated_Leg_Curl"] = (
    {**_sentado, "pierna": 5},
    {**_sentado, "pierna": 100},
    [suelo, asiento(100, 165, 146, (104, 84)), almohadilla("tobillo")],
)
EJ["Lying_Leg_Curls"] = (
    {
        "cadera": (160, 132),
        "tronco": 180,
        "cuello": 180,
        "muslo": 0,
        "pierna": 2,
        "pie": 90,
        "brazo": 135,
        "antebrazo": 180,
    },
    {
        "cadera": (160, 132),
        "tronco": 180,
        "cuello": 180,
        "muslo": 0,
        "pierna": -100,
        "pie": 0,
        "brazo": 135,
        "antebrazo": 180,
    },
    [suelo, banco(70, 200, 138), almohadilla("tobillo")],
)
EJ["Standing_Barbell_Calf_Raise"] = (
    {"punta": (160, SUELO - 3), "pie": 0, "brazo": 190, "antebrazo": -75},
    {"punta": (160, SUELO - 3), "pie": 42, "brazo": 190, "antebrazo": -75},
    [suelo, D(lambda lz, j: disco(lz, j["hombro"], 14))],
)
EJ["Seated_Calf_Raise"] = (
    {**_sentado, "cadera": (115, 140), "pierna": 92, "pie": 0, "brazo": 60, "antebrazo": 30},
    {**_sentado, "cadera": (115, 131), "pierna": 92, "pie": 35, "brazo": 60, "antebrazo": 30},
    [suelo, asiento(90, 150, 146), almohadilla("rodilla", 7)],
)
EJ["Barbell_Hip_Thrust"] = (
    {
        "cadera": (150, 172),
        "tronco": 215,
        "cuello": 215,
        "muslo": -40,
        "pierna": 92,
        "brazo": 70,
        "antebrazo": 10,
    },
    {
        "cadera": (152, 134),
        "tronco": 185,
        "cuello": 185,
        "muslo": -12,
        "pierna": 92,
        "brazo": 70,
        "antebrazo": 10,
    },
    [
        suelo,
        lambda lz, j: lz.rect(60, 122, 110, 134),
        lambda lz, j: lz.rect(80, 134, 84, SUELO),
        D(lambda lz, j: disco(lz, j["cadera"], 14)),
    ],
)

# Abdomen
_suelo_tumbado = {
    "cadera": (160, 184),
    "cuello": 180,
    "muslo": -55,
    "pierna": 60,
    "brazo": 200,
    "antebrazo": 10,
}
EJ["Crunches"] = (
    {**_suelo_tumbado, "tronco": 180, "cuello": 180},
    {**_suelo_tumbado, "tronco": 210, "cuello": 220, "brazo": 230, "antebrazo": 40},
    [suelo],
)
EJ["Oblique_Crunches"] = (
    {**_suelo_tumbado, "tronco": 180, "muslo": -20, "pierna": 40},
    {
        **_suelo_tumbado,
        "tronco": 205,
        "cuello": 215,
        "muslo": -20,
        "pierna": 40,
        "brazo": 225,
        "antebrazo": 40,
    },
    [suelo],
)
EJ["Cable_Crunch"] = (
    {
        "cadera": (150, 150),
        "tronco": -80,
        "muslo": 92,
        "pierna": 180,
        "pie": 180,
        "brazo": -60,
        "antebrazo": 100,
    },
    {
        "cadera": (150, 150),
        "tronco": 5,
        "cuello": 40,
        "muslo": 92,
        "pierna": 180,
        "pie": 180,
        "brazo": 20,
        "antebrazo": 110,
    },
    [suelo, cable((205, 20))],
)
EJ["Hanging_Leg_Raise"] = (
    {
        "cadera": (150, 140),
        "tronco": -90,
        "muslo": 92,
        "pierna": 92,
        "pie": 20,
        "brazo": -90,
        "antebrazo": -90,
    },
    {
        "cadera": (148, 140),
        "tronco": -96,
        "muslo": -2,
        "pierna": 0,
        "pie": -60,
        "brazo": -90,
        "antebrazo": -90,
    },
    [barra_fija(36, 110, 190)],
)
EJ["Plank"] = (
    {
        **_tabla,
        "pierna": 171,
        "muslo": 171,
        "tronco": -9,
        "cuello": -9,
        "brazo": 92,
        "antebrazo": -2,
    },
    {
        **_tabla,
        "pierna": 171,
        "muslo": 172,
        "tronco": -10,
        "cuello": -14,
        "brazo": 92,
        "antebrazo": -2,
    },
    [suelo],
)

# Cardio: un ciclo, no dos posturas (ver `ciclo`)
CICLOS = {"Bicycling_Stationary", "Air_Bike", "Elliptical_Trainer", "Jogging_Treadmill"}


def ciclo(slug: str, t: float) -> tuple[Pose, list[Callable]]:
    s = math.sin(2 * math.pi * t)
    c = math.cos(2 * math.pi * t)
    if slug in ("Bicycling_Stationary", "Air_Bike"):
        centro, r = (175, 168), 13
        pedal = (centro[0] + r * c, centro[1] + r * s)
        pedal2 = (centro[0] - r * c, centro[1] - r * s)
        cadera = (140, 118)
        pose = {"cadera": cadera, "tronco": -70, "cuello": -60, "brazo": 30, "antebrazo": -20}
        pose.update(_pierna_a(cadera, pedal, ""))
        pose.update(_pierna_a(cadera, pedal2, "2"))
        if slug == "Air_Bike":
            pose.update(
                {
                    "brazo": 20 + 25 * s,
                    "antebrazo": -30 + 25 * s,
                    "brazo2": 20 - 25 * s,
                    "antebrazo2": -30 - 25 * s,
                }
            )

        def bici(lz, j):
            lz.rect(128, 122, 150, 128)
            lz.linea((140, 128), (165, SUELO - 4), MUEBLE_BORDE, 4)
            lz.linea((165, SUELO - 4), (210, SUELO - 4), MUEBLE_BORDE, 4)
            lz.linea((175, 168), (200, 90), MUEBLE_BORDE, 4)
            lz.circulo(centro, r + 3, None, MUEBLE_BORDE, 2)
            lz.linea(pedal, pedal2, VERDE, 3)

        return pose, [suelo, bici]
    if slug == "Elliptical_Trainer":
        return (
            de_pie(
                tobillo=(140 + 10 * c, SUELO - 22 + 6 * s),
                muslo=90 - 18 * s,
                pierna=100 - 10 * s,
                muslo2=90 + 18 * s,
                pierna2=100 + 10 * s,
                brazo=20 + 20 * s,
                antebrazo=-40,
                brazo2=20 - 20 * s,
                antebrazo2=-40,
            ),
            [
                suelo,
                lambda lz, j: (
                    lz.rect(90, SUELO - 18, 220, SUELO - 12),
                    lz.linea((205, SUELO - 12), (205, 60), MUEBLE_BORDE, 4),
                ),
            ],
        )
    # cinta: zancada de carrera
    return (
        {
            "cadera": (150, 116 + 3 * abs(s)),
            "tronco": -82,
            "cuello": -80,
            "muslo": 90 - 32 * s,
            "pierna": 105 - 22 * s + 20 * max(0, -s),
            "muslo2": 90 + 32 * s,
            "pierna2": 105 + 22 * s + 20 * max(0, s),
            "brazo": 90 + 35 * s,
            "antebrazo": 0 + 35 * s,
            "brazo2": 90 - 35 * s,
            "antebrazo2": 0 - 35 * s,
        },
        [
            suelo,
            lambda lz, j: (
                lz.rect(70, SUELO - 10, 235, SUELO - 4),
                lz.linea((222, SUELO - 10), (232, 70), MUEBLE_BORDE, 4),
            ),
        ],
    )


def _pierna_a(cadera, pie, suf):
    """Ángulos de muslo y pierna para que el tobillo llegue a `pie` (rodilla hacia delante)."""
    dx, dy = pie[0] - cadera[0], pie[1] - cadera[1]
    d = min(math.hypot(dx, dy), MUSLO + PIERNA - 0.01)
    base = math.atan2(dy, dx)
    a = math.acos((MUSLO**2 + d**2 - PIERNA**2) / (2 * MUSLO * d))
    muslo = base - a
    rodilla = (cadera[0] + MUSLO * math.cos(muslo), cadera[1] + MUSLO * math.sin(muslo))
    pierna = math.atan2(pie[1] - rodilla[1], pie[0] - rodilla[0])
    return {
        f"muslo{suf}": math.degrees(muslo),
        f"pierna{suf}": math.degrees(pierna),
        f"pie{suf}": 0,
    }


# ── animar ──────────────────────────────────────────────────────────────────

PAUSA, MOVER, MS = 3, 14, 85


def _mezcla(a: Pose, b: Pose, u: float) -> Pose:
    e = (1 - math.cos(math.pi * u)) / 2
    out = {}
    for k in set(a) | set(b):
        va, vb = a.get(k, b.get(k)), b.get(k, a.get(k))
        if isinstance(va, tuple):
            out[k] = (va[0] + (vb[0] - va[0]) * e, va[1] + (vb[1] - va[1]) * e)
        elif isinstance(va, (int, float)):
            out[k] = va + (vb - va) * e
        else:
            out[k] = va
    return out


def fotograma(pose: Pose, material: list[Callable]) -> Image.Image:
    lz = Lienzo()
    j = articulaciones(pose)
    for m in material:
        if not getattr(m, "delante", False):
            m(lz, j)
    cuerpo(lz, j)
    for m in material:
        if getattr(m, "delante", False):
            m(lz, j)
    return lz.final()


def clip(slug: str) -> list[Image.Image]:
    if slug in CICLOS:
        n = 24
        return [fotograma(*ciclo(slug, i / n)) for i in range(n)]
    a, b, material = EJ[slug]
    cuadros = []
    for u in (
        [0.0] * PAUSA
        + [i / MOVER for i in range(1, MOVER)]
        + [1.0] * PAUSA
        + [1 - i / MOVER for i in range(1, MOVER)]
    ):
        cuadros.append(fotograma(_mezcla(a, b, u), material))
    return cuadros


def guardar(slug: str, destino: Path) -> Path:
    cuadros = clip(slug)
    ruta = destino / f"{slug}.webp"
    cuadros[0].save(
        ruta,
        save_all=True,
        append_images=cuadros[1:],
        duration=MS,
        loop=0,
        lossless=False,
        quality=82,
        method=6,
    )
    return ruta


def hoja(slugs: list[str], ruta: Path) -> None:
    """Una hoja con la postura A y la B de cada ejercicio, para revisarlos."""
    col = 4
    filas = (len(slugs) + col - 1) // col
    w, h = ANCHO // 2, ALTO // 2
    out = Image.new("RGB", (col * w * 2, filas * (h + 14)), (255, 255, 255))
    d = ImageDraw.Draw(out)
    for i, s in enumerate(slugs):
        cuadros = clip(s)
        a, b = cuadros[0], cuadros[len(cuadros) // 2]
        x, y = (i % col) * w * 2, (i // col) * (h + 14)
        out.paste(a.resize((w, h)), (x, y + 14))
        out.paste(b.resize((w, h)), (x + w, y + 14))
        d.text((x + 4, y + 1), s[:40], fill=(0, 0, 0))
    ruta.parent.mkdir(exist_ok=True)
    out.save(ruta)


def main(args: list[str]) -> None:
    from exercise_images import EXERCISE_IMAGE

    todos = sorted({s for s in EXERCISE_IMAGE.values() if s})
    faltan = [s for s in todos if s not in EJ and s not in CICLOS]
    if faltan:
        raise SystemExit(f"sin dibujo: {faltan}")
    slugs = args or todos
    destino = RAIZ / "assets" / "movimiento"
    for s in slugs:
        guardar(s, destino)
    hoja(slugs, RAIZ / "dist" / "dibujos.png")
    print(f"{len(slugs)} clips en {destino}; hoja en dist/dibujos.png")


if __name__ == "__main__":
    main(sys.argv[1:])
