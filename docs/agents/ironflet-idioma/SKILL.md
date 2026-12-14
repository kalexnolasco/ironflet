---
name: ironflet-idioma
description: "El idioma de IronFlet: hoy todo en español (interfaz, avisos, documentación, skills), con el tono de la app (tú, frases cortas, sin tecnicismos), plurales con views.shared_ui.plural, fechas con dates.py, nombres de ejercicios y días por nombres_es; lo guardado sigue en inglés y nunca se traduce; y cómo entraría otro idioma cuando Alex lo pida (la app es para todo el mundo). Úsala para «escribe este texto», «este aviso», «sale en inglés», «1 sesiones», «tradúcelo», «hazla en otro idioma»."
when_to_use: "Al escribir o cambiar cualquier texto visible, al ver algo en inglés en la app, o si se plantea otro idioma."
---

# IronFlet · idioma

> **Dueño:** Alex Nolasco · **Última revisión:** 2026-12-13

Alex: «quiero que sirva para el nivel mundial, pero por ahora solo en español, todo».

## Hoy: todo en español

- **Tono**: de tú, frases cortas, lo que pasa y qué hacer («Pon las repeticiones de la serie.»).
  Nada de jerga de programador ni de gimnasio que no se entienda («1RM estimado» sí lleva su etiqueta).
- **Plurales**: `views.shared_ui.plural(n, "serie")` → «1 serie», «3 series»; `plural(n, "sesión")`
  mueve la tilde. Nunca `f"{n} series"` (salió «1 sesiones», «1 días entrenados»).
- **Fechas**: `dates.py` (`DAYS`, `MONTHS`, `day_name`, `month_name`) y `sesion.resumen_fecha`.
  Nunca `strftime` con locale: el móvil puede estar en otro.
- **Números**: coma decimal (`sesion.fmt_peso(62.5)` → «62,5»); `sesion.leer_peso` acepta coma y punto.
- **Ejercicios y días**: `nombres_es.ejercicio(clave)`, `nombres_es.dia(nombre)`. Si algo sale en
  inglés, falta en `nombres_es.EXACTOS` o en sus tablas de composición, no en la pantalla.
- **Lo que no se traduce** (es dato, no interfaz): las claves de ejercicio, `TrainingDay.name`, los
  tipos de serie (`warmup`…), los esquemas `[4×8-10]`. Guardar el traducido parte el historial.
- El paso a paso del Free Exercise DB está en inglés: con «La clave» (`tecnica.py`) no se enseña; sin
  ella se avisa «(en inglés)».

`tests/test_pantallas.py` busca palabras de la app vieja en cada pantalla; amplíalo si aparece texto en
inglés que no debería.

## Cuando llegue otro idioma

No se hace sin que Alex lo pida. El camino, para no tener que rehacer:

1. Los textos de pantalla a un módulo nuevo, textos/es.py (no existe: es el plan), con claves, y la
   pantalla pide `t("empezar_entreno")`.
2. `nombres_es.py` pasa a ser el español de una familia `nombres/<idioma>.py` con la misma interfaz;
   `tecnica.py` igual, por idioma.
3. El idioma, una pref (`idioma`), por defecto el del móvil si está, si no español.
4. Los tests de pantallas corren por idioma.

Lo guardado no cambia en ningún paso: por eso va en inglés.
