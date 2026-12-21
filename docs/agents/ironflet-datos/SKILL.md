---
name: ironflet-datos
description: "Los datos de IronFlet: la sesión de entreno de sesion.py (cada ✓ escribe en el historial con replace_workout, sugerencias como pistas, el borrador sesion_v2 que sobrevive a que Android mate la app, previas para que Descartar no borre un entreno terminado), la tabla entrenos y su contrato (exercise_key, grupo = TrainingDay.name, series JSON), storage.py sobre SQLite, add_missing_columns, backup.py y las preferencias. Úsala para «no se guarda el historial», «se pierden series», «cambia cómo se guarda…», «añade un campo», «copia de seguridad», «qué día toca»."
when_to_use: "Antes de editar sesion.py, storage.py, backup.py, analytics.py o workout_draft.py, o al investigar datos que faltan o se duplican."
---

# IronFlet · datos

> **Dueño:** Alex Nolasco · **Última revisión:** 2026-12-13

## La regla

**Marcar una serie la escribe en el historial al momento.** No hay botón «Guardar». Lo que llegaba
de los amigos de Alex («el historial no se guarda bien») era el diseño viejo: series en un borrador
hasta pulsar Guardar por ejercicio.

## `sesion.py`

Sin Flet; se prueba entero en `tests/test_sesion.py`.

- `nueva_sesion(store, dia, fase_id=, dia_idx=, fecha=)`: arma el día. Si hoy ya hay filas de esos
  ejercicios, las **precarga marcadas, con su nota**, y guarda una copia en `sesion.previas`.
- `marcar(store, ses, i, j)`: marca o desmarca; un campo vacío toma la sugerencia; sin reps →
  `SerieInvalida`. Al marcar, propone ese peso a las series pendientes del mismo tipo (`_proponer_peso`).
- `editar`, `anadir_serie`, `quitar_serie`, `cambiar_tipo`, `poner_nota`: cada una persiste.
- `guardar_ejercicio`: una fila por (fecha, ejercicio) con `store.replace_workout`; sin series hechas,
  `store.delete_workout_on`.
- `ir_a` / `siguiente` / `anterior`: **nunca se bloquean**.
- Borrador: `guardar_borrador` / `cargar_borrador` (pref `SESION_PREF = "sesion_v2"`, caduca a las
  16 h y si cambió la rutina). Está en `workout_draft.EPHEMERAL_PREF_KEYS`: no viaja en las copias.
- `cerrar` (terminar) y `descartar`: este borra lo marcado en la sesión y **restaura `previas`**,
  cada una en su día (`previa["fecha"]`), aunque la sesión se haya movido.
- `mover_fecha`: pasa la sesión a otro día. Si ese día ya tiene alguno de sus ejercicios, `FechaOcupada` y no
  toca nada (hasta la 1.3.0 los borraba). Escribe el día nuevo antes de limpiar el viejo.
- `sustitutos` / `sustituir`: otro ejercicio para el mismo músculo, solo en esta sesión. Lo ya marcado se queda y el
  sustituto entra detrás. Solo se ofrecen ejercicios con dibujo.
- `anadir_calentamiento`, `record_de_serie`, `records_de_sesion`, y `motivo` (por qué se propone ese peso).
- `olvidar`: lo llama Historial al borrar algo con la sesión abierta, para que no vuelva al marcar otra serie.
- **Una operación nueva que escriba en `entrenos` se añade a `tests/test_uso_al_azar.py`**, que comprueba tras cada
  toque que no se pierde ni una serie.
- `anadir_ejercicio`: si ese ejercicio ya tiene fila hoy, la retoma igual que `nueva_sesion`.
- Qué toca: `fase_actual` (la fijada en `fase_manual`, si no la del calendario), `dia_siguiente`
  (el que sigue al último entrenado de la fase), `hecho_hoy` (el día de la fase ya entrenado hoy).

## La tabla `entrenos`

Una fila por ejercicio y fecha: `fecha`, `ejercicio`, `grupo`, `fase`, `series`, `nota`.

- `ejercicio` = `exercises.exercise_key(raw)`: quita `[esquema]`, etiquetas y `*`. **No se toca**:
  275 cadenas de rutina se juntan en 100 claves y eso *es* el progreso (`tests/test_exercise_key.py`).
- `grupo` = `TrainingDay.name` en inglés; lo visible sale de `nombres_es.dia()`.
- `series` = `[{"weight": float, "reps": int, "type"?: "warmup|dropset|failure", "rir"?: int}]`.
  `type` y `rir` son opcionales; un calentamiento no suma volumen ni récords. Quien lee una serie tolera
  claves que no conoce, y la base las devuelve tal cual (copias de otras versiones).
- Peso corporal = `weight: 0`; se reabre con el campo vacío.

## `storage.py`

- `save_workout()` **siempre inserta**; lo repetible usa `replace_workout()`.
- `get_all()` (de la más reciente a la más antigua), `get_workouts_on(fecha)`, `get_streak()`,
  `get_pref` / `set_pref`.
- Columnas nuevas: `create_all()` no las añade; `add_missing_columns()` solo las que admiten nulo. En
  el móvil no hay consola para migrar a mano.
- Las tablas de la app vieja (peso, medidas, fotos, nutrición, coach) **siguen declaradas**: están en
  las bases y en las copias de la gente. No se borran sin preguntar.

## Copias

`backup.py` exporta e importa todas las tablas a JSON (`export_all` / `import_all(wipe=True)`).
Ajustes → «Guardar copia» escribe en `Download/`; «Restaurar copia» usa el FilePicker. Una pref con un
secreto va en `storage.SECRET_PREF_KEYS` o viaja en la copia.

## Antes de cambiar algo aquí

Un test en `tests/test_sesion.py` que reproduzca el caso, el arreglo, `make check`, y el recorrido del
emulador que lo toca (marcar, salir, matar la app, volver, terminar, descartar).
