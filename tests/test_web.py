"""La web que se publica: que se genera entera, que sus enlaces existen y que no cuenta lo que no debe."""

import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

import pytest
from PIL import Image

WEB = Path(__file__).resolve().parent.parent / "web"
sys.path.insert(0, str(WEB))

import foto_evolucion  # noqa: E402
import generar  # noqa: E402
import secciones  # noqa: E402


@pytest.fixture(scope="module")
def sitio(tmp_path_factory) -> Path:
    destino = tmp_path_factory.mktemp("web") / "sitio"
    generar.generar(destino)
    return destino


def _rotos(sitio: Path) -> list[str]:
    malos = []
    for p in sitio.rglob("*.html"):
        texto = p.read_text(encoding="utf-8")
        for enlace in re.findall(r'(?:href|src)="([^"#:]+)(?:#[^"]*)?"', texto):
            destino = (p.parent / enlace).resolve()
            if not (destino / "index.html" if destino.is_dir() else destino).exists():
                malos.append(f"{p.relative_to(sitio)} -> {enlace}")
    return malos


def test_los_enlaces_de_la_web_existen(sitio):
    assert _rotos(sitio) == []


def test_hay_una_pagina_por_ejercicio(sitio):
    ids = [
        x["id"]
        for x in json.loads((WEB / "ejercicios.json").read_text(encoding="utf-8"))["ejercicios"]
    ]
    assert len(ids) == len(set(ids)) == 74
    indice = (sitio / "ejercicios" / "index.html").read_text(encoding="utf-8")
    for i in ids:
        assert (sitio / "ejercicios" / i / "index.html").exists()
        assert f'href="{i}/"' in indice


def test_las_fichas_publicas_no_llevan_notas_internas():
    for x in json.loads((WEB / "ejercicios.json").read_text(encoding="utf-8"))["ejercicios"]:
        assert not {"dudas", "generador", "comprobar", "camara", "confianza_motivo"} & x.keys()
        assert not re.search(
            r"Alex|ficha antigua|vídeo|\bla app\b", json.dumps(x, ensure_ascii=False)
        ), x["id"]


def test_el_desaconsejado_avisa(sitio):
    assert "Ejercicio desaconsejado" in (sitio / "ejercicios/jalon_tras_nuca/index.html").read_text(
        encoding="utf-8"
    )


def test_solo_hay_video_de_ejercicios_aprobados(sitio):
    datos = json.loads((WEB / "ejercicios.json").read_text(encoding="utf-8"))["ejercicios"]
    aprobados = {x["id"] for x in datos if x["aprobado"]}
    con_video = {p.stem for p in (WEB / "videos").glob("*.mp4")}
    assert con_video and con_video <= aprobados
    for i in (x["id"] for x in datos):
        h = (sitio / "ejercicios" / i / "index.html").read_text(encoding="utf-8")
        assert ("<video" in h) == (i in con_video)
        if i in con_video:
            assert f'poster="../../videos/{i}.webp"' in h


def test_cada_ejercicio_tiene_su_dibujo(sitio):
    datos = json.loads((WEB / "ejercicios.json").read_text(encoding="utf-8"))["ejercicios"]
    ids = {x["id"] for x in datos}
    assert {p.stem for p in (WEB / "dibujos" / "ejercicios").glob("*.js")} == ids
    programa = (sitio / "dibujos.js").read_text(encoding="utf-8")
    for i in ids:
        assert re.search(rf"registra\(\s*['\"]{i}['\"]", programa), i
        h = (sitio / "ejercicios" / i / "index.html").read_text(encoding="utf-8")
        assert f'data-dibujo="{i}"' in h


@pytest.mark.skipif(not shutil.which("node"), reason="hace falta node")
def test_los_dibujos_pasan_su_comprobacion():
    r = subprocess.run(
        ["node", "prueba/comprueba.mjs"], cwd=WEB / "dibujos", capture_output=True, text=True
    )
    assert r.returncode == 0, r.stdout + r.stderr


def test_los_planes_llevan_a_la_ficha_de_cada_ejercicio(sitio):
    ids = {
        x["id"]
        for x in json.loads((WEB / "ejercicios.json").read_text(encoding="utf-8"))["ejercicios"]
    }
    assert set(generar.CLAVES.values()) <= ids
    for p in (sitio / "planes").glob("*/index.html"):
        h = p.read_text(encoding="utf-8")
        assert h.count('<li class="ejercicio') == h.count("data-mini=") > 0, p


def test_evolucion_con_datos(tmp_path):
    datos = {
        "entradas": [
            {
                "fecha": "2026-01-02",
                "titulo": "Primer <día>",
                "entreno": [
                    {
                        "ejercicio": "prensa",
                        "maquina": "Prensa 45°",
                        "series": [[12, 40], [10, 42.5]],
                    }
                ],
            },
            {
                "fecha": "2026-02-03",
                "peso": 80.5,
                "entreno": [
                    {"ejercicio": "prensa", "series": [[10, 50]]},
                    {"ejercicio": "plancha", "series": [["30 s", 0]]},
                ],
            },
        ]
    }
    secciones.escribir(tmp_path, generar.pagina, datos)
    h = (tmp_path / "evolucion" / "index.html").read_text(encoding="utf-8")
    assert h.index("3 feb 2026") < h.index("2 ene 2026")
    assert "12 × 40 kg · 10 × 42,5 kg" in h and "80,5 kg" in h and "Primer &lt;día&gt;" in h
    assert "<td>Prensa 45°</td><td>2</td><td>50 kg</td>" in h


def test_la_foto_sale_sin_metadatos(tmp_path):
    exif = Image.Exif()
    exif[0x010F] = "Movil"
    exif.get_ifd(0x8825)[1] = "N"
    Image.new("RGB", (3000, 2000), "green").save(tmp_path / "a.jpg", exif=exif)
    foto_evolucion.prepara(tmp_path / "a.jpg", tmp_path / "b.webp")
    with Image.open(tmp_path / "b.webp") as im:
        assert max(im.size) == 1080
        assert not im.getexif() and not {"exif", "xmp"} & im.info.keys()


def test_solo_super_saiyajin_lleva_guia_de_comida(sitio):
    con = [
        p.parent.name
        for p in (sitio / "planes").glob("*/index.html")
        if 'id="comida"' in p.read_text("utf-8")
    ]
    assert con == ["if-super-saiyajin"]
