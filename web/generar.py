"""La web del plan (gym.kalexnolasco.com), hecha con los mismos datos que la app.

Lee las rutinas de `data.py`, los nombres en español de `nombres_es.py`, la clave de técnica de `tecnica.py`, los
esquemas y descansos de `set_types.py` y los clips de `assets/movimiento/`, y escribe una web estática en
`web/_site/` (o la carpeta que se pase). Solo biblioteca estándar: lo que cambia en la app cambia aquí al regenerar.

    python3 web/generar.py [carpeta]
"""

from __future__ import annotations

import html
import re
import shutil
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))

import data  # noqa: E402
import nombres_es  # noqa: E402
from exercise_images import EXERCISE_IMAGE  # noqa: E402
from exercises import exercise_key  # noqa: E402
from progression import parse_scheme  # noqa: E402
from set_types import describir_descanso, describir_esquema  # noqa: E402
from tecnica import tecnica_de  # noqa: E402

DOMINIO = "gym.kalexnolasco.com"
RELEASES = "https://github.com/kalexnolasco/ironflet/releases"
REPO = "https://github.com/kalexnolasco/ironflet"
VERSION = (RAIZ / "VERSION").read_text(encoding="utf-8").strip()
FUENTES = ("Bricolage-500.ttf", "Bricolage-800.ttf", "MartianMono-400.ttf", "MartianMono-700.ttf")

e = html.escape


def clip(clave: str) -> str | None:
    """El nombre del WebP animado del ejercicio, si la app lo lleva."""
    slug = EXERCISE_IMAGE.get(clave)
    return (
        f"{slug}.webp"
        if slug and (RAIZ / "assets" / "movimiento" / f"{slug}.webp").is_file()
        else None
    )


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
  <nav><a href="{raiz}#rutinas">Rutinas</a><a href="{raiz}#progresar">Cómo progresar</a><a class="boton chico" href="{RELEASES}">Descargar</a></nav>
</header>
<main>
{cuerpo}
</main>
<footer>
  <p>IronFlet {e(VERSION)} · gratis, sin anuncios y sin cuenta: tus datos se quedan en tu móvil.</p>
  <p>La rutina de 24 semanas sigue la de <a href="https://www.cambiatufisico.com/">CambiaTuFísico</a>; las otras son
  programas publicados y conocidos. Animaciones hechas con fotos de
  <a href="https://github.com/yuhonas/free-exercise-db">Free Exercise DB</a> (dominio público).</p>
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
    archivo = clip(clave)
    media = (
        f'<img class="clip" src="../../movimiento/{e(archivo)}" alt="{e(nombre)}, en movimiento" loading="lazy" width="96" height="96">'
        if archivo
        else '<span class="clip vacio" aria-hidden="true"></span>'
    )
    detalle = ""
    if tec:
        resumen, puntos = tec
        detalle = f'<p class="clave">{e(resumen)}</p>' + (
            "<ul>" + "".join(f"<li>{e(p)}</li>" for p in puntos) + "</ul>" if puntos else ""
        )
    return f"""<li class="ejercicio">
  {media}
  <div><div class="cab"><span class="num">{k:02d}</span><strong>{e(nombre)}</strong><span class="esquema">{e(etiqueta)}</span></div>{detalle}</div>
</li>"""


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
    return f"""<section class="hero pequeno">
  <p class="antetitulo">Rutina</p>
  <h1>{e(r.name)}</h1>
  <p class="entrada">{e(r.description)}. Lo mismo que ves en la pestaña Plan de la app, fase a fase: series, descansos,
  días y la clave de cada ejercicio.</p>
  {f'<nav class="fases">{indice}</nav>' if indice else ""}
</section>
{rotacion}
{"".join(fases)}"""


def portada() -> str:
    principal = data.ROUTINES[0]
    linea = "".join(
        f'<li style="--peso:{_semanas(f.weeks)}"><a href="rutinas/{principal.id}/#fase-{f.id}"><b>{f.id}</b><span class="nombre">{e(f.name)}</span><span class="sem">sem. {e(f.weeks)}</span></a></li>'
        for f in principal.phases
    )
    tarjetas = "".join(
        f'<a class="tarjeta" href="rutinas/{r.id}/"><h3>{e(r.name)}</h3><p>{e(r.description)}</p><span class="ir">Ver la rutina →</span></a>'
        for r in data.ROUTINES[1:]
    )
    return f"""<section class="hero">
  <p class="antetitulo">Nuestro plan de gimnasio</p>
  <h1>Entrena con un plan.<br><span class="verde">Apunta cada serie.</span></h1>
  <p class="entrada">Una rutina de 24 semanas en siete fases, y la app IronFlet para seguirla en el gimnasio: te dice
  qué toca hoy, te enseña el ejercicio en movimiento y guarda cada serie al marcarla.</p>
  <p class="acciones"><a class="boton" href="rutinas/{principal.id}/">Ver el plan de 24 semanas</a><a class="boton claro" href="{RELEASES}">Descargar la app (Android)</a></p>
</section>

<section class="plan">
  <h2>{e(principal.name)}: 24 semanas, 7 fases</h2>
  <p>Empieza acondicionando, sube a fuerza, descarga en la semana 10, pasa al volumen de la rutina Weider, aprieta con
  series descendentes y termina con bi-series y superseries. Cada fase cambia el estímulo para que el cuerpo no se
  acomode.</p>
  <ol class="linea">{linea}</ol>
</section>

<section class="app">
  <div>
    <h2>La app, para el gimnasio y nada más</h2>
    <ul class="puntos">
      <li><b>Hoy</b> sabe qué día de la rutina te toca y lo empiezas con un botón.</li>
      <li><b>Entreno</b>: un ejercicio cada vez, con su clip y la clave de la técnica. Peso × repeticiones y ✓: ya está guardado.</li>
      <li><b>Plan</b>: la rutina entera, igual que en esta web.</li>
      <li><b>Historial</b>: tu récord, el 1RM estimado y la gráfica de cada ejercicio.</li>
    </ul>
    <p class="acciones"><a class="boton" href="{RELEASES}">Descargar el APK</a></p>
  </div>
</section>

<section id="rutinas">
  <h2>Otras rutinas de la app</h2>
  <p>Programas publicados y con años de uso detrás, con sus series y repeticiones originales. Se eligen en Ajustes.</p>
  <div class="tarjetas">{tarjetas}</div>
</section>

<section id="progresar" class="progresar">
  <h2>Cómo progresar</h2>
  <div class="reglas">
    <div><h3>Deja reps en reserva</h3><p>Termina casi todas las series a una o tres repeticiones del fallo. El fallo,
    solo donde la fase lo pide.</p></div>
    <div><h3>Progresión doble</h3><p>Cuando hagas el techo de repeticiones en todas las series, sube el peso (2,5 kg
    en torso, 5 kg en pierna) y vuelve al suelo del rango. La app te propone el peso de la última vez.</p></div>
    <div><h3>Primera semana: tu base</h3><p>Busca pesos que te dejen dos o tres repeticiones de margen. No es semana
    de récords: es la que marca desde dónde subes.</p></div>
    <div><h3>Descansa de verdad</h3><p>Respeta los descansos de cada fase y la semana de descarga. Duerme: siete
    horas y media se notan más que cualquier suplemento.</p></div>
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
    shutil.copy(web / "estilo.css", destino / "estilo.css")
    shutil.copy(RAIZ / "assets" / "icon.png", destino / "icon.png")
    for f in FUENTES:
        shutil.copy(RAIZ / "assets" / "fonts" / f, destino / "fuentes" / f)
    usados = {
        clip(exercise_key(x))
        for r in data.ROUTINES
        for f in r.phases
        for d in r.days_for_phase(f.id)
        for x in d.exercises
    } - {None}
    for archivo in sorted(usados):
        shutil.copy(RAIZ / "assets" / "movimiento" / archivo, destino / "movimiento" / archivo)
    (destino / "index.html").write_text(
        pagina(
            "IronFlet · nuestro plan de gimnasio",
            "Rutina de 24 semanas en 7 fases y la app gratis para seguirla en el gimnasio.",
            portada(),
            "",
            "/",
        ),
        encoding="utf-8",
    )
    for r in data.ROUTINES:
        carpeta = destino / "rutinas" / r.id
        carpeta.mkdir(parents=True)
        (carpeta / "index.html").write_text(
            pagina(
                f"{r.name} · IronFlet",
                f"{r.name}: {r.description}. Series, descansos, días y técnica de cada ejercicio.",
                rutina_html(r),
                "../../",
                f"/rutinas/{r.id}/",
            ),
            encoding="utf-8",
        )
    (destino / "CNAME").write_text(DOMINIO + "\n", encoding="utf-8")
    (destino / ".nojekyll").write_text("", encoding="utf-8")
    print(f"{destino}: {len(data.ROUTINES)} rutinas, {len(usados)} clips")


if __name__ == "__main__":
    generar(Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent / "_site")
