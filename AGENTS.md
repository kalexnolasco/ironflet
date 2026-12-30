# AGENTS.md · IronFlet

> **Dueño:** Alex Nolasco · **Última revisión:** 2026-12-13

Lo que el código no cuenta. Claude Code lee este fichero: **no crees un `CLAUDE.md`** (en este
repo, uno lo taparía; el hook de inicio avisa si aparece). Las skills están en `docs/agents/`
(`.claude/skills` apunta ahí), los agentes en `.claude/agents/`, los hooks en `.claude/hooks/`.

## Qué es y para quién

IronFlet es una app de Android **para entrenar en el gimnasio y nada más**: eliges rutina, te dice
qué día toca, marcas cada serie y queda en tu historial. Gratis, sin anuncios, sin cuenta, sin nube.
Alex: «quiero que sirva para el nivel mundial, pero por ahora solo en español, todo». Así que:

- **Todo en español**: la interfaz, los mensajes, los commits de cuerpo, la documentación, las skills.
- **Para cualquiera**: nada que dependa de Alex (sus datos, sus claves, su cuenta) dentro de la app.
- **Preparada para otros idiomas, sin tenerlos**: lo guardado va en inglés y lo visible en español
  (`nombres_es.py`). Cómo entraría otro idioma: skill `ironflet-idioma`.

Python + **Flet 0.28**, empaquetada con `flet build apk`. Un SQLite en el móvil.

## Preparar y probar

```bash
make deps     # uv sync --group dev
make check    # ruff + pytest, lo mismo que CI
make run      # la app en el escritorio (solo para desarrollar)
make apk      # rm -rf build && flet build apk (las tres ABI)
```

- Tests: `.venv/bin/python -m pytest -q -p no:cacheprovider` (más de 1500; uno se salta a propósito).
- Lint: `.venv/bin/ruff check .` y `.venv/bin/ruff format --check .`.
- El shebang de `.venv/bin/flet` puede quedar viejo: `.venv/bin/python .venv/bin/flet build apk --arch arm64-v8a`.
- Emulador (AVD `free-english-test`, x86_64): `--arch x86_64`, y `scripts/emulador/` (skill `ironflet-emulador`).
- Un cambio que se ve en la app se prueba **en el emulador como un usuario** antes de darlo por hecho:
  los tests de 1.0 pasaban y el emulador encontró cinco fallos (reloj invisible en oscuro, Hoy repitiendo
  el día hecho, «Descartar» borrando un entreno terminado…). Agente `ironflet-probador`.

## Arquitectura

| Pieza | Dónde | Skill |
|---|---|---|
| Navegación y barra de pestañas | `main.py` (`App`) | `ironflet-pantallas` |
| Pantallas Hoy, Plan, Historial, Ajustes, Entreno | `pantallas/` | `ironflet-pantallas` |
| Estilo (paletas, letra, piezas) | `theme.py`, `assets/fonts/` | `ironflet-pantallas` |
| La sesión de entreno (cada ✓ guarda) | `sesion.py` | `ironflet-datos` |
| Discos por lado y calentamiento | `barra.py` (la cuenta, en `gym_tools.py`) | `ironflet-datos` |
| Sustitutos de un ejercicio | `substitutions.py`, `sesion.sustituir` | `ironflet-datos` |
| Mi cuerpo: peso, IMC, estatura, edad | `cuerpo.py` (las cuentas), `pantallas/cuerpo.py` | `ironflet-pantallas` |
| Máquinas y los ejercicios de cada una | `maquinas.py` (la lista), `pantallas/maquinas.py` | `ironflet-pantallas` |
| Base, historial, copias | `storage.py`, `backup.py`, `analytics.py` | `ironflet-datos` |
| Rutinas, ejercicios, técnica, clips, vídeos | `data.py`, `catalogo.py`, `nombres_es.py`, `tecnica.py`, `movimiento.py`, `videos_tiktok.py` | `ironflet-rutinas` |
| Ficha del ejercicio | `views/exercise_dialog.py` | `ironflet-rutinas` |
| Plantilla Android | `build_template/` | `ironflet-release` |

La regla de 1.0: **marcar una serie la escribe en el historial al momento** (`sesion.marcar` →
`store.replace_workout`). Moverse entre ejercicios nunca se bloquea. El borrador (`sesion_v2`) solo
guarda lo tecleado y dónde ibas. Las pantallas se repintan enteras solo al llegar; lo pequeño actualiza
su control.

## Estilo

El de los **vídeos de TikTok de Alex** (`~/Documents/20-Areas/Personal/tiktok/estilo/ESTILO.md`), llevado
a la app (Alex, 2026-12-14: verde, no el turquesa de sus presentaciones): hoja `#f3f4f1` y tinta `#0b0f0c`,
marcos de tinta sin sombras, verde `#0b7a3e` para la marca, lo hecho y lo que avanza, amarillo señal
`#f7c948` para lo que toca ahora. Bricolage Grotesque y Martian Mono. Claro (`PAPEL`) y oscuro (`TINTA`).
Ninguna pantalla escribe un color: todo por `C`.

## Nunca sin preguntar a Alex

- **Subir**: `git push`, una release o un fichero a GitHub (el repo es público). Los commits son locales.
- **Gastar**: créditos de OpenRouter (clips, voces) u otro servicio de pago.
- **Publicar**: TikTok lo publica Alex desde su móvil.
- **Cambiar el contrato de datos**: `exercise_key()`, `entrenos.grupo = TrainingDay.name`, borrar o
  renombrar tablas o columnas (están en las copias de seguridad de la gente).
- **Quitar una función** que alguien usa, o meter una que no sea entrenar.

## Commits

`:emoji: [TIPO] Asunto` (en español, como el historial del repo), cuerpo corto, **solo tus rutas**
(`git commit -m … -- <rutas>`), nunca `--no-verify`, **sin trailer de IA** (`Co-Authored-By`), con el
correo personal de Alex. Rama de trabajo actual: `feature/rir`; `main` es la 0.1.0 publicada.

## Trampas

1. **Tocar `exercise_key()`.** El historial se parte en dos sin un error. `tests/test_exercise_key.py` lo congela.
2. **Pintar un nombre de ejercicio o día sin `nombres_es`**, o guardar el traducido.
3. **`save_workout()` siempre inserta.** Todo lo que se puede repetir usa `replace_workout()`.
4. **Volver a un día con filas y reescribirlas sin cargarlas.** La sesión precarga series y nota y guarda
   `previas` para que «Descartar» lo deje como estaba; `anadir_ejercicio` hace lo mismo.
5. **Reutilizar un control entre repintados.** Flet deja sin página a lo que se retira, aunque el árbol nuevo lo
   lleve: su `update()` falla en silencio (el reloj se congelaba en el segundo ejercicio) y además se queda con el
   color del tema viejo. Créalo en `build()`. Un `MagicMock` de página no lo ve: `tests/test_flet_de_verdad.py`.
6. **Un hex en una pantalla.** Todo por `C`; `tests/test_theme.py` los busca.
7. **Texto claro sobre fondo de «señal»**: usa `on_signal`. `tests/test_pantallas.py` mide el contraste de
   cada pantalla y diálogo en los dos temas.
8. **Una columna nueva `NOT NULL`.** `add_missing_columns()` solo añade las que admiten nulo.
9. **`flet build apk` con dos ABI.** Una o las tres; con dos, la segunda arranca sin módulos.
10. **Una dependencia compilada** sin rueda `android_24_arm64_v8a` en pypi.flet.dev.
11. **`wrap=True` dentro de una `Row`** no envuelve; **`expand=True` en hijo directo de `Column`** estira en vertical.
12. **`image_for()` en una pantalla**: en la APK no resuelve; `image_props()` / `clip_props()`.
13. **Un recurso Android que solo nombra Dart** lo borra el *resource shrinker* (`res/raw/keep.xml`).
14. **Reconstruir el entreno en cada toque**: era lo que lo bloqueaba.
15. **`asyncio.get_event_loop().time()` en un manejador**: Flet los corre en otros hilos; `time.monotonic()`.
16. **Algo que no es la app dentro del APK.** `[tool.flet] app.exclude` compara rutas exactas: una carpeta
    nueva en la raíz (como `dist/`, donde se dejan las APK) se empaqueta entera si no se añade ahí.
17. **`uiautomator dump` con el reloj del entreno en marcha** no termina y deja el volcado anterior: en el
    entreno, coordenadas o captura, no `toca.sh`.

18. **Una foto o una IA para reconocer máquinas.** Se hizo y Alex la quitó antes de publicarla (2026-12-26): la
    máquina se elige en la lista. Para añadir otra, una entrada en `maquinas.py`.

## Skills y agentes

| Skill | Para |
|---|---|
| `ironflet` | Por dónde empezar; a qué skill ir |
| `ironflet-pantallas` | Crear o cambiar una pantalla, el estilo, las piezas de `theme.py` |
| `ironflet-datos` | La sesión, el historial, el borrador, las copias, la base |
| `ironflet-rutinas` | Rutinas, ejercicios, nombres en español, técnica, clips, vídeos de TikTok |
| `ironflet-emulador` | Compilar, instalar y probar en el emulador como un usuario |
| `ironflet-release` | Versión, CHANGELOG, APK, release en GitHub |
| `ironflet-idioma` | Todo en español hoy; cómo entraría otro idioma |

| Agente | Para |
|---|---|
| `ironflet-revisor` | Revisar un cambio contra este fichero antes del commit |
| `ironflet-probador` | Recorrer la app en el emulador como un usuario y contar lo que falla |
| `ironflet-rutinas-revisor` | Revisar una rutina o un ejercicio nuevo contra el contrato de datos |

## Documentación

Todo en español. Este fichero, `README.md` (para quien instala), `CHANGELOG.md` (Keep a Changelog),
`CONTRIBUTING.md` y las skills. Un cambio actualiza en el mismo commit lo que deja de ser verdad.
