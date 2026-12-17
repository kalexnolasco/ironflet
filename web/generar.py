"""La web del plan (gym.kalexnolasco.com), hecha con los mismos datos que la app.

Lee los planes de `planes.py` (a través de `data.py`), los nombres en español de `nombres_es.py`, la clave de técnica de `tecnica.py`, los
esquemas y descansos de `set_types.py` y los clips de `assets/movimiento/`, y escribe una web estática en
`web/_site/` (o la carpeta que se pase). Solo biblioteca estándar: lo que cambia en la app cambia aquí al regenerar.

    python3 web/generar.py [carpeta]
"""

from __future__ import annotations

import html
import json
import re
import shutil
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import nutricion  # noqa: E402
import secciones  # noqa: E402

import data  # noqa: E402, F401 - primero: data registra los planes (planes.py se importa a través de él)
import nombres_es  # noqa: E402
from exercises import exercise_key  # noqa: E402
from movimiento import ruta_clip  # noqa: E402
from planes import DIAS_SEMANA, PARA_QUIEN, PLANES  # noqa: E402
from progression import parse_scheme  # noqa: E402
from set_types import describir_descanso, describir_esquema  # noqa: E402
from tecnica import tecnica_de  # noqa: E402

DOMINIO = "gym.kalexnolasco.com"
RELEASES = "https://github.com/kalexnolasco/ironflet/releases"
REPO = "https://github.com/kalexnolasco/ironflet"
VERSION = (RAIZ / "VERSION").read_text(encoding="utf-8").strip()
FUENTES = ("Bricolage-500.ttf", "Bricolage-800.ttf", "MartianMono-400.ttf", "MartianMono-700.ttf")

e = html.escape


CLAVES = json.loads((Path(__file__).resolve().parent / "claves.json").read_text(encoding="utf-8"))


def clip(clave: str) -> str | None:
    """El fichero del dibujo en movimiento del ejercicio (`scripts/dibujar_ejercicios.py`), o None si no tiene."""
    ruta = ruta_clip(clave)
    return ruta.name if ruta else None


def pagina(titulo: str, descripcion: str, cuerpo: str, raiz: str, canonica: str) -> str:
    return f"""<!doctype html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(titulo)}</title>
<meta name="description" content="{e(descripcion)}">
<link rel="canonical" href="https://{DOMINIO}{canonica}">
<meta property="og:title" content="{e(titulo)}">
<meta property="og:description" content="{e(descripcion)}">
<meta name="theme-color" content="#f3f4f1">
<link rel="icon" href="{raiz}icon.png">
<link rel="stylesheet" href="{raiz}estilo.css">
</head>
<body>
<header class="barra">
  <a class="marca" href="{raiz}"><img src="{raiz}icon.png" alt="" width="32" height="32"><span>IronFlet</span></a>
  <nav><a href="{raiz}#planes">Planes</a><a href="{raiz}ejercicios/">Ejercicios</a><a href="{raiz}evolucion/">Mi evolución</a><a class="boton chico" href="{RELEASES}">Descargar</a></nav>
</header>
<main>
{cuerpo}
</main>
<footer>
  <p>IronFlet {e(VERSION)} · gratis, sin anuncios y sin cuenta: tus datos se quedan en tu móvil.</p>
  <p>Información para entrenar, no consejo médico. <a href="{REPO}">Código</a></p>
</footer>
</body>
</html>
"""


def fila(k: int, raw: str, fase) -> str:
    clave = exercise_key(raw)
    nombre = nombres_es.ejercicio(clave)
    esquema = parse_scheme(raw, fase.scheme)
    etiqueta = esquema.label() if esquema.is_known() else ""
    tec = tecnica_de(clave)
    ficha = CLAVES.get(clave)
    archivo = None if ficha else clip(clave)
    media = ""
    if ficha:
        media = f'<a class="clip mini" data-mini="{ficha}" href="../../ejercicios/{ficha}/" aria-label="Técnica de {e(nombre)}"></a>'
        nombre_html = f'<a href="../../ejercicios/{ficha}/">{e(nombre)}</a>'
    else:
        nombre_html = e(nombre)
        if archivo:
            media = f'<img class="clip" src="../../movimiento/{e(archivo)}" alt="{e(nombre)}, en movimiento" loading="lazy" width="120" height="84">'
    detalle = ""
    if tec:
        resumen, puntos = tec
        detalle = f'<p class="clave">{e(resumen)}</p>' + (
            "<ul>" + "".join(f"<li>{e(p)}</li>" for p in puntos) + "</ul>" if puntos else ""
        )
    return f"""<li class="ejercicio{"" if media else " sin-clip"}">
  {media}
  <div><div class="cab"><span class="num">{k:02d}</span><strong>{nombre_html}</strong><span class="esquema">{e(etiqueta)}</span></div>{detalle}</div>
</li>"""


#: Un plan que la última versión publicada de la app todavía no lleva. Quitar al publicar la siguiente.
AVISO_APP = {
    "if-super-saiyajin": "Fase a fase: series, descansos, días y la clave de cada ejercicio. Llegará a la app en la próxima versión."
}
#: De dónde sale la idea de un plan, cuando viene de otro.
ORIGEN = {
    "if-super-saiyajin": '<p class="nota">El reparto de los cinco días se inspira en <a href="https://www.boostcamp.app/users/F5McjQ-super-saiyan-ulppl">Super Saiyan: ULPPL</a>, de Roshen T. Los ejercicios, las series y las fases son nuestros.</p>'
}


def rutina_html(r) -> str:
    fases = []
    for f in r.phases:
        dias = r.days_for_phase(f.id)
        bloques = []
        for n, d in enumerate(dias, 1):
            filas = "".join(fila(k, x, f) for k, x in enumerate(d.exercises, 1))
            nombre = nombres_es.dia(d.name)
            numero = "" if re.match(r"D\d+\s*:", nombre) else f'<span class="num">Día {n}</span> '
            bloques.append(
                f'<details class="dia"{" open" if n == 1 else ""}><summary>{numero}{e(nombre)} <span class="cuenta">{len(d.exercises)} ejercicios</span></summary><ol>{filas}</ol></details>'
            )
        semanas = f"Semana {f.weeks}" if "-" not in f.weeks else f"Semanas {f.weeks}"
        fases.append(f"""<section class="fase" id="fase-{f.id}">
  <div class="fase-cab"><span class="chip">Fase {f.id}</span><span class="semanas">{e(semanas)}</span></div>
  <h2>{e(f.name)} <small>{e(f.subtitle)}</small></h2>
  <dl class="datos"><div><dt>Series</dt><dd>{e(describir_esquema(f.scheme))}</dd></div><div><dt>Descanso</dt><dd>{e(describir_descanso(f.rest))}</dd></div></dl>
  <p class="nota">{e(f.notes)}</p>
  {"".join(bloques)}
</section>""")
    rotacion = ""
    if r.week_rotation:
        cab = "".join(f"<th>{d}</th>" for d in ("Lun", "Mar", "Mié", "Jue", "Vie"))
        filas = "".join(
            f"<tr><th>Semana {i}</th>"
            + "".join(f"<td>{e(nombres_es.dia(x))}</td>" for x in sem)
            + "</tr>"
            for i, sem in enumerate(r.week_rotation, 1)
        )
        rotacion = f'<section class="rotacion"><h2>La semana en las fases de alta frecuencia</h2><p>Los días rotan: cada grupo muscular se entrena dos veces cada ocho o nueve días.</p><div class="tabla"><table><thead><tr><th></th>{cab}</tr></thead><tbody>{filas}</tbody></table></div></section>'
    indice = (
        "".join(
            f'<a href="#fase-{f.id}"><b>{f.id}</b><span>{e(f.name)}</span></a>' for f in r.phases
        )
        if len(r.phases) > 1
        else ""
    )
    comida = '<a href="#comida"><b>+</b><span>Comida</span></a>' if r.id in nutricion.GUIAS else ""
    return f"""<section class="hero pequeno">
  <p class="antetitulo">Plan IronFlet</p>
  <h1>{e(r.name)}</h1>
  <p class="entrada"><b>{e(r.description)}.</b> {e(PARA_QUIEN[r.id])}</p>
  <p>{e(AVISO_APP.get(r.id, "Lo mismo que la pestaña Plan de la app, fase a fase: series, descansos, días y la clave de cada ejercicio."))}</p>
  {ORIGEN.get(r.id, "")}
  {f'<nav class="fases">{indice}{comida}</nav>' if indice else ""}
</section>
{rotacion}
{"".join(fases)}
{nutricion.GUIAS.get(r.id, "")}
<script src="../../dibujos.js"></script><script>Dibujo.arranca()</script>"""


def _dias(r) -> int:
    return DIAS_SEMANA[r.id]


def _semanas_total(r) -> int:
    return max(int(f.weeks.rpartition("-")[2]) for f in r.phases)


def portada() -> str:
    filas = "".join(
        f'<tr><th><a href="planes/{r.id}/">{e(r.name)}</a></th><td>{_dias(r)}</td><td>{_semanas_total(r)}</td><td>{len(r.phases)}</td><td>{e(PARA_QUIEN[r.id])}</td></tr>'
        for r in PLANES
    )
    tarjetas = "".join(
        f'<a class="tarjeta" href="planes/{r.id}/"><span class="chip">{_dias(r)} días · {_semanas_total(r)} semanas</span><h3>{e(r.name)}</h3><p>{e(PARA_QUIEN[r.id])}</p><span class="ir">Ver el plan →</span></a>'
        for r in PLANES
    )
    return f"""<section class="hero con-3d">
  <div>
  <p class="antetitulo">Planes de gimnasio abiertos</p>
  <h1>Elige tu plan.<br><span class="verde">Apunta cada serie.</span></h1>
  <p class="entrada">Siete planes nuestros, uno para cada momento: empezar, ganar músculo, fuerza, perder grasa o
  entrenar con poco tiempo. Con sus tablas completas y gratis, y la app IronFlet para seguirlos en el gimnasio.</p>
  <p class="acciones"><a class="boton" href="#planes">Ver los planes</a><a class="boton claro" href="{RELEASES}">Descargar la app (Android)</a></p>
  </div>
  <figure class="escena">
    <picture>
      <source media="(prefers-reduced-motion: reduce)" srcset="sentadilla-3d-fija.webp">
      <img src="sentadilla-3d.webp" width="640" height="640" alt="Maniquí blanco haciendo una sentadilla con barra, con los cuádriceps marcados en amarillo">
    </picture>
    <figcaption>Sentadilla con barra · <mark>en amarillo, lo que trabaja</mark></figcaption>
  </figure>
</section>

<section id="planes">
  <h2>¿Cuál es el tuyo?</h2>
  <div class="tarjetas">{tarjetas}</div>
</section>

<section class="comparar">
  <h2>Los siete, de un vistazo</h2>
  <div class="tabla"><table><thead><tr><th>Plan</th><th>Días</th><th>Semanas</th><th>Fases</th><th>Para quién</th></tr></thead><tbody>{filas}</tbody></table></div>
</section>

<section class="app">
  <div>
    <h2>La app, para el gimnasio y nada más</h2>
    <ul class="puntos">
      <li><b>Hoy</b> sabe qué día del plan te toca y lo empiezas con un botón.</li>
      <li><b>Entreno</b>: un ejercicio cada vez, con la clave de la técnica. Peso × repeticiones y ✓: ya está guardado.</li>
      <li><b>Plan</b>: el plan entero, igual que en esta web.</li>
      <li><b>Historial</b>: tu récord, el 1RM estimado y la gráfica de cada ejercicio.</li>
    </ul>
    <p class="acciones"><a class="boton" href="{RELEASES}">Descargar el APK</a></p>
  </div>
</section>

<section class="dos">
  <a class="tarjeta" href="ejercicios/"><h2>Técnica de cada ejercicio</h2><p>Cómo ajustar la máquina, cómo colocarte, dónde parar y qué errores evitar. Por grupo y por músculo.</p><span class="ir">Ver los ejercicios →</span></a>
  <a class="tarjeta" href="evolucion/"><h2>Mi evolución</h2><p>Lo que entreno, con qué máquinas y cómo voy cambiando desde el primer día.</p><span class="ir">Ver mi registro →</span></a>
</section>

<section id="progresar" class="progresar">
  <h2>Cómo progresar en cualquier plan</h2>
  <div class="reglas">
    <div><h3>Deja reps en reserva</h3><p>Termina casi todas las series a una o tres repeticiones del fallo. El fallo,
    solo donde la fase lo pide.</p></div>
    <div><h3>Progresión doble</h3><p>Cuando hagas el techo de repeticiones en todas las series, sube el peso (2,5 kg
    en torso, 5 kg en pierna) y vuelve al suelo del rango. La app te propone el peso de la última vez.</p></div>
    <div><h3>Primera semana: tu base</h3><p>Busca pesos que te dejen dos o tres repeticiones de margen. No es semana
    de récords: es la que marca desde dónde subes.</p></div>
    <div><h3>Descansa de verdad</h3><p>Respeta los descansos y las semanas de descarga. Duerme: siete horas y media
    se notan más que cualquier suplemento.</p></div>
  </div>
</section>"""


def _semanas(texto: str) -> int:
    a, _, b = texto.partition("-")
    return int(b or a) - int(a) + 1


def generar(destino: Path) -> None:
    if destino.exists():
        shutil.rmtree(destino)
    (destino / "movimiento").mkdir(parents=True)
    (destino / "fuentes").mkdir()
    web = Path(__file__).resolve().parent
    for f in ("estilo.css", "sentadilla-3d.webp", "sentadilla-3d-fija.webp"):
        shutil.copy(web / f, destino / f)
    shutil.copy(RAIZ / "assets" / "icon.png", destino / "icon.png")
    for f in FUENTES:
        shutil.copy(RAIZ / "assets" / "fonts" / f, destino / "fuentes" / f)
    usados = {
        clip(exercise_key(x))
        for r in PLANES
        for f in r.phases
        for d in r.days_for_phase(f.id)
        for x in d.exercises
        if exercise_key(x) not in CLAVES
    } - {None}
    for archivo in sorted(usados):
        shutil.copy(RAIZ / "assets" / "movimiento" / archivo, destino / "movimiento" / archivo)
    (destino / "index.html").write_text(
        pagina(
            "IronFlet · planes de gimnasio",
            "Siete planes de gimnasio gratis, uno por perfil, con sus tablas completas, y la app para seguirlos.",
            portada(),
            "",
            "/",
        ),
        encoding="utf-8",
    )
    for r in PLANES:
        carpeta = destino / "planes" / r.id
        carpeta.mkdir(parents=True)
        (carpeta / "index.html").write_text(
            pagina(
                f"{r.name} · IronFlet",
                f"{r.name}: {r.description}. Series, descansos, días y técnica de cada ejercicio.",
                rutina_html(r),
                "../../",
                f"/planes/{r.id}/",
            ),
            encoding="utf-8",
        )
    fichas = secciones.escribir(destino, pagina)
    (destino / "CNAME").write_text(DOMINIO + "\n", encoding="utf-8")
    (destino / ".nojekyll").write_text("", encoding="utf-8")
    print(f"{destino}: {len(PLANES)} planes, {len(usados)} clips, {fichas} ejercicios")


if __name__ == "__main__":
    generar(Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent / "_site")
