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
from tecnica import TECNICA, tecnica_de
from theme import LIGHT, set_palette
from videos_tiktok import TIKTOK_URL, VIDEOS, video_de
from views.exercise_dialog import build_exercise_detail

RAIZ = Path(__file__).resolve().parent.parent
CLIPS = sorted(movimiento.DIR.glob("*.webp"))


@pytest.fixture(autouse=True)
def light_palette():
    set_palette(LIGHT)
    yield
    set_palette(LIGHT)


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


def test_hay_un_clip_por_ejercicio_de_las_rutinas():
    assert len(CLIPS) == 70


def test_cada_clip_es_de_un_slug_que_existe():
    slugs = set(EXERCISE_IMAGE.values())
    sueltos = [c.stem for c in CLIPS if c.stem not in slugs]
    assert not sueltos, f"clips de slugs que ningún ejercicio usa: {sueltos}"


def test_los_clips_son_webp_animados():
    for c in CLIPS:
        cabeza = c.read_bytes()[:64]
        assert cabeza[:4] == b"RIFF" and cabeza[8:12] == b"WEBP", c.name
        assert b"ANIM" in c.read_bytes()[:256], f"{c.name} no está animado"


def test_los_clips_caben_en_la_apk():
    total = sum(c.stat().st_size for c in CLIPS)
    assert total < 20 * 1024 * 1024, f"{total / 1e6:.1f} MB: la APK crece demasiado"


def test_los_clips_viajan_en_la_apk():
    """`assets/movimiento` no puede estar en `app.exclude`: entonces el teléfono no tendría ninguno."""
    conf = tomllib.loads((RAIZ / "pyproject.toml").read_text())
    excluidos = conf["tool"]["flet"]["app"]["exclude"]
    assert not any(e == "assets" or e.startswith("assets/movimiento") for e in excluidos)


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


@pytest.mark.parametrize("slug", sorted(TECNICA))
def test_cada_tecnica_tiene_frase_y_tres_claves_cortas(slug):
    frase, claves = TECNICA[slug]
    assert frase.endswith(".") and len(frase) <= 90
    assert len(claves) == 3
    assert all(0 < len(c) <= 33 for c in claves), claves


def test_cada_clip_tiene_su_tecnica():
    sin = [c.stem for c in CLIPS if c.stem not in TECNICA]
    assert not sin, f"clips sin técnica en español: {sin}"


def test_tecnica_de_busca_por_nombre_canonico():
    assert tecnica_de("Smith Bench Press") == TECNICA["Smith_Machine_Bench_Press"]
    assert tecnica_de("No Existe") is None


# --- la ficha ------------------------------------------------------------------------------------------------------


def test_la_ficha_ensena_el_clip_la_clave_y_el_nombre_en_espanol():
    page = MagicMock(width=360, height=740)
    dialogo = build_exercise_detail(page, "Smith Bench Press")
    vistos = list(textos(dialogo))
    assert nombres_es.ejercicio("Smith Bench Press") in vistos
    assert "EN MOVIMIENTO" in vistos
    assert "La clave" in vistos
    assert all(c in vistos for c in TECNICA["Smith_Machine_Bench_Press"][1])


def test_la_ficha_sin_clip_ni_tecnica_sigue_abriendo(monkeypatch):
    """Un ejercicio sin clip ni técnica (los de un catálogo futuro) abre con su foto, como antes."""
    import views.exercise_dialog as ficha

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


def test_el_dia_del_plan_enlaza_su_video_y_se_lee_en_espanol():
    from views.plan import PlanView

    vista = PlanView.__new__(PlanView)
    vista.page = MagicMock()
    rutina = next(r for r in ROUTINES if r.id == "cambiatufisico")
    dia = rutina.days_for_phase(1)[0]
    vista._expanded_days = {dia.name}
    url = video_de("cambiatufisico", 1, 1)
    vistos = list(textos(vista._day_tile(dia, url)))
    assert nombres_es.dia(dia.name) in vistos and dia.name not in vistos
    assert "Mira el día en TikTok" in vistos
    assert nombres_es.ejercicio("Smith Bench Press") in vistos
    sin = list(textos(vista._day_tile(dia, None)))
    assert "Mira el día en TikTok" not in sin
