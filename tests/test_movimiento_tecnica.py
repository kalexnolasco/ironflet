"""El ejercicio en movimiento, la técnica en español y los vídeos de TikTok.

Tres piezas que se ven en la ficha del ejercicio y en el día del Plan, y que fallan en silencio si se rompen: un
clip que no llega a la APK se ve como «no tiene vídeo», una clave de técnica con un slug mal escrito no pinta nada,
y un enlace a TikTok de un día que no existe nunca aparece. Por eso se comprueban contra los datos reales.
"""

from __future__ import annotations

from pathlib import Path
from unittest.mock import MagicMock

import flet as ft
import pytest
import tomllib

import movimiento
import nombres_es
from data import ROUTINES
from exercise_details import EXERCISE_DETAILS
from exercise_images import EXERCISE_IMAGE
from exercises import exercise_key
from planes import PLANES
from tecnica import POR_NOMBRE, TECNICA, tecnica_de
from theme import PAPEL, set_palette
from videos_tiktok import TIKTOK_URL, VIDEOS, video_de
from views.exercise_dialog import build_exercise_detail

RAIZ = Path(__file__).resolve().parent.parent
DIBUJOS = sorted(movimiento.DIBUJOS.glob("*.webp"))
MUNECOS = sorted(movimiento.DIR.glob("*.webp"))
CLIPS = DIBUJOS + MUNECOS


@pytest.fixture(autouse=True)
def light_palette():
    set_palette(PAPEL)
    yield
    set_palette(PAPEL)


def textos(node, seen=None):
    """Todos los textos de un árbol de controles."""
    seen = seen if seen is not None else set()
    if node is None or id(node) in seen:
        return
    seen.add(id(node))
    if isinstance(node, (list, tuple)):
        for item in node:
            yield from textos(item, seen)
        return
    valor = getattr(node, "value", None)
    if isinstance(valor, str):
        yield valor
    for attr in ("content", "controls", "actions", "title"):
        yield from textos(getattr(node, attr, None), seen)


# --- clips ---------------------------------------------------------------------------------------------------------


def test_cada_dibujo_de_la_web_tiene_sus_vistas_en_la_app():
    """Un dibujo nuevo en `web/dibujos/` sin pasar por `scripts/dibujos_app.py` no llegaría al teléfono."""
    fichas = {p.stem for p in (RAIZ / "web" / "dibujos" / "ejercicios").glob("*.js")}
    assert set(movimiento.CLAVES.values()) <= fichas
    assert {c.name for c in DIBUJOS} == {f"{f}-{n}.webp" for f in fichas for n in (1, 2)}


def test_los_planes_usan_el_dibujo_y_no_el_muneco():
    sin = {
        k
        for r in PLANES
        for f in r.phases
        for d in r.days_for_phase(f.id)
        for ej in d.exercises
        if len(movimiento.vistas_de(k := exercise_key(ej))) != 2
    }
    assert not sin, f"ejercicios de los planes sin dibujo: {sorted(sin)}"


def test_el_muneco_de_lineas_solo_esta_donde_falta_el_dibujo():
    faltan = {s for k, s in EXERCISE_IMAGE.items() if not movimiento.ficha_de(k)}
    assert {c.stem for c in MUNECOS} == faltan


def test_cada_ejercicio_ensena_su_dibujo_y_no_otro_parecido():
    assert movimiento.ficha_de("Machine Row") == "remo_maquina"
    assert movimiento.ficha_de("Cable Lateral Raises") == "elevaciones_laterales_en_polea"
    assert (
        movimiento.ficha_de("Dips") == "fondos_en_paralelas"
    )  # comparte slug con «Parallel Bar Dips»
    assert movimiento.ficha_de("Smith Military Press") is None


def test_los_clips_son_webp_animados():
    for c in CLIPS:
        cabeza = c.read_bytes()[:64]
        assert cabeza[:4] == b"RIFF" and cabeza[8:12] == b"WEBP", c.name
        assert b"ANIM" in c.read_bytes()[:256], f"{c.name} no está animado"


def test_los_clips_caben_en_la_apk():
    total = sum(c.stat().st_size for c in CLIPS)
    assert total < 12 * 1024 * 1024, f"{total / 1e6:.1f} MB: la APK crece demasiado"


def test_los_clips_viajan_en_la_apk():
    """Las carpetas de clips no pueden estar en `app.exclude`: el teléfono no tendría ninguno."""
    conf = tomllib.loads((RAIZ / "pyproject.toml").read_text())
    excluidos = conf["tool"]["flet"]["app"]["exclude"]
    assert not any(
        e == "assets" or e.startswith(("assets/movimiento", "assets/dibujos")) for e in excluidos
    )


def test_clip_props_da_base64_y_nada_si_no_hay_clip():
    props = movimiento.clip_props("Smith Bench Press")
    assert set(props) == {"src_base64"} and len(props["src_base64"]) > 1000
    assert movimiento.clip_props("Bi-set: Incline DB Press + Flat Machine Press") == {}
    assert movimiento.clip_props("") == {}


def test_cada_ejercicio_con_foto_de_las_rutinas_incluidas_tiene_clip():
    sin_clip = set()
    for r in ROUTINES:
        for f in r.phases:
            for d in r.days_for_phase(f.id):
                for ej in d.exercises:
                    k = exercise_key(ej)
                    if EXERCISE_IMAGE.get(k) and movimiento.ruta_clip(k) is None:
                        sin_clip.add(k)
    assert not sin_clip, f"ejercicios de las rutinas sin clip: {sorted(sin_clip)}"


# --- técnica -------------------------------------------------------------------------------------------------------


def test_la_tecnica_usa_slugs_del_catalogo():
    sueltos = [s for s in TECNICA if s not in EXERCISE_DETAILS]
    assert not sueltos, sueltos


@pytest.mark.parametrize("ficha", sorted(TECNICA | POR_NOMBRE))
def test_cada_tecnica_tiene_frase_y_tres_claves_cortas(ficha):
    frase, claves = (TECNICA | POR_NOMBRE)[ficha]
    assert frase.endswith(".") and len(frase) <= 90
    assert len(claves) == 3
    assert all(0 < len(c) <= 33 for c in claves), claves


def test_cada_clip_tiene_su_tecnica():
    sin = [k for k in EXERCISE_IMAGE if movimiento.ruta_clip(k) and not tecnica_de(k)]
    assert not sin, f"ejercicios con clip y sin técnica en español: {sin}"


def test_la_tecnica_dice_lo_mismo_que_el_dibujo():
    """Comparten slug con otro ejercicio y enseñaban el texto del otro (o el de otra máquina)."""
    assert set(POR_NOMBRE) <= set(EXERCISE_IMAGE)
    assert "Tumbado" in tecnica_de("Leg Raises")[0]
    assert "Colgado" in tecnica_de("Hanging Abs")[0]
    assert not any("Barra" in c for c in tecnica_de("Standing Calf Raise")[1])


def test_tecnica_de_busca_por_nombre_canonico():
    assert tecnica_de("Smith Bench Press") == TECNICA["Smith_Machine_Bench_Press"]
    assert tecnica_de("No Existe") is None


# --- la ficha ------------------------------------------------------------------------------------------------------


def test_la_ficha_ensena_el_clip_la_clave_y_el_nombre_en_espanol():
    page = MagicMock(width=360, height=740)
    dialogo = build_exercise_detail(page, "Smith Bench Press")
    vistos = list(textos(dialogo))
    assert nombres_es.ejercicio("Smith Bench Press") in vistos
    assert {v.nombre for v in movimiento.vistas_de("Smith Bench Press")} <= set(vistos)
    assert "La clave" in vistos
    assert all(c in vistos for c in TECNICA["Smith_Machine_Bench_Press"][1])
    # Con «La clave» en español no se enseña el paso a paso en inglés.
    assert not any(str(t).startswith("Paso a paso") for t in vistos)


def test_la_ficha_sin_clip_ni_tecnica_sigue_abriendo(monkeypatch):
    """Un ejercicio sin clip ni técnica (los de un catálogo futuro) abre con su foto, como antes."""
    import views.exercise_dialog as ficha

    monkeypatch.setattr(ficha, "vistas_de", lambda _k: [])
    monkeypatch.setattr(ficha, "clip_props", lambda _k: {})
    monkeypatch.setattr(ficha, "tecnica_de", lambda _k: None)
    dialogo = build_exercise_detail(MagicMock(width=360, height=740), "Smith Bench Press")
    vistos = list(textos(dialogo))
    assert "EN MOVIMIENTO" not in vistos and "La clave" not in vistos
    assert isinstance(dialogo, ft.AlertDialog)


# --- TikTok --------------------------------------------------------------------------------------------------------


def test_cada_video_es_de_un_dia_que_existe():
    for (rid, fid, dia), url in VIDEOS.items():
        rutina = next(r for r in ROUTINES if r.id == rid)
        assert any(f.id == fid for f in rutina.phases), (rid, fid)
        assert 1 <= dia <= len(rutina.days_for_phase(fid)), (rid, fid, dia)
        assert url.startswith("https://") and "tiktok.com" in url


def test_video_de_y_perfil():
    assert video_de("cambiatufisico", 1, 1)
    assert video_de("cambiatufisico", 7, 6) is None
    assert TIKTOK_URL.startswith("https://www.tiktok.com/@")
