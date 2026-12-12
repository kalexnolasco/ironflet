# CLAUDE.md

Guía para Claude Code en este repositorio.

## Proyecto

IronFlet es una app de Android para **entrenar en el gimnasio y nada más**:
eliges rutina, la app te dice qué día toca, marcas cada serie y queda en tu
historial. Toda la interfaz está en español. Python + **Flet 0.28** (`flet>=0.25,<0.30`),
empaquetada con `flet build apk`. Una base SQLite en el móvil; sin cuentas, sin nube.

**1.0 (2026-12-12) es una reescritura de la interfaz.** Alex: «sigue teniendo todo
el estilo antiguo… sigo viendo cosas de nutrición… solo entrenar… mis amigos se
quejan de que el historial no se guarda bien, a veces no pueden pasar al siguiente
ejercicio, se bloquea… dale una lavada total de cara». Se reprodujo en el emulador
(40 kg × 12, Siguiente, «0 en el registro») y la causa era el diseño de la pantalla
de entreno: series en un borrador hasta pulsar Guardar en cada ejercicio, sugerencias
que no contaban sin «confirmar», un ejercicio guardado que ya no admitía otra serie,
y 6.300 líneas de vista reconstruidas en cada toque.

Fuera en 1.0, y no se vuelven a meter sin preguntar: el coach con IA (OpenRouter),
peso corporal y medidas, fotos de progreso, Google Calendar, recordatorios y
notificaciones, el widget, el cuerpo 3D, guías de nutrición, calorías y proteína.
Las **tablas** de todo eso siguen declaradas (`storage.py`, `nutrition.py`,
`routine_builder.py`) porque están vivas en la base de quien ya usaba la app y
`backup.py` las exporta e importa: quitarlas haría que una copia vieja no se pudiera
restaurar.

## Comandos

```bash
make deps     # uv sync --group dev
make check    # lint + test, lo mismo que CI
make test     # .venv/bin/python -m pytest -q
make run      # la app en el escritorio contra el SQLite local (solo desarrollo)
make apk      # rm -rf build && flet build apk (las tres ABI)
```

El shebang de `.venv/bin/flet` puede quedar viejo si se mueve la carpeta: entonces
`.venv/bin/python .venv/bin/flet build apk --arch arm64-v8a`.

Para el **emulador** (`free-english-test`, x86_64): `flet build apk --arch x86_64`,
`adb install -r build/apk/app-release.apk`, y probar con `adb shell input tap/text`
y `adb exec-out screencap -p`. Una sola ABI o las tres, nunca dos (trampa 7).

## Arquitectura

### Pantallas — `main.py` + `pantallas/`

`main.App` es toda la navegación: cuatro pestañas (`hoy`, `plan`, `historial`,
`ajustes`) en una barra propia, y `entreno` a pantalla completa. `app.ir(nombre)`,
`app.refrescar()`, `app.empezar(fase, dia_idx)`, `app.cambiar_rutina(rid)`,
`app.cambiar_tema(nombre)`. Si al arrancar hay un entreno en curso, se abre en él.

Cada pantalla es una clase con `build()`, `al_mostrar()`, `atras() -> bool` y,
opcional, `oculta_barra()` / `al_salir()`. `build()` pinta desde el estado de la
instancia. **Se repinta entera solo al llegar o con `app.refrescar()`**; lo pequeño
(una serie marcada, el reloj, el descanso) actualiza su control con `.update()`.
Volver a reconstruir la pantalla en cada toque es lo que la hacía ir a tirones.

- `pantallas/hoy.py` — qué toca hoy (`sesion.dia_siguiente`), empezar, la semana.
- `pantallas/entreno.py` — un ejercicio cada vez; filas con peso × reps y ✓; descanso
  automático; lista de ejercicios para saltar; añadir ejercicio; nota; cambiar fecha;
  terminar o descartar.
- `pantallas/plan.py` — fases, días y ejercicios; «Estoy en esta fase»; entrenar
  cualquier día; ficha del ejercicio.
- `pantallas/historial.py` — por días (desplegable, borrar un ejercicio) y por
  ejercicio (récords, 1RM estimado por sesión).
- `pantallas/ajustes.py` — rutina, tema claro/oscuro, copia de seguridad, TikTok.
- `pantallas/comun.py` — `aviso()` (SnackBar), `confirmar()`, `cabecera()`, `vacio()`.
- `views/exercise_dialog.py` — la ficha (clip, «La clave», paso a paso).
- `views/shared_ui.py` — `plural()`, `dialog_width()` / `dialog_height()`.

### La sesión — `sesion.py` (el corazón de 1.0)

Sin Flet. La regla: **marcar una serie la escribe en el historial, al momento.**

- `marcar()` / `editar()` / `quitar_serie()` / `cambiar_tipo()` / `poner_nota()`
  llaman a `guardar_ejercicio()`, que hace `store.replace_workout()` con las series
  hechas de ese ejercicio (una fila por fecha y ejercicio) o `delete_workout_on()`
  si ya no queda ninguna.
- Lo sugerido (`peso_sug`, `reps_sug`, de `progression` y `session_plan`, o de la
  última vez) es una **pista**: se ve como hint, y si marcas con el campo vacío se
  copia. Nada llega al historial sin un ✓. Sin reps ni sugeridas → `SerieInvalida`.
- `ir_a()` / `siguiente()` / `anterior()` nunca se bloquean.
- El borrador (`SESION_PREF = "sesion_v2"`, caduca a las 16 h) solo guarda lo
  tecleado y en qué ejercicio ibas; está en `workout_draft.EPHEMERAL_PREF_KEYS`
  para que no viaje en las copias.
- Abrir un día que ya tiene filas hoy las carga como series hechas: la sesión es
  la verdad del día y no duplica.
- `fase_actual()` = la fijada a mano (`fase_manual`), si no la del calendario
  (`program_week`), si no la primera. `dia_siguiente()` = el que sigue al último
  entrenado de esa fase.

### Estilo — `theme.py`

El de los vídeos de @alex.nolasc (`~/Documents/20-Areas/Personal/tiktok/estilo/ESTILO.md`):
hoja `#f3f4f1`, tinta `#0b0f0c`, marcos de tinta de 2 px con esquinas de 10, sin
sombras ni degradados; verde `#0b7a3e` para lo hecho y lo que avanza; amarillo
señal `#f7c948` para lo que toca ahora. Letra: Bricolage Grotesque (`TITULO`,
`TEXTO`) y Martian Mono (`MONO`, `MONO_B`) para lo medido, en `assets/fonts/`
(estáticas, sacadas de las variables de los vídeos; OFL).

Paletas `PAPEL` (por defecto) y `TINTA` (oscura). **Ninguna pantalla escribe un
hex**: todo pasa por `C`, que lee la paleta activa al pintar.
`tests/test_theme.py` recalcula el contraste AA y busca hex en `pantallas/`.
Piezas: `titulo`, `texto`, `mono`, `etiqueta`, `card`, `pildora`, `boton(tipo=verde|señal|tinta|hueco|peligro)`,
`icono_boton`, `logo`.

Logo: `assets/icon.png` («IF» en papel sobre el verde, barra amarilla), fondo
adaptativo verde en `pyproject.toml`; `assets/splash.png`.

### Datos

`storage.py`: SQLAlchemy sobre un SQLite (`entrenos` es lo que importa: una fila
por ejercicio y fecha, `series` JSON `[{"weight", "reps", "type"?, "rir"?}]`,
`grupo` = `TrainingDay.name`). `analytics.py` es la única implementación de las
métricas. `data.py` tiene las 8 rutinas; `routine_builder.py` carga las que el
usuario guardó en versiones anteriores (ya no hay editor en 1.0).
`backup.py` exporta e importa las catorce tablas.

Lo que se guarda es inglés, lo que se ve es español (`nombres_es.py`), nadie
traduce al revés: `exercise_key()` y `TrainingDay.name` son la clave del historial.

### Imágenes y clips

Los 70 ejercicios de las rutinas tienen clip en movimiento **dentro de la APK**
(`assets/movimiento/<slug>.webp`, `movimiento.clip_props`, base64). Las fotos del
resto salen de `exercise_images.image_props(key, thumb=True)` (descarga en tiempo
de ejecución). `tecnica.py` es «La clave» en español; la usan también los vídeos.
`videos_tiktok.VIDEOS` enlaza cada día publicado a su vídeo.

## Trampas

1. **Tocar `exercise_key()`.** El historial se parte en dos sin un error.
   `tests/test_exercise_key.py` lo congela.
2. **Suponer que una serie trae `type` o `rir`.** Son opcionales; ausente = normal.
   Un calentamiento (`warmup`) no suma volumen ni récords.
3. **Pintar un nombre de ejercicio o de día sin `nombres_es`** (o guardar el
   traducido: eso parte el historial).
4. **`save_workout()` siempre inserta.** Todo lo que se puede volver a enviar usa
   `replace_workout()`; la sesión lo hace por diseño.
5. **Un hex en una pantalla**, o una constante de color a nivel de módulo: se salta
   el modo oscuro.
6. **Una columna nueva `NOT NULL`.** `create_all()` no añade columnas;
   `add_missing_columns()` solo añade las que admiten nulo. En el móvil no hay consola.
7. **`target_arch` con dos ABI.** serious_python empaqueta site-packages solo para la
   primera: la segunda arranca sin módulos. Tres o una.
8. **Una dependencia con código compilado en `[project] dependencies`.** Se instala
   en la APK contra pypi.flet.dev; mirar antes que haya rueda `android_24_arm64_v8a`.
9. **`wrap=True` dentro de una `Row`** no envuelve (ancho infinito): `expand=True` en
   el hijo o ponerlo en una `Column`. Y **`expand=True` en un hijo directo de una
   `Column`** lo estira en vertical.
10. **`image_for()` en una pantalla.** En la APK no resuelve: `image_props()` /
    `clip_props()`. Y una miniatura sin `cache_width`/`cache_height` decodifica la
    foto entera.
11. **Un recurso de Android que solo nombra Dart** lo borra el *resource shrinker*
    (`android/app/src/main/res/raw/keep.xml`).
12. **Una pref con un secreto fuera de `storage.SECRET_PREF_KEYS`** viaja en la copia.
13. **Reconstruir la pantalla de entreno en cada toque.** Es lo que la bloqueaba.
    Actualiza el control que cambia.
14. **Un reloj con `asyncio.get_event_loop().time()` desde un manejador.** Los
    manejadores de Flet corren en otros hilos: `time.monotonic()`.

## Tests

`.venv/bin/python -m pytest -q` — unos 1380 tests, un salto (red, opt-in). Los de
1.0: `test_sesion.py` (cada ✓ guarda, moverse nunca se bloquea, borrador, qué día
toca) y `test_pantallas.py` (cada pantalla con cada rutina, cada día de cada fase
entrenable, el flujo de un usuario de punta a punta, nada de la app vieja asoma).
`tests/conftest.py` da a cada proceso su propio SQLite.
