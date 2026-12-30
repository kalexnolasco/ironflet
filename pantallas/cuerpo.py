"""Mi cuerpo: peso, IMC, estatura, edad y el historial. Es la tercera pestaña de Historial."""

from __future__ import annotations

from datetime import date

import flet as ft

import cuerpo as K
import sesion as S
from dates import DAYS, MONTHS
from pantallas.comun import aviso, barras, confirmar
from theme import C, Radius, boton, card, etiqueta, mono, pildora, texto, titulo
from views.shared_ui import dialog_width


def _dia(iso: str) -> str:
    d = date.fromisoformat(iso)
    return f"{DAYS[d.weekday()]} {d.day} {MONTHS[d.month - 1]} {d.year}"


def _num(valor: float) -> str:
    return S.fmt_peso(round(valor, 1))


def resumen(store) -> str:
    """Una línea para Ajustes: «70 kg · IMC 22,9», o qué se puede apuntar."""
    kg = store.get_latest_weight()
    if kg is None:
        return "Apunta tu peso, estatura y edad"
    valor = K.imc(kg, store.get_profile()["height_cm"])
    return f"{_num(kg)} kg" + (f" · IMC {_num(valor)}" if valor else "")


class Cuerpo:
    def __init__(self, app):
        self.app = app
        self.todos = False

    # ── diálogos ──
    def _campo(self, nombre: str, valor: str, *, sufijo: str = "", pista: str = "", fecha=False):
        return ft.TextField(
            label=nombre,
            value=valor,
            hint_text=pista,
            suffix_text=sufijo,
            keyboard_type=ft.KeyboardType.DATETIME if fecha else ft.KeyboardType.NUMBER,
            border_color=C.border_strong,
            border_radius=Radius.md,
        )

    def _dialogo(self, nombre: str, campos: list[ft.Control], guardar) -> None:
        page = self.app.page
        dlg = ft.AlertDialog(
            modal=True,
            bgcolor=C.bg_surface,
            shape=ft.RoundedRectangleBorder(radius=Radius.md),
            title=titulo(nombre, size=20),
            content=ft.Container(
                ft.Column(campos, spacing=12, tight=True, scroll=ft.ScrollMode.AUTO),
                width=dialog_width(page),
            ),
            actions=[
                ft.Row(
                    [
                        boton(
                            "Cancelar",
                            lambda _: page.close(dlg),
                            tipo="hueco",
                            expand=True,
                            alto=46,
                        ),
                        boton("Guardar", lambda _: guardar(dlg), expand=True, alto=46),
                    ],
                    spacing=10,
                )
            ],
        )
        page.open(dlg)

    def _guardado(self, dlg, hacer, mensaje: str):
        try:
            hacer()
        except Exception:
            aviso(self.app.page, "No se pudo guardar.", tipo="error")
            return
        self.app.page.close(dlg)
        self.app.refrescar()
        aviso(self.app.page, mensaje, tipo="ok")

    def _apuntar(self, _=None):
        """Peso y cinta del día. Todo opcional menos la fecha: se guarda lo que escribas."""
        kg = self._campo("Peso", "", sufijo="kg", pista="70,5")
        cintura = self._campo("Cintura (si quieres)", "", sufijo="cm")
        cadera = self._campo("Cadera (si quieres)", "", sufijo="cm")
        dia = self._campo("Fecha", fecha_hoy(), pista="día/mes/año", fecha=True)

        def guardar(dlg):
            for c in (kg, cintura, cadera, dia):
                c.error_text = None
            peso = S.leer_peso(kg.value)
            if (kg.value or "").strip() and (peso is None or not K.KG[0] <= peso <= K.KG[1]):
                kg.error_text = "Escribe los kilos, por ejemplo 70,5"
            cinta = {}
            for campo, control in (("waist", cintura), ("hip", cadera)):
                if not (control.value or "").strip():
                    continue
                cm = S.leer_peso(control.value)
                if cm is None or not 20 <= cm <= 250:
                    control.error_text = "Escribe los centímetros, por ejemplo 80"
                else:
                    cinta[campo] = cm
            cuando = K.leer_fecha(dia.value)
            if cuando is None or cuando.year < 1950:
                dia.error_text = "Escríbela así: 5/3/2026"
            elif cuando > date.today():
                dia.error_text = "Ese día aún no ha llegado"
            errores = any(c.error_text for c in (kg, cintura, cadera, dia))
            if not errores and peso is None and not cinta:
                kg.error_text = "Escribe tu peso o una medida"
                errores = True
            if errores:
                self.app.page.update()
                return

            def hacer():
                if peso is not None:
                    self.app.store.save_weight(peso, cuando.isoformat())
                if cinta:
                    self.app.store.save_measurement(cuando.isoformat(), **cinta)

            self._guardado(dlg, hacer, "Apuntado.")

        self._dialogo("Apuntar peso", [kg, cintura, cadera, dia], guardar)

    def _editar_datos(self, _=None):
        p = self.app.store.get_profile()
        alto = self._campo(
            "Estatura",
            _num(p["height_cm"]) if p["height_cm"] else "",
            sufijo="cm",
            pista="170",
        )
        nace = self._campo(
            "Fecha de nacimiento", K.fecha_txt(p["birthdate"]), pista="día/mes/año", fecha=True
        )

        def guardar(dlg):
            alto.error_text = nace.error_text = None
            cm, iso = 0.0, ""
            if (alto.value or "").strip():
                cm = K.leer_altura(alto.value) or 0.0
                if not cm:
                    alto.error_text = "Escríbela en centímetros, por ejemplo 170"
            if (nace.value or "").strip():
                d = K.leer_fecha(nace.value)
                iso = d.isoformat() if d else ""
                anios = K.edad(iso)
                if anios is None:
                    nace.error_text = "Escríbela así: 5/3/1999"
                elif not K.EDAD[0] <= anios <= K.EDAD[1]:
                    nace.error_text = "Revisa el año"
            if alto.error_text or nace.error_text:
                self.app.page.update()
                return
            self._guardado(
                dlg,
                lambda: K.guardar_perfil(self.app.store, nacimiento=iso, altura_cm=cm),
                "Datos guardados.",
            )

        self._dialogo("Tus datos", [alto, nace], guardar)

    def _borrar(self, iso: str):
        def si():
            try:
                K.borrar_dia(self.app.store, iso)
            except Exception:
                aviso(self.app.page, "No se pudo borrar.", tipo="error")
                return
            self.app.refrescar()

        confirmar(
            self.app.page,
            "¿Borrar este día?",
            f"El peso y las medidas del {_dia(iso)}. Tus entrenos no se tocan.",
            "Borrar",
            si,
            peligro=True,
        )

    # ── pintar ──
    def _cifra(self, valor: str, nombre: str, al_tocar=None) -> ft.Control:
        return card(
            ft.Column([titulo(valor, size=20), etiqueta(nombre)], spacing=0, tight=True),
            padding=10,
            expand=True,
            on_click=al_tocar,
        )

    def _tarjeta_peso(self, pesos: list[dict], valor, anios, altura) -> ft.Control:
        hijos: list[ft.Control] = []
        if not pesos:
            hijos += [
                titulo("Apunta tu primer peso", size=20),
                texto(
                    "Mejor por la mañana y siempre en la misma báscula.",
                    size=14,
                    color=C.text_secondary,
                ),
            ]
        else:
            ultimo, primero = pesos[0], pesos[-1]
            tramo = K.categoria(valor, anios)
            cabeza: list[ft.Control] = [titulo(f"{_num(ultimo['kg'])} kg", size=34, expand=True)]
            if tramo:
                cabeza.append(pildora(tramo, bg=C.accent_soft, size=12))
            hijos += [etiqueta(_dia(ultimo["date"]), color=C.accent), ft.Row(cabeza)]
            if len(pesos) > 1:
                cambio = round(ultimo["kg"] - primero["kg"], 1)
                signo = "+" if cambio > 0 else "−"
                hijos.append(
                    mono(
                        f"{signo}{_num(abs(cambio))} kg desde el {_dia(primero['date'])}"
                        if cambio
                        else f"Igual que el {_dia(primero['date'])}",
                        size=12,
                        color=C.text_secondary,
                    )
                )
        sano = K.peso_sano(altura) if anios is None or anios >= 18 else None
        if sano:
            hijos.append(
                mono(
                    f"Sano para tu estatura: {sano[0]} a {sano[1]} kg",
                    size=12,
                    color=C.text_secondary,
                )
            )
        hijos += [
            ft.Container(height=4),
            boton("Apuntar peso", self._apuntar, icon=ft.Icons.ADD, alto=48),
        ]
        return card(ft.Column(hijos, spacing=4, tight=True))

    def _fila(self, r: dict) -> ft.Control:
        medidas = " · ".join(f"{n.lower()} {_num(r[c])} cm" for c, n in K.NOMBRES if c in r)
        textos: list[ft.Control] = [etiqueta(_dia(r["date"]), color=C.accent)]
        if "kg" in r:
            textos.append(mono(f"{_num(r['kg'])} kg", size=15, bold=True))
        if medidas:
            textos.append(mono(medidas, size=11, color=C.text_secondary))
        return ft.Container(
            content=ft.Row(
                [
                    ft.Column(textos, spacing=1, tight=True, expand=True),
                    ft.IconButton(
                        ft.Icons.DELETE_OUTLINE,
                        icon_size=20,
                        icon_color=C.text_muted,
                        tooltip="Borrar este día",
                        on_click=lambda _, d=r["date"]: self._borrar(d),
                    ),
                ]
            ),
            padding=ft.padding.symmetric(vertical=6),
            border=ft.border.only(bottom=ft.BorderSide(1, C.border)),
        )

    def _ver_todos(self, _=None):
        self.todos = True
        self.app.refrescar()

    def piezas(self) -> list[ft.Control]:
        """Lo que Historial pone debajo de su selector."""
        perfil = self.app.store.get_profile()
        filas = K.registros(self.app.store)
        pesos = [r for r in filas if "kg" in r]
        anios, altura = K.edad(perfil["birthdate"]), perfil["height_cm"]
        valor = K.imc(pesos[0]["kg"] if pesos else None, altura)
        out: list[ft.Control] = [
            self._tarjeta_peso(pesos, valor, anios, altura),
            ft.Row(
                [
                    self._cifra(_num(valor) if valor else "—", "IMC"),
                    self._cifra(
                        f"{_num(altura)} cm" if altura else "—", "Estatura", self._editar_datos
                    ),
                    self._cifra(
                        f"{anios} años" if anios is not None else "—", "Edad", self._editar_datos
                    ),
                ],
                spacing=8,
            ),
            boton(
                "Cambiar estatura y edad"
                if altura and anios is not None
                else "Poner estatura y edad",
                self._editar_datos,
                tipo="hueco",
                icon=ft.Icons.EDIT_OUTLINED,
                alto=44,
            ),
            mono(
                "El IMC es orientativo: no distingue músculo de grasa. Todo se queda en tu móvil.",
                size=11,
                color=C.text_muted,
            ),
        ]
        if len(pesos) > 1:
            out += [
                etiqueta("Tu peso"),
                ft.Row(
                    [
                        card(
                            barras([r["kg"] for r in reversed(pesos[:12])], _num),
                            padding=12,
                            expand=True,
                        )
                    ]
                ),
            ]
        if filas:
            visibles = filas if self.todos else filas[:30]
            out += [
                etiqueta("Historial de peso y medidas"),
                ft.Column(
                    [self._fila(r) for r in visibles],
                    spacing=0,
                    horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
                ),
            ]
            if len(filas) > len(visibles):
                out.append(boton(f"Ver los {len(filas)}", self._ver_todos, tipo="hueco", alto=44))
        return out


def fecha_hoy() -> str:
    return K.fecha_txt(date.today().isoformat())
