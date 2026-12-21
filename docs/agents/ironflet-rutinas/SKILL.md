---
name: ironflet-rutinas
description: "Rutinas y ejercicios de IronFlet: las 8 rutinas de data.py (Routine, fases, days_by_phase, esquemas [4×8-10]), el catálogo de 875 ejercicios (catalogo.py, Free Exercise DB), los nombres en español (nombres_es.py), «La clave» de técnica (tecnica.py), los dibujos en movimiento dentro de la APK (scripts/dibujar_ejercicios.py, movimiento.py, assets/movimiento/), el mapa nombre → slug (exercise_images.py) y los enlaces a los vídeos de TikTok de @alex.nolasc (videos_tiktok.py). Úsala para «añade una rutina», «añade un ejercicio», «este nombre sale en inglés», «falta la técnica», «enlaza el vídeo del día»."
when_to_use: "Antes de editar data.py, catalogo.py, nombres_es.py, tecnica.py, movimiento.py, videos_tiktok.py o exercise_images.py."
---

# IronFlet · rutinas y ejercicios

> **Dueño:** Alex Nolasco · **Última revisión:** 2026-12-13

## Rutinas

`data.ROUTINES`: `cambiatufisico` (24 semanas, 7 fases, la de Alex), `upper-lower`, `push-pull-legs`,
`recomp-ppl-ul`, `phul`, `stronglifts`, `arnold`, `full-body`. Programas publicados, transcritos con
sus series; no inventados. Cada `Routine` tiene `phases` (con `scheme`, `rest`, notas) y
`days_by_phase`; un día es un `TrainingDay(name, exercises)`.

Una cadena de ejercicio puede llevar esquema y etiquetas: `"Squat [5×12,10,8,8,8]"`, `"[comp]"`, `*`.
`exercise_key()` las quita: la clave es el nombre inglés.

### Añadir una rutina

1. Añádela a `ROUTINES` con nombres de ejercicio **ya existentes** (mismo inglés, misma clave): así su
   sentadilla cae en el mismo historial que la de las demás.
2. `tests/test_exercise_key.py` congela `CADENAS_ESPERADAS` y `CLAVES_ESPERADAS`: actualízalos a
   propósito y explica por qué en el commit. Una clave nueva es un ejercicio nuevo (abajo).
3. `tests/test_rutinas_nuevas.py` comprueba catálogo, claves y que `parse_scheme` lee los esquemas.
4. Agente `ironflet-rutinas-revisor`.

### Añadir un ejercicio

- Nombre inglés canónico y su slug en `exercise_images.EXERCISE_IMAGE`. Un nombre compuesto (`+`, `SS:`) no
  lleva dibujo, a propósito.
- Su nombre en español en `nombres_es.EXACTOS` (o que lo componga bien `_componer`).
- Su técnica en `tecnica.TECNICA[slug]`: una frase y **tres claves de ≤ 33 caracteres**, escritas a
  mano. Con técnica, la ficha no enseña el paso a paso en inglés.
- Su dibujo: la ficha `web/dibujos/ejercicios/<ficha>.js` (ver `web/dibujos/LEEME.md`), su nombre en
  `assets/dibujos/claves.json`, y `.venv/bin/python scripts/dibujos_app.py <ficha>` saca los clips de la app. Nada de
  fotos ni vídeos de terceros.
- `tests/test_movimiento_tecnica.py` y `tests/test_exercise_images.py` exigen dibujo y técnica para cada ejercicio
  con slug de las rutinas.

## Español

Lo guardado es inglés; lo visible, español. `nombres_es.ejercicio(clave)`, `nombres_es.dia(nombre)`,
`nombres_es.grupo(nombre)`. Nadie traduce al revés ni guarda el traducido.

## Vídeos de TikTok

`videos_tiktok.VIDEOS[(rutina, fase, día)] = url` a mano, cuando Alex publica uno (los lleva
`~/Documents/20-Areas/Personal/tiktok/rutinas/publicados.json`). Un día sin vídeo no enseña el botón.
`TIKTOK_URL` es la cuenta @alex.nolasc. Los vídeos los hace `~/Documents/20-Areas/Personal/tiktok/estilo/rutina_video.py` y **los
publica Alex**.
