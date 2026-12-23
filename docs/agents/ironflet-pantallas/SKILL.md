---
name: ironflet-pantallas
description: "Cómo se hacen y cambian las pantallas de IronFlet (Flet 0.28): main.App y su navegación con la barra de pestañas, el contrato de cada pantalla (build, al_mostrar, atras, oculta_barra), cuándo repintar y cuándo actualizar un control, y el estilo de los vídeos de TikTok de Alex (hoja y tinta, verde marca, amarillo señal; Bricolage Grotesque y Martian Mono) con las piezas de theme.py. Úsala para «cambia esta pantalla», «añade un botón», «el color de…», «no se ve en oscuro», «crea una pantalla», «se bloquea al tocar»."
when_to_use: "Antes de editar main.py, pantallas/, theme.py o views/, o al diagnosticar algo que se ve mal o va lento."
---

# IronFlet · pantallas y estilo

> **Dueño:** Alex Nolasco · **Última revisión:** 2026-12-13

## Navegación

`main.App` tiene las seis pantallas (cinco y «¿Qué máquina es?», que no está en la barra) en `app.pantallas` y la actual en `app.actual`:

- `app.ir(nombre)`: llama a `al_salir()` de la anterior y `al_mostrar()` de la nueva, y repinta.
- `app.refrescar()`: repinta la actual. Si su `build()` revienta, enseña «Algo ha fallado…» en vez de
  dejar la app en blanco.
- `app.empezar(fase_id, dia_idx)`: abre o retoma un entreno y entra en él.
- `app.cambiar_tema(nombre)` / `app.cambiar_rutina(rid)`.

Abajo, cuatro pestañas; la activa va en amarillo señal. Entreno oculta la barra
(`oculta_barra() -> True`).

## Contrato de una pantalla

```python
class MiPantalla:
    def __init__(self, app): self.app = app          # estado de la pantalla, nada pintado
    def al_mostrar(self): ...                         # al llegar
    def atras(self) -> bool: ...                      # True si lo gestionó (cerrar un detalle)
    def build(self) -> ft.Control: ...                # pinta desde el estado
```

**Se repinta entera solo al llegar o con `app.refrescar()`.** Lo pequeño (marcar una serie, el reloj,
el descanso, escribir un peso) cambia su control y llama a `control.update()` dentro de
`contextlib.suppress(Exception)`. Repintar el entreno en cada toque es lo que lo bloqueaba.

Un control que vive entre repintados (creado en `__init__`) resuelve su color **en `build()`**: si no,
tras cambiar de tema se queda con el viejo (trampa 5).

## Estilo

Fuente de verdad: `~/Documents/20-Areas/Personal/tiktok/estilo/ESTILO.md` (el de los vídeos). En `theme.py`:

| Papel | Claro (`PAPEL`) | Para |
|---|---|---|
| `bg_page` | `#F3F4F1` | la hoja |
| `bg_surface` | `#FFFFFF` | tarjetas y diálogos |
| `bg_sunken` | `#E8EAE5` | campos y huecos |
| `text` / `text_secondary` / `text_muted` | tinta / gris oscuro / gris | texto |
| `border_strong` | `#0B0F0C` | los marcos de tinta (`MARCO` = 2 px) |
| `accent` / `accent_soft` | `#0B7A3E` / `#DDEFE3` | la marca, lo hecho, el botón que avanza |
| `signal` / `on_signal` | `#F7C948` / tinta | lo que toca ahora (serie, día, descanso, pestaña) |

Oscuro (`TINTA`): hoja `#0B0F0C`, verde `#3DBE74`, el mismo amarillo.

Piezas: `titulo` (Bricolage 800), `texto` (Bricolage 500), `mono` (Martian Mono: lo medido), `etiqueta`,
`card` (con marco de tinta), `pildora`, `chip`, `boton(tipo=verde|señal|tinta|hueco|peligro)`, `icono_boton`,
`barra_segmentos`, `logo`. `pantallas/comun.py`: `aviso`, `confirmar`, `cabecera`, `vacio`.

Reglas que vigilan los tests:

- Ningún hex en `pantallas/` ni `main.py` (`test_theme.py`).
- Cada pareja texto/fondo de las paletas pasa AA (`test_theme.py`).
- Ningún texto ni icono por debajo de 3:1 sobre su fondo, en cada pantalla y diálogo, en los dos temas
  (`test_pantallas.py`). Sobre `C.signal` va `C.on_signal`; sobre `C.accent`, `C.on_accent`.
- Ninguna palabra de la app vieja (nutrición, coach…) en ninguna pantalla.

## Comprobar

`make check`, y en el emulador con los dos temas (`ironflet-emulador`): los fallos de color y de
bloqueo de 1.0 solo salieron ahí.
