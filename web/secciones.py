"""Dos secciones de la web: la técnica de los ejercicios y la evolución de Alex. Las llama `generar.py`.

- `ejercicios.json`: las fichas. Se escribe desde la carpeta de trabajo (`ironflet-3d`, «tecnica»), no a mano.
- `dibujos/`: los dibujos animados de la técnica (su `LEEME.md` explica el formato).
- `videos/<id>.mp4` y `.webp`: el vídeo de la técnica, solo de los ejercicios aprobados.
- `evolucion.json`: lo que entrena Alex. Las fotos van en `web/evolucion/` y se preparan con `foto_evolucion.py`.
"""

from __future__ import annotations

import html
import json
from datetime import date
from pathlib import Path

WEB = Path(__file__).resolve().parent
e = html.escape

CUERPO = {
    "pies": "Pies",
    "rodillas": "Rodillas",
    "cadera_y_espalda": "Cadera y espalda",
    "hombros_y_escapulas": "Hombros y escápulas",
    "codos_y_brazos": "Codos y brazos",
    "munecas_y_agarre": "Muñecas y agarre",
    "cabeza": "Cabeza",
}
DESACONSEJADOS = {"jalon_tras_nuca": ("jalon", "Jalón al pecho")}
MESES = ["ene", "feb", "mar", "abr", "may", "jun", "jul", "ago", "sep", "oct", "nov", "dic"]
AVISO = (
    "Fichas preparadas con ayuda de inteligencia artificial a partir de las fuentes que se citan. Ningún entrenador "
    "las ha revisado todavía. Los grados y los segundos son orientativos. No es consejo médico."
)


def _json(nombre: str) -> dict:
    return json.loads((WEB / nombre).read_text(encoding="utf-8"))


def _lista(cosas: list[str], etiqueta: str = "ul") -> str:
    return f"<{etiqueta}>" + "".join(f"<li>{e(x)}</li>" for x in cosas) + f"</{etiqueta}>"


def _enlace(x: dict) -> str:
    marca = ' <span class="no">desaconsejado</span>' if x["id"] in DESACONSEJADOS else ""
    return f'<li><a href="{x["id"]}/">{e(x["nombre"])}</a>{marca}</li>'


# --- ejercicios -------------------------------------------------------------------------------------------------


def indice_ejercicios(datos: dict) -> str:
    xs = datos["ejercicios"]
    grupos = list(dict.fromkeys(x["grupo"] for x in xs))
    por_grupo = "".join(
        f'<div class="grupo"><h3>{e(g)} <small>{sum(x["grupo"] == g for x in xs)}</small></h3>'
        f"<ul>{''.join(_enlace(x) for x in xs if x['grupo'] == g)}</ul></div>"
        for g in grupos
    )
    por_musculo = ""
    for zona, musculos in datos["zonas"].items():
        por_musculo += f'<h3 class="zona">{e(zona)}</h3>'
        for m in musculos:
            pri = [x for x in xs if m in x["vista"]["principal"]]
            ayu = [x for x in xs if m in x["vista"]["ayudan"]]
            dentro = ""
            if pri:
                dentro += (
                    f"<h4>Lo trabajan como principal</h4><ul>{''.join(map(_enlace, pri))}</ul>"
                )
            if ayu:
                dentro += f"<h4>Aquí ayuda</h4><ul>{''.join(map(_enlace, ayu))}</ul>"
            por_musculo += (
                f'<details class="dia"><summary>{e(m)} <span class="cuenta">{len(pri)} principal · {len(ayu)} ayuda</span>'
                f'</summary><div class="dentro">{dentro}</div></details>'
            )
    return f"""<section class="hero pequeno">
  <p class="antetitulo">Técnica</p>
  <h1>{len(xs)} ejercicios, paso a paso</h1>
  <p class="entrada">Cómo ajustar la máquina, cómo colocarte, dónde parar y qué errores evitar.</p>
  <p class="aviso">{e(AVISO)}</p>
</section>
<section id="grupo">
  <p class="saltos"><a class="boton chico claro" href="#grupo">Por grupo</a><a class="boton chico claro" href="#musculo">Por músculo</a></p>
  <h2>Por grupo muscular</h2>
  <div class="grupos">{por_grupo}</div>
</section>
<section id="musculo"><h2>Por músculo</h2>{por_musculo}</section>"""


def dibujo(x: dict) -> str:
    """El dibujo animado de la técnica (`web/dibujos/ejercicios/<id>.js`, con el motor de `web/dibujos/motor.js`)."""
    if not (WEB / "dibujos" / "ejercicios" / f"{x['id']}.js").exists():
        return ""
    return f"""<section class="dibujo" data-dibujo="{x["id"]}"><noscript><p>El dibujo animado necesita JavaScript. Debajo tienes la técnica escrita.</p></noscript></section>
<script src="../../dibujos.js"></script><script>Dibujo.arranca()</script>"""


def programa_dibujos() -> str:
    """Todo lo que necesita el navegador para dibujar, en un solo fichero: motor, ejercicios y qué músculos pinta."""
    partes = [(WEB / "dibujos" / "motor.js").read_text(encoding="utf-8")]
    partes += [
        p.read_text(encoding="utf-8") for p in sorted((WEB / "dibujos" / "ejercicios").glob("*.js"))
    ]
    musculos = {x["id"]: x["vista"] for x in _json("ejercicios.json")["ejercicios"]}
    return "\n".join(partes) + f"\nDibujo.MUSCULOS = {json.dumps(musculos, ensure_ascii=False)};\n"


def video(x: dict) -> str:
    """El vídeo de la técnica, si ya está hecho y aprobado: `web/videos/<id>.mp4` y su primera imagen en `.webp`."""
    if not (WEB / "videos" / f"{x['id']}.mp4").exists():
        return ""
    ruta = f"../../videos/{x['id']}"
    return f"""<figure class="video">
  <video src="{ruta}.mp4" poster="{ruta}.webp" width="720" height="720" autoplay loop muted playsinline controls aria-label="{e(x["nombre"])}: una repetición en bucle"></video>
  <figcaption>En <b class="rojo">rojo</b>, lo que más trabaja; en <b class="naranja">naranja</b>, lo que ayuda. Animación hecha con inteligencia artificial: si algo no coincide con el texto, manda el texto.</figcaption>
  <script>if (matchMedia("(prefers-reduced-motion: reduce)").matches) document.currentScript.parentNode.querySelector("video").autoplay = false;</script>
</figure>"""


def ficha(x: dict) -> str:
    m, r, a = x["musculos"], x["recorrido"], x["adaptar"]

    def mus(xs: list[dict]) -> str:
        return "".join(
            f"<li><b>{e(y['musculo'][0].upper() + y['musculo'][1:])}</b>: {e(y['donde'])}</li>"
            for y in xs
        )

    postura = "".join(
        f"<div><h3>{v}</h3>"
        + (
            f"<p>{e(x['inicio'][k])}</p>"
            if x["inicio"][k] == x["final"][k]
            else f"<p><b>Inicio:</b> {e(x['inicio'][k])}</p><p><b>Final:</b> {e(x['final'][k])}</p>"
        )
        + "</div>"
        for k, v in CUERPO.items()
    )
    errores = "".join(
        f"<div><h3>{e(y['fallo'])}</h3><p><b>Qué puede pasar:</b> {e(y['riesgo'])}</p>"
        f"<p><b>Cómo se corrige:</b> {e(y['correccion'])}</p></div>"
        for y in x["errores"]
    )
    adaptar = "".join(
        f"<div><h3>{t}</h3>{_lista(a[k])}</div>"
        for k, t in (
            ("mas_facil", "Más fácil"),
            ("mas_dificil", "Más difícil"),
            ("sin_esta_maquina", "Si no tienes esto"),
        )
        if a.get(k)
    )
    alerta = ""
    if x["id"] in DESACONSEJADOS:
        otro, nombre = DESACONSEJADOS[x["id"]]
        alerta = (
            f'<p class="aviso fuerte"><b>Ejercicio desaconsejado.</b> Está aquí para explicar por qué. '
            f'Haz en su lugar <a href="../{otro}/">{e(nombre)}</a>.</p>'
        )
    fuentes = "".join(
        f'<li><a href="{e(u["url"])}" rel="noopener">{e(u["url"].split("/")[2].removeprefix("www."))}</a>: {e(u["apoya"])}</li>'
        for u in x["fuentes"]
    )
    return f"""<section class="hero pequeno">
  <p class="antetitulo"><a href="../">Ejercicios</a> · {e(x["grupo"])}</p>
  <h1>{e(x["nombre"])}</h1>
  <p class="entrada">{e(x["resumen"])}</p>
  {alerta}
</section>
{dibujo(x)}
{video(x)}
<section class="bloque"><h2>Qué trabaja</h2><ul><li>Principal:<ul>{mus(m["principal"])}</ul></li>{f"<li>Ayudan:<ul>{mus(m['ayudan'])}</ul></li>" if m["ayudan"] else ""}</ul></section>
<section class="bloque"><h2>Antes de empezar</h2><p>{e(x["equipo"])}</p>{_lista(x["montaje"])}</section>
<section class="bloque"><h2>Paso a paso</h2>{_lista(x["pasos"], "ol")}
  <dl class="datos"><div><dt>Ritmo</dt><dd>{e(x["ritmo"])}</dd></div><div><dt>Respiración</dt><dd>{e(x["respiracion"])}</dd></div></dl></section>
<section class="bloque"><h2>Seguridad</h2>{_lista(x["seguridad"])}</section>
<section><h2>Errores que evitar</h2><div class="reglas">{errores}</div></section>
<section><h2>La postura, parte por parte</h2><div class="reglas">{postura}</div></section>
<section class="bloque"><h2>El recorrido</h2><ul><li><b>Camino:</b> {e(r["trayectoria"])}</li><li><b>Ángulos:</b> {e(r["angulos"])}</li><li><b>Dónde parar:</b> {e(r["tope"])}</li></ul>
  <h3>Qué no se mueve</h3>{_lista(x["no_se_mueve"])}</section>
<section><h2>Adáptalo</h2><div class="reglas">{adaptar}</div></section>
<section class="bloque"><h2>Fuentes</h2><ul>{fuentes}</ul><p class="aviso">{e(AVISO)}</p></section>"""


# --- evolución --------------------------------------------------------------------------------------------------


def _fecha(texto: str) -> str:
    d = date.fromisoformat(texto)
    return f"{d.day} {MESES[d.month - 1]} {d.year}"


def _kg(n: float) -> str:
    return f"{n:g}".replace(".", ",") + " kg"


def evolucion(datos: dict, nombres: dict[str, str]) -> str:
    """Entradas: {"fecha", "titulo"?, "peso"?, "nota"?, "fotos"?: [{"archivo", "texto"}],
    "entreno"?: [{"ejercicio": id de ficha, "maquina"?, "series": [[reps, kg], …]}]}."""
    entradas = sorted(datos["entradas"], key=lambda x: x["fecha"], reverse=True)
    cab = """<section class="hero pequeno">
  <p class="antetitulo">Mi evolución</p>
  <h1>Desde el primer día</h1>
  <p class="entrada">Aquí apunto lo que entreno, con qué máquinas y cómo voy cambiando, con fotos desde el nivel en el que empiezo.</p>
</section>"""
    if not entradas:
        return (
            cab
            + '<section class="bloque"><h2>Todavía no hay nada apuntado</h2><p>Lo primero será la foto de salida y el primer '
            'entreno. Mientras, puedes ver <a href="../ejercicios/">la técnica de los ejercicios</a>.</p></section>'
        )
    foto = lambda f: (  # noqa: E731
        f'<figure><img src="{e(f["archivo"])}" alt="{e(f["texto"])}" loading="lazy"><figcaption>{e(f["texto"])}</figcaption></figure>'
    )
    con_foto = [x for x in entradas if x.get("fotos")]
    comparar = ""
    if len(con_foto) > 1:
        comparar = (
            '<section><h2>El primer día y ahora</h2><div class="fotos">'
            + "".join(
                foto({"archivo": x["fotos"][0]["archivo"], "texto": _fecha(x["fecha"])})
                for x in (con_foto[-1], con_foto[0])
            )
            + "</div></section>"
        )
    uso: dict[str, dict] = {}
    for x in entradas:
        for t in x.get("entreno", []):
            u = uso.setdefault(t["ejercicio"], {"dias": set(), "maquinas": [], "kg": 0})
            u["dias"].add(x["fecha"])
            u["kg"] = max([u["kg"], *(kg for _, kg in t["series"])])
            if t.get("maquina") and t["maquina"] not in u["maquinas"]:
                u["maquinas"].append(t["maquina"])
    maquinas = ""
    if uso:
        filas = "".join(
            f'<tr><th><a href="../ejercicios/{k}/">{e(nombres[k])}</a></th><td>{e(", ".join(u["maquinas"]) or "—")}</td>'
            f"<td>{len(u['dias'])}</td><td>{_kg(u['kg']) if u['kg'] else '—'}</td></tr>"
            for k, u in sorted(uso.items(), key=lambda y: -len(y[1]["dias"]))
        )
        maquinas = (
            '<section class="comparar"><h2>Con qué entreno</h2><div class="tabla"><table><thead><tr><th>Ejercicio</th><th>Máquina</th>'
            f"<th>Días</th><th>Más peso</th></tr></thead><tbody>{filas}</tbody></table></div></section>"
        )
    diario = ""
    for x in entradas:
        entreno = "".join(
            f'<li><a href="../ejercicios/{t["ejercicio"]}/">{e(nombres[t["ejercicio"]])}</a>: '
            + " · ".join(f"{reps} × {_kg(kg)}" if kg else f"{reps}" for reps, kg in t["series"])
            + "</li>"
            for t in x.get("entreno", [])
        )
        diario += (
            f'<article class="bloque"><p class="fase-cab"><span class="chip">{_fecha(x["fecha"])}</span>'
            + (f'<span class="semanas">Peso: {_kg(x["peso"])}</span>' if x.get("peso") else "")
            + "</p>"
            + (f"<h3>{e(x['titulo'])}</h3>" if x.get("titulo") else "")
            + (f"<p>{e(x['nota'])}</p>" if x.get("nota") else "")
            + (f"<ul>{entreno}</ul>" if entreno else "")
            + (
                f'<div class="fotos">{"".join(map(foto, x["fotos"]))}</div>'
                if x.get("fotos")
                else ""
            )
            + "</article>"
        )
    return cab + comparar + maquinas + f"<section><h2>Día a día</h2>{diario}</section>"


# --- escribir ---------------------------------------------------------------------------------------------------


def escribir(destino: Path, pagina, datos_evolucion: dict | None = None) -> int:
    """Escribe `ejercicios/` y `evolucion/`. `pagina` es la plantilla de `generar.py`. Devuelve cuántas fichas hay."""

    def guarda(ruta: str, titulo: str, descripcion: str, cuerpo: str) -> None:
        carpeta = destino / ruta
        carpeta.mkdir(parents=True, exist_ok=True)
        raiz = "../" * len(Path(ruta).parts)
        (carpeta / "index.html").write_text(
            pagina(titulo, descripcion, cuerpo, raiz, f"/{ruta}/"), encoding="utf-8"
        )

    datos = _json("ejercicios.json")
    xs = datos["ejercicios"]
    guarda(
        "ejercicios",
        "Técnica de los ejercicios · IronFlet",
        f"{len(xs)} ejercicios de gimnasio paso a paso, por grupo y por músculo: montaje, postura, errores y seguridad.",
        indice_ejercicios(datos),
    )
    for x in xs:
        guarda(
            f"ejercicios/{x['id']}", f"{x['nombre']}: técnica · IronFlet", x["resumen"], ficha(x)
        )
    (destino / "dibujos.js").write_text(programa_dibujos(), encoding="utf-8")
    (destino / "videos").mkdir(exist_ok=True)
    for f in (WEB / "videos").iterdir():
        (destino / "videos" / f.name).write_bytes(f.read_bytes())
    evo = datos_evolucion if datos_evolucion is not None else _json("evolucion.json")
    guarda(
        "evolucion",
        "Mi evolución · IronFlet",
        "Lo que entreno, con qué máquinas y cómo voy cambiando.",
        evolucion(evo, {x["id"]: x["nombre"] for x in xs}),
    )
    for entrada in evo["entradas"]:
        for f in entrada.get("fotos", []):
            (destino / "evolucion" / f["archivo"]).write_bytes(
                (WEB / "evolucion" / f["archivo"]).read_bytes()
            )
    return len(xs)
