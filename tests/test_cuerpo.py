"""«Mi cuerpo»: las cuentas, lo que se guarda y lo que se ve."""

from __future__ import annotations

from datetime import date, timedelta

import pytest

import backup
import cuerpo as K
from storage import Storage
from tests.test_pantallas import _textos, app  # noqa: F401  (fixture)

HOY = date.today()


@pytest.mark.parametrize(
    ("escrito", "cm"),
    [("170", 170), ("170 cm", 170), ("1,70", 170), ("1.7 m", 170), ("17", None), ("", None)],
)
def test_la_estatura_se_entiende_en_metros_y_en_centimetros(escrito, cm):
    assert K.leer_altura(escrito) == cm


def test_las_fechas_que_no_existen_no_pasan():
    assert K.leer_fecha("5/3/1999") == date(1999, 3, 5)
    assert K.leer_fecha("05-03-1999") == date(1999, 3, 5)
    for mala in ("31/2/2000", "1999", "5/3/99", "", None):
        assert K.leer_fecha(mala) is None


def test_la_edad_cambia_el_dia_del_cumpleanos():
    assert K.edad("2000-06-15", date(2026, 6, 14)) == 25
    assert K.edad("2000-06-15", date(2026, 6, 15)) == 26
    assert K.edad("2000-02-29", date(2026, 2, 28)) == 25
    assert K.edad("") is None
    assert K.edad("2030-01-01", date(2026, 1, 1)) is None


def test_imc_y_sus_tramos():
    assert K.imc(70, 175) == 22.9
    assert K.imc(None, 175) is None and K.imc(70, 0) is None
    cortes = [(18.4, "Peso bajo"), (18.5, "Peso sano"), (25, "Sobrepeso"), (30, "Obesidad")]
    for valor, nombre in cortes:
        assert K.categoria(valor) == nombre
    assert K.categoria(27, 16) is None  # los tramos son de adultos


def test_el_rango_sano_cuadra_con_el_imc():
    for cm in range(140, 211):
        bajo, alto = K.peso_sano(cm)
        assert K.categoria(bajo / (cm / 100) ** 2) == "Peso sano"
        assert K.categoria(alto / (cm / 100) ** 2) == "Peso sano"
        assert K.categoria((alto + 1) / (cm / 100) ** 2) == "Sobrepeso"


def test_peso_y_medidas_van_juntos_y_se_borran_juntos(tmp_path):
    store = Storage(f"sqlite+pysqlite:///{tmp_path}/c.db")
    store.save_weight(70, "2026-01-01")
    store.save_weight(69, "2026-01-08")
    store.save_measurement("2026-01-08", waist=80)
    store.save_measurement("2026-01-09", hip=100)
    assert K.registros(store) == [
        {"date": "2026-01-09", "hip": 100.0},
        {"date": "2026-01-08", "kg": 69.0, "waist": 80.0},
        {"date": "2026-01-01", "kg": 70.0},
    ]
    K.borrar_dia(store, "2026-01-08")
    assert [r["date"] for r in K.registros(store)] == ["2026-01-09", "2026-01-01"]


def test_guardar_los_datos_no_pisa_el_resto_del_perfil_y_van_en_la_copia(tmp_path):
    a = Storage(f"sqlite+pysqlite:///{tmp_path}/a.db")
    a.set_profile("Ana", "", 0, "female", "high")
    K.guardar_perfil(a, nacimiento="2000-01-02", altura_cm=170)
    a.save_weight(70, "2026-01-01")
    a.save_measurement("2026-01-01", waist=80, hip=100)
    b = Storage(f"sqlite+pysqlite:///{tmp_path}/b.db")
    backup.import_all(b, backup.loads(backup.dumps(backup.export_all(a))), wipe=True)
    assert b.get_profile() == {
        "name": "Ana",
        "birthdate": "2000-01-02",
        "height_cm": 170.0,
        "sex": "female",
        "activity_level": "high",
    }
    assert K.registros(b) == K.registros(a)


# ── la pantalla ──


def _dialogo(app):  # noqa: F811
    return app.page.open.call_args.args[0]


def _campos(dlg):
    return dlg.content.content.controls


def _guardar(dlg):
    dlg.actions[0].controls[1].on_click(None)


def _ver(app) -> str:  # noqa: F811
    return " ".join(_textos(app.zona.content))


def test_un_usuario_nuevo_apunta_sus_datos_y_su_peso(app):  # noqa: F811
    app.ir("ajustes")
    assert "Apunta tu peso, estatura y edad" in _ver(app)
    app.pantallas["historial"].ver_cuerpo()  # sin ningún entreno también se llega
    assert "Apunta tu primer peso" in _ver(app)
    c = app.pantallas["historial"].cuerpo

    c._editar_datos()
    dlg = _dialogo(app)
    alto, nace = _campos(dlg)
    alto.value, nace.value = "1,75", f"1/1/{HOY.year - 30}"
    _guardar(dlg)

    c._apuntar()
    dlg = _dialogo(app)
    _campos(dlg)[0].value = "80,5"
    _campos(dlg)[3].value = K.fecha_txt((HOY - timedelta(days=7)).isoformat())
    _guardar(dlg)
    c._apuntar()
    dlg = _dialogo(app)
    _campos(dlg)[0].value, _campos(dlg)[1].value = "79,3", "88"
    _guardar(dlg)

    texto = _ver(app)
    for esperado in ("79,3 kg", "175 cm", "30 años", "25,9", "Sobrepeso", "−1,2 kg desde"):
        assert esperado in texto, esperado
    assert "57 a 76 kg" in texto and "cintura 88 cm" in texto
    app.ir("ajustes")
    assert "79,3 kg · IMC 25,9" in _ver(app)


@pytest.mark.parametrize(
    ("indice", "valor"),
    [(0, "7"), (0, "hola"), (0, ""), (1, "800"), (3, "31/2/2026"), (3, "1/1/2999")],
)
def test_lo_que_no_puede_ser_no_se_guarda_y_lo_dice(app, indice, valor):  # noqa: F811
    app.pantallas["historial"].ver_cuerpo()
    app.pantallas["historial"].cuerpo._apuntar()
    dlg = _dialogo(app)
    _campos(dlg)[0].value = "70"
    _campos(dlg)[indice].value = valor
    _guardar(dlg)
    assert _campos(dlg)[indice].error_text
    assert K.registros(app.store) == []


def test_a_un_menor_no_se_le_pone_etiqueta(app):  # noqa: F811
    K.guardar_perfil(app.store, nacimiento=f"{HOY.year - 15}-01-01", altura_cm=170)
    app.store.save_weight(80)
    app.pantallas["historial"].ver_cuerpo()
    assert "Sobrepeso" not in _ver(app) and "Peso sano" not in _ver(app)
