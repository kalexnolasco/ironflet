"""El estilo de IronFlet: hoja y tinta, verde primero, amarillo señal.

Es el mismo lenguaje que los vídeos de @alex.nolasc (`tiktok/estilo/ESTILO.md`),
llevado a la app:

- **Hoja y tinta.** Fondo de papel `#f3f4f1`, tinta `#0b0f0c`, marcos de tinta
  con esquinas de 10 px. Sin sombras ni degradados.
- **Verde primero** (`#0b7a3e`): la marca, lo que está hecho, el botón que avanza.
- **Amarillo señal** (`#f7c948`): lo que toca *ahora* — la serie en curso, el
  día de hoy, el descanso.
- **Letra**: Bricolage Grotesque para títulos y texto, Martian Mono para lo que
  se mide (kilos, repeticiones, series, tiempos).

Ninguna vista escribe un color: todo pasa por `C`, que lee la paleta activa en
el momento de pintar, así que cambiar de tema es una llamada. `tests/test_theme.py`
recalcula el contraste WCAG de cada pareja texto/fondo de las dos paletas.
"""

from __future__ import annotations

from dataclasses import dataclass

import flet as ft


@dataclass(frozen=True)
class Palette:
    """Un tema. Los nombres dicen el papel, nunca el color."""

    name: str
    bg_page: str  # la hoja
    bg_surface: str  # tarjetas y diálogos
    bg_sunken: str  # campos de texto y huecos
    bg_nav: str
    border: str  # separadores finos
    border_strong: str  # marcos de tinta
    text: str
    text_secondary: str
    text_muted: str
    accent: str  # verde marca
    accent_soft: str  # fondo verde suave (hecho)
    on_accent: str
    signal: str  # amarillo: lo que toca ahora
    on_signal: str
    danger: str
    on_danger: str
    #: Un color por fase (1-7), para quien todavía los pida (`exercises.phase_color`).
    phase: tuple[str, ...] = ()


PAPEL = Palette(
    name="papel",
    bg_page="#F3F4F1",
    bg_surface="#FFFFFF",
    bg_sunken="#E8EAE5",
    bg_nav="#F3F4F1",
    border="#D3D7D0",
    border_strong="#0B0F0C",
    text="#0B0F0C",
    text_secondary="#363C37",
    text_muted="#585F59",
    accent="#0B7A3E",
    accent_soft="#DDEFE3",
    on_accent="#FFFFFF",
    signal="#F7C948",
    on_signal="#0B0F0C",
    danger="#B42318",
    on_danger="#FFFFFF",
    phase=("#0B7A3E", "#0B5F7A", "#5B3FA0", "#0B0F0C", "#A3245C", "#B42318", "#3D5A0B"),
)

TINTA = Palette(
    name="tinta",
    bg_page="#0B0F0C",
    bg_surface="#141A16",
    bg_sunken="#1D2520",
    bg_nav="#0B0F0C",
    border="#2A332D",
    border_strong="#E8EAE5",
    text="#F3F4F1",
    text_secondary="#C9CEC8",
    text_muted="#9AA29B",
    accent="#3DBE74",
    accent_soft="#173524",
    on_accent="#0B0F0C",
    signal="#F7C948",
    on_signal="#0B0F0C",
    danger="#F87171",
    on_danger="#0B0F0C",
    phase=("#3DBE74", "#4CB6D8", "#A78BFA", "#F3F4F1", "#F472B6", "#F87171", "#A3D35C"),
)

PALETTES: dict[str, Palette] = {p.name: p for p in (PAPEL, TINTA)}
DEFAULT_PALETTE = PAPEL

#: La preferencia que guarda el tema elegido (`papel` o `tinta`).
THEME_PREF = "theme"

# ── Letra ────────────────────────────────────────────────────────────────────
#: Familias registradas en `page.fonts`; los ficheros viven en `assets/fonts`
#: (OFL, versiones estáticas sacadas de las variables de los vídeos).
FUENTES = {
    "Titulo": "fonts/Bricolage-800.ttf",
    "Texto": "fonts/Bricolage-500.ttf",
    "Mono": "fonts/MartianMono-400.ttf",
    "MonoB": "fonts/MartianMono-700.ttf",
}
TITULO, TEXTO, MONO, MONO_B = "Titulo", "Texto", "Mono", "MonoB"


class _Proxy:
    """Lee la paleta activa en el momento de pintar."""

    _p: Palette = DEFAULT_PALETTE

    def __getattr__(self, nombre: str):
        return getattr(_Proxy._p, nombre)

    @property
    def palette(self) -> Palette:
        return _Proxy._p


C = _Proxy()


def set_palette(paleta: Palette) -> None:
    _Proxy._p = paleta


def palette_for(name: str | None) -> Palette:
    """La paleta guardada, o la de siempre. Nunca falla con un nombre viejo."""
    return PALETTES.get((name or "").strip().lower(), DEFAULT_PALETTE)


def apply_theme(page: ft.Page, paleta: Palette | None = None) -> None:
    """Paleta, modo, fondo, letra y esquema Material, todo a la vez.

    Sin un `ColorScheme` explícito Flet inventa una paleta tonal a partir de
    una semilla y los diálogos y campos salen en colores que no son los nuestros.
    """
    paleta = paleta or DEFAULT_PALETTE
    set_palette(paleta)
    page.fonts = dict(FUENTES)
    page.theme_mode = ft.ThemeMode.LIGHT if paleta is PAPEL else ft.ThemeMode.DARK
    page.bgcolor = paleta.bg_page
    esquema = ft.ColorScheme(
        primary=paleta.accent,
        on_primary=paleta.on_accent,
        secondary=paleta.signal,
        on_secondary=paleta.on_signal,
        surface=paleta.bg_surface,
        on_surface=paleta.text,
        error=paleta.danger,
        outline=paleta.border_strong,
    )
    tema = ft.Theme(
        color_scheme=esquema,
        font_family=TEXTO,
        use_material3=True,
        visual_density=ft.VisualDensity.COMFORTABLE,
    )
    page.theme = tema
    page.dark_theme = tema


class Space:
    x1, x2, x3, x4, x5, x6, x7 = 4, 8, 12, 16, 20, 24, 32


class Radius:
    """Esquinas de 10 px, como el marco de los vídeos; píldoras a 999."""

    sm, md, lg, xl, pill = 6, 10, 10, 14, 999


#: Grosor del marco de tinta. 2 px en el móvil (los 3 px del vídeo están
#: pensados para 1080 px de ancho; en una tarjeta de 360 dp pesan demasiado).
MARCO = 2
#: El verde sobre el que están pintados los dibujos (`web/dibujos/motor.js`): igual en los dos temas.
DIBUJO_FONDO = "#0b6a37"
DIBUJO_TEXTO = "#ffffff"
DIBUJO_PRINCIPAL = "#d63a2f"
DIBUJO_AYUDA = "#f0974a"


# ── Piezas ───────────────────────────────────────────────────────────────────


def titulo(text: str, size: int = 26, color: str | None = None, **kw) -> ft.Text:
    """Un título: Bricolage 800, tinta."""
    return ft.Text(text, size=size, font_family=TITULO, color=color or C.text, **kw)


def texto(text: str, size: int = 14, color: str | None = None, **kw) -> ft.Text:
    return ft.Text(text, size=size, font_family=TEXTO, color=color or C.text, **kw)


def mono(text: str, size: int = 12, color: str | None = None, bold: bool = False, **kw) -> ft.Text:
    """Lo que se mide: kilos, repeticiones, series, tiempos, contadores 01/07."""
    return ft.Text(
        text, size=size, font_family=MONO_B if bold else MONO, color=color or C.text, **kw
    )


def etiqueta(text: str, color: str | None = None) -> ft.Text:
    """La etiqueta pequeña en mayúsculas sobre un bloque («HOY TOCA»)."""
    return ft.Text(
        text.upper(), size=10, font_family=MONO_B, color=color or C.text_muted, no_wrap=False
    )


def card(*controls, padding=16, margin=None, border_color=None, **kw) -> ft.Container:
    """Una tarjeta: blanca, marco de tinta, esquinas de 10. Sin sombra."""
    contenido = (
        controls[0]
        if len(controls) == 1 and not isinstance(controls[0], str)
        else ft.Column(list(controls), spacing=6, tight=True)
    )
    return ft.Container(
        content=contenido,
        bgcolor=kw.pop("bgcolor", C.bg_surface),
        border=ft.border.all(kw.pop("border_width", MARCO), border_color or C.border_strong),
        border_radius=kw.pop("border_radius", Radius.md),
        padding=padding,
        margin=margin,
        **kw,
    )


def pildora(text: str, bg: str | None = None, color: str | None = None, size: int = 10):
    """Una píldora de texto mono: el esquema 3×12, «HECHO», la fase."""
    return ft.Container(
        content=ft.Text(text, size=size, font_family=MONO_B, color=color or C.text),
        bgcolor=bg or C.bg_surface,
        border=ft.border.all(1.5, C.border_strong),
        border_radius=Radius.pill,
        padding=ft.padding.symmetric(horizontal=9, vertical=3),
    )


def chip(text: str, color=None, bg=None, size=11) -> ft.Container:
    return pildora(text, bg=bg, color=color, size=size)


def boton(
    text: str,
    on_click=None,
    *,
    icon: str | None = None,
    tipo: str = "verde",
    expand: bool | int = False,
    alto: int = 52,
    key: str | None = None,
    disabled: bool = False,
) -> ft.Container:
    """El botón de la casa. `tipo`: verde (avanza), señal (ahora), tinta, hueco.

    Un `Container` con `ink`, no un `ElevatedButton`: los de Material traen
    sombra, mayúsculas y un relleno que no cuadra con el marco de tinta.
    """
    fondo, letra = {
        "verde": (C.accent, C.on_accent),
        "señal": (C.signal, C.on_signal),
        "tinta": (C.text, C.bg_page),
        "hueco": (C.bg_surface, C.text),
        "peligro": (C.danger, C.on_danger),
    }[tipo]
    hijos: list[ft.Control] = []
    if icon:
        hijos.append(ft.Icon(icon, color=letra, size=20))
    hijos.append(ft.Text(text, color=letra, size=15, font_family=TITULO))
    return ft.Container(
        content=ft.Row(hijos, alignment=ft.MainAxisAlignment.CENTER, spacing=8, tight=True),
        bgcolor=fondo,
        border=ft.border.all(MARCO, C.border_strong),
        border_radius=Radius.md,
        height=alto,
        padding=ft.padding.symmetric(horizontal=18),
        alignment=ft.alignment.center,
        on_click=None if disabled else on_click,
        opacity=0.45 if disabled else 1,
        expand=expand,
        ink=True,
        key=key,
    )


def primary_button(text: str, on_click=None, expand=False, icon: str | None = None, **kw):
    return boton(text, on_click, icon=icon, expand=expand)


def ghost_button(text: str, on_click=None, expand=False, **kw):
    return boton(text, on_click, tipo="hueco", expand=expand, alto=44)


def icono_boton(icon: str, on_click=None, *, tooltip: str | None = None, tam: int = 44, **kw):
    """Un botón cuadrado de icono con marco de tinta (atrás, más, menos…)."""
    return ft.Container(
        content=ft.Icon(icon, size=22, color=kw.pop("color", C.text)),
        width=tam,
        height=tam,
        bgcolor=kw.pop("bgcolor", C.bg_surface),
        border=ft.border.all(MARCO, C.border_strong),
        border_radius=Radius.md,
        alignment=ft.alignment.center,
        on_click=on_click,
        tooltip=tooltip,
        ink=True,
        **kw,
    )


def section_title(text: str) -> ft.Text:
    return titulo(text, size=18)


def muted_text(text: str, size=12) -> ft.Text:
    return texto(text, size=size, color=C.text_muted)


def barra_segmentos(total: int, hechos: int, actual: int | None = None, alto: int = 6) -> ft.Row:
    """La barra tipo historias de los vídeos: un segmento por ejercicio.

    Verde lo hecho, amarillo el que está en curso, hueco lo que falta.
    """
    segmentos = []
    for i in range(max(total, 1)):
        if actual is not None and i == actual:
            color = C.signal
        elif i < hechos if actual is None else False:
            color = C.accent
        else:
            color = C.bg_sunken
        segmentos.append(
            ft.Container(
                expand=True,
                height=alto,
                bgcolor=color,
                border_radius=alto,
                border=ft.border.all(1, C.border_strong),
            )
        )
    return ft.Row(segmentos, spacing=3)


def logo(tam: int = 28) -> ft.Control:
    """La marca: el cuadro verde con la «I» de hierro y el nombre al lado."""
    return ft.Row(
        [
            ft.Container(
                content=ft.Text("IF", size=tam * 0.5, font_family=TITULO, color=C.on_accent),
                width=tam,
                height=tam,
                bgcolor=C.accent,
                border=ft.border.all(MARCO, C.border_strong),
                border_radius=7,
                alignment=ft.alignment.center,
            ),
            ft.Text("ironflet", size=tam * 0.72, font_family=TITULO, color=C.text),
        ],
        spacing=8,
        tight=True,
        vertical_alignment=ft.CrossAxisAlignment.CENTER,
    )
