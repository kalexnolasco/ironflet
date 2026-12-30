"""Las cinco pantallas se pintan con cualquier rutina, fase y día, y el flujo de un
usuario (empezar, marcar series, pasar de ejercicio, salir, volver, terminar)
deja el historial como debe.

Sin app de verdad: una página de mentira que acepta todo. Lo que se prueba es
que nada revienta y que lo que la pantalla dice coincide con la base.
"""

from __future__ import annotations

from unittest.mock import MagicMock

import flet as ft
import pytest

import data
import sesion as S
from storage import Storage, WorkoutEntry


@pytest.fixture
def app(tmp_path):
    from main import App

    data.set_active_routine("cambiatufisico")
    store = Storage(f"sqlite+pysqlite:///{tmp_path}/a.db")
    page = MagicMock()
    page.overlay = []
    page.width, page.height = 412, 900
    a = App(page, store)
    a.ir("hoy")
    return a


def _textos(control) -> list[str]:
    """Todo el texto visible de un árbol de controles."""
    out = []
    pila = [control]
    while pila:
        c = pila.pop()
        if c is None:
            continue
        if isinstance(c, ft.Text) and c.value:
            out.append(str(c.value))
        if isinstance(c, ft.TextField):
            out.append(f"[{c.value or ''}|{c.hint_text or ''}]")
        for attr in ("content", "controls", "title", "actions"):
            v = getattr(c, attr, None)
            if isinstance(v, list):
                pila.extend(v)
            elif isinstance(v, ft.Control):
                pila.append(v)
    return out


def _clics(control) -> list:
    """Los controles con on_click, en orden de aparición."""
    out = []
    pila = [control]
    while pila:
        c = pila.pop(0)
        if c is None:
            continue
        if getattr(c, "on_click", None):
            out.append(c)
        for attr in ("content", "controls"):
            v = getattr(c, attr, None)
            if isinstance(v, list):
                pila.extend(v)
            elif isinstance(v, ft.Control):
                pila.append(v)
    return out


@pytest.mark.parametrize("rid", [r.id for r in data.ROUTINES])
def test_todas_las_pantallas_se_pintan_con_cada_rutina(app, rid):
    app.cambiar_rutina(rid)
    for nombre in ("hoy", "plan", "maquinas", "historial", "ajustes"):
        app.ir(nombre)
        assert app.zona.content is not None
        assert "Algo ha fallado" not in " ".join(_textos(app.zona.content))


@pytest.mark.parametrize("rid", [r.id for r in data.ROUTINES])
def test_cada_dia_de_cada_fase_se_puede_entrenar(app, rid):
    app.cambiar_rutina(rid)
    rutina = data.active_routine()
    for fase in rutina.phases:
        for idx, _ in enumerate(rutina.days_for_phase(fase.id)):
            app.sesion = None
            app.empezar(fase.id, idx)
            assert app.actual == "entreno"
            texto = " ".join(_textos(app.zona.content))
            assert "Algo ha fallado" not in texto
            assert "Siguiente ejercicio" in texto or "Terminar entreno" in texto


def test_la_app_vieja_no_asoma(app):
    """Nada de comida, fotos ni coach. El peso sí volvió (1.7), pero solo en «Mi cuerpo»."""
    vistos = []
    for nombre in ("hoy", "plan", "maquinas", "historial", "ajustes"):
        app.ir(nombre)
        vistos += _textos(app.zona.content)
    texto = " ".join(vistos).lower()
    for palabra in ("nutrici", "comida", "kcal", "proteína", "cintura", "coach", "tdee"):
        assert palabra not in texto, palabra


def _fila_check(app, j):
    """El botón ✓ de la serie j del ejercicio en pantalla."""
    fila = app.pantallas["entreno"]._filas[j]
    return fila.content.controls[-1]


def _campos(app, j):
    fila = app.pantallas["entreno"]._filas[j]
    peso, reps = fila.content.controls[1], fila.content.controls[3]
    return peso, reps


def test_flujo_completo_de_un_usuario(app):
    store = app.store
    app.empezar(1, 0)
    ses = app.sesion
    n = len(ses.ejercicios)

    # 1. escribe una serie y la marca: está en el historial al momento
    peso, reps = _campos(app, 0)
    peso.value, reps.value = "40", "12"
    _fila_check(app, 0).on_click(None)
    hoy = store.get_workouts_on(ses.fecha)
    assert [w.sets for w in hoy] == [[{"weight": 40.0, "reps": 12}]]

    # 2. pasa al siguiente SIN terminar las series: no se bloquea y no pierde nada
    app.pantallas["entreno"]._siguiente()
    assert ses.actual == 1
    assert len(store.get_workouts_on(ses.fecha)) == 1

    # 3. en el segundo, marca sin escribir: usa la sugerencia si la hay, o avisa
    s = ses.ejercicios[1].series[0]
    s.reps_sug = "10"
    s.peso_sug = "20"
    app.refrescar()
    _fila_check(app, 0).on_click(None)
    assert len(store.get_workouts_on(ses.fecha)) == 2

    # 4. sale a Hoy (la app enseña el entreno en curso) y vuelve
    app.ir("hoy")
    assert "Entreno en curso".upper() in " ".join(_textos(app.zona.content)).upper()
    app.ir("entreno")
    assert ses.actual == 1

    # 5. Android mata la app: el borrador devuelve la sesión
    otra = S.cargar_borrador(store)
    assert otra is not None and otra.actual == 1

    # 6. salta al último y termina
    for _ in range(n):
        app.pantallas["entreno"]._ir(n - 1)
    assert ses.es_ultimo
    S.cerrar(store)
    app.sesion = None
    app.ir("historial")
    assert "2 ejercicios" in " ".join(_textos(app.zona.content))

    # 7. Hoy no vuelve a ofrecer el día recién hecho: dice que está y propone el siguiente
    app.ir("hoy")
    hoy = " ".join(_textos(app.zona.content))
    assert "HOY YA ENTRENASTE" in hoy and "PRÓXIMO ENTRENO" in hoy
    assert "Día 2 ·" in hoy


def test_marcar_sin_reps_avisa_y_no_guarda(app):
    app.empezar(1, 0)
    s = app.sesion.ejercicios[0].series[0]
    s.reps_sug = ""
    app.refrescar()
    _fila_check(app, 0).on_click(None)
    assert app.store.get_workouts_on(app.sesion.fecha) == []
    assert app.page.open.called  # el aviso


def test_al_arrancar_con_un_entreno_abierto_se_entra_en_el(tmp_path):
    from main import App

    data.set_active_routine("cambiatufisico")
    store = Storage(f"sqlite+pysqlite:///{tmp_path}/b.db")
    page = MagicMock()
    page.overlay = []
    primera = App(page, store)
    primera.empezar(1, 1)
    segunda = App(page, store)
    assert segunda.actual == "entreno"
    assert segunda.sesion.dia_idx == 1


def test_historial_por_ejercicio_y_detalle(app):
    app.empezar(1, 0)
    peso, reps = _campos(app, 0)
    peso.value, reps.value = "50", "10"
    _fila_check(app, 0).on_click(None)
    clave = app.sesion.ejercicios[0].clave
    app.ir("historial")
    h = app.pantallas["historial"]
    h._modo("ejercicios")
    h._ver_ejercicio(clave)
    texto = " ".join(_textos(app.zona.content))
    assert "50 kg" in texto
    assert h.atras() is True
    assert h.ejercicio is None


def test_cambiar_tema(app):
    app.cambiar_tema("tinta")
    from theme import C

    assert C.palette.name == "tinta"
    app.cambiar_tema("papel")
    assert C.palette.name == "papel"


def _contraste(a: str, b: str) -> float:
    def lum(h):
        h = h.lstrip("#")[-6:]
        r, g, bb = (int(h[i : i + 2], 16) / 255 for i in (0, 2, 4))
        f = lambda x: x / 12.92 if x <= 0.03928 else ((x + 0.055) / 1.055) ** 2.4  # noqa: E731
        return 0.2126 * f(r) + 0.7152 * f(g) + 0.0722 * f(bb)

    la, lb = lum(a), lum(b)
    return (max(la, lb) + 0.05) / (min(la, lb) + 0.05)


def _texto_ilegible(control, fondo: str, seen=None) -> list[str]:
    """Textos e iconos cuyo color no se lee sobre el fondo que tienen debajo."""
    seen = set() if seen is None else seen
    if control is None or id(control) in seen:
        return []
    seen.add(id(control))
    bg = getattr(control, "bgcolor", None)
    if isinstance(bg, str) and bg.startswith("#"):
        fondo = bg
    malos = []
    color = getattr(control, "color", None)
    if (
        isinstance(control, ft.Text | ft.Icon)
        and isinstance(color, str)
        and color.startswith("#")
        and _contraste(color, fondo) < 3
    ):
        malos.append(
            f"{getattr(control, 'value', None) or getattr(control, 'name', '')!r} {color} sobre {fondo}"
        )
    for attr in ("content", "controls", "actions", "title"):
        hijos = getattr(control, attr, None)
        for h in hijos if isinstance(hijos, list) else [hijos]:
            if isinstance(h, ft.Control):
                malos += _texto_ilegible(h, fondo, seen)
    return malos


@pytest.mark.parametrize("pantalla", ["hoy", "plan", "maquinas", "historial", "ajustes", "entreno"])
def test_tras_pasar_a_oscuro_ningun_texto_desaparece(app, pantalla):
    """Un control que sobrevive entre repintados se queda con el color del tema
    en que nació: el reloj del entreno salió negro sobre negro así (1.0, emulador)."""
    from theme import TINTA

    app.empezar(1, 0)
    _fila_check(app, 0)  # el entreno se pinta primero con el tema claro
    app.cambiar_tema("tinta")
    try:
        app.ir(pantalla)
        assert not _texto_ilegible(app.zona.content, TINTA.bg_page)
        if pantalla == "entreno":
            assert app.pantallas["entreno"]._reloj.color == TINTA.text
    finally:
        app.cambiar_tema("papel")


@pytest.mark.parametrize("paleta", ["papel", "tinta"])
def test_la_lista_de_ejercicios_se_lee_en_los_dos_temas(app, paleta):
    from theme import C

    app.cambiar_tema(paleta)
    try:
        app.empezar(1, 0)
        app.page.open.reset_mock()
        app.pantallas["entreno"]._lista_ejercicios()
        hoja = app.page.open.call_args[0][0]
        assert not _texto_ilegible(hoja.content, C.bg_surface)
    finally:
        app.cambiar_tema("papel")


@pytest.mark.parametrize("paleta", ["papel", "tinta"])
@pytest.mark.parametrize("pantalla", ["hoy", "plan", "maquinas", "historial", "ajustes", "entreno"])
def test_cada_pantalla_se_lee_en_los_dos_temas(app, paleta, pantalla):
    from theme import C

    app.cambiar_tema(paleta)
    try:
        app.empezar(1, 0)
        _fila_check(app, 0).on_click(None)
        app.ir(pantalla)
        assert not _texto_ilegible(app.zona.content, C.bg_page)
    finally:
        app.cambiar_tema("papel")


@pytest.mark.parametrize("paleta", ["papel", "tinta"])
@pytest.mark.parametrize(
    ("pantalla", "metodo"),
    [
        ("entreno", "_anadir_ejercicio"),
        ("entreno", "_nota"),
        ("entreno", "_pedir_terminar"),
        ("entreno", "_menu"),
        ("entreno", "_ver_discos"),
        ("entreno", "_cambiar_ejercicio"),
        ("entreno", "_lista_ejercicios"),
        ("ajustes", "_elegir_rutina"),
        ("ajustes", "_empezar_de_nuevo"),
    ],
)
def test_cada_dialogo_se_lee_en_los_dos_temas(app, paleta, pantalla, metodo):
    from theme import C

    app.cambiar_tema(paleta)
    try:
        if pantalla == "ajustes":
            app.ir("ajustes")
        else:
            app.empezar(1, 0)
            _fila_check(app, 0).on_click(None)
        app.page.open.reset_mock()
        getattr(app.pantallas[pantalla], metodo)()
        assert app.page.open.called, metodo
        for llamada in app.page.open.call_args_list:
            d = llamada[0][0]
            fondo = getattr(d, "bgcolor", None) or C.bg_surface
            for parte in ("content", "title", "actions"):
                malos = []
                hijos = getattr(d, parte, None)
                for h in hijos if isinstance(hijos, list) else [hijos]:
                    if isinstance(h, ft.Control):
                        malos += _texto_ilegible(h, fondo)
                assert not malos, (metodo, parte, malos)
    finally:
        app.cambiar_tema("papel")


@pytest.mark.parametrize(
    ("hoy", "lunes"),
    [
        ("2026-12-14", "2026-12-14"),  # lunes
        ("2026-12-17", "2026-12-14"),  # jueves: esta semana
        ("2026-12-18", "2026-12-21"),  # viernes: la que viene
        ("2026-12-20", "2026-12-21"),  # domingo
    ],
)
def test_un_plan_nuevo_empieza_en_su_semana_1_aunque_haya_historial(app, hoy, lunes):
    from datetime import date, timedelta

    from program_week import load_program_start

    app.store.save_workout(
        WorkoutEntry(
            date=(date.today() - timedelta(weeks=8)).isoformat(),
            exercise="Squat",
            sets=[{"weight": 40.0, "reps": 8}],
            muscle_group="Pierna",
            phase=1,
        )
    )
    data.set_active_routine("if-super-saiyajin")
    assert S.fase_actual(app.store) == 3  # sin fecha de inicio, manda el historial
    S.empezar_programa(app.store, date.fromisoformat(hoy))
    assert load_program_start(app.store).day == date.fromisoformat(lunes)
    app.cambiar_rutina("if-intermedio")
    app.cambiar_rutina("if-super-saiyajin")
    assert S.fase_actual(app.store) == 1
