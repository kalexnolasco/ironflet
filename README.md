# IronFlet — entrena con tu rutina

<div align="center">

![Versión](https://img.shields.io/badge/versión-1.0.0-0b7a3e?style=for-the-badge)
![Android](https://img.shields.io/badge/Android-APK-0b0f0c?style=for-the-badge&logo=android&logoColor=white)
![Gratis](https://img.shields.io/badge/gratis-sin%20anuncios-f7c948?style=for-the-badge)
![Idioma](https://img.shields.io/badge/interfaz-español-0b7a3e?style=for-the-badge)

**Una app para el gimnasio y nada más. Te dice qué toca hoy, marcas cada serie
con un toque y queda guardada al momento. Gratis, sin cuenta, sin nube: tus
datos viven en tu móvil.**

</div>

---

## Qué hace

1. **Hoy** — la app sabe qué día de tu rutina toca (el siguiente al último que
   hiciste) y lo empiezas con un botón. Debajo, tu semana: qué días entrenaste,
   cuántas semanas seguidas llevas y cuánto has levantado.
2. **Entreno** — un ejercicio cada vez, con su dibujo en movimiento y «la clave»
   de la técnica en español. Cada serie es peso × repeticiones y un ✓: al
   marcarla **ya está en tu historial**. La app te propone el peso (según lo que
   hiciste la última vez) y si lo dejas tal cual, marcar es un solo toque. Pasa
   al siguiente cuando quieras, o salta a cualquiera desde la lista. Descanso
   automático al marcar, con ±15 s y saltar. Con barra, te dice qué discos van
   en cada lado y te prepara el calentamiento. ¿La máquina está ocupada? Cambia
   el ejercicio por otro para el mismo músculo, solo por hoy. Y si bates tu
   marca, te avisa.
3. **Plan** — tu rutina entera, fase a fase: series, descansos, los días y sus
   ejercicios. Entrena cualquier día desde aquí y mira su vídeo en TikTok.
4. **Historial** — por días o por ejercicio, con tu récord de peso, el 1RM
   estimado y su gráfica. En **Mi cuerpo**, tu peso, IMC, estatura y edad, con el
   historial de peso y las medidas de cintura y cadera. Todo se queda en tu móvil.
5. **Máquinas** — elige una máquina del gimnasio y mira todos los ejercicios que se
   hacen en ella. Hay 39, con buscador y sin Internet; marca las de tu gimnasio y
   quedan arriba.
6. **Ajustes** — ocho planes nuestros, uno por perfil (más abajo), modo
   claro u oscuro, y copia de seguridad para pasar tus datos a otro móvil.

## Instalar

Descarga el APK de [Releases](https://github.com/kalexnolasco/ironflet/releases)
desde el móvil y ábrelo (Android te pedirá permitir instalar desde el navegador).

## La web y los planes

[gym.kalexnolasco.com](https://gym.kalexnolasco.com) enseña los ocho planes de IronFlet (`planes.py`), uno por
perfil: empezar desde cero, ganar músculo (intermedio y avanzado), Super Saiyajin, fuerza, perder grasa sin
perder músculo y poco tiempo. Son nuestros, con sus tablas completas, y la app los lleva delante del resto de rutinas. `web/generar.py`
hace la web con los mismos datos (`python3 web/generar.py` la deja en `web/_site/`) y el flujo `Web` la publica en
GitHub Pages en cada cambio de `main`. Cada ejercicio se ve con nuestro dibujo en movimiento, el mismo que en la app. La
portada lleva una sentadilla en 3D con nuestro maniquí (`web/sentadilla-3d.webp`), hecha con Blender a partir de un
cuerpo de MakeHuman (CC0).

La web tiene además dos secciones (`web/secciones.py`):

- **Ejercicios**: la técnica de 74 ejercicios, por grupo y por músculo (`web/ejercicios.json`), cada una con su dibujo
  animado en dos vistas (`web/dibujos/`, con su `LEEME.md`). La app lleva los mismos (`scripts/dibujos_app.py`). Los planes enlazan a estas fichas (`assets/dibujos/claves.json`).
  Las que Alex ya ha aprobado llevan vídeo: `web/videos/<id>.mp4` y su primera imagen, `<id>.webp`.
- **Mi evolución**: el registro de entrenos de Alex (`web/evolucion.json`). Sus fotos pasan antes por
  `web/foto_evolucion.py`, que les quita los metadatos, como el lugar donde se hicieron.

El plan **Super Saiyajin** (5 días, 12 semanas) lleva además una guía de comida por kilo de peso (`web/nutricion.py`), solo
en la web: la app no lleva nutrición.

## Vídeos

Cada día de la rutina CambiaTuFísico tiene su vídeo con la técnica en
[TikTok @alex.nolasc](https://www.tiktok.com/@alex.nolasc).

## Desarrollo

Python + [Flet](https://flet.dev) 0.28, una base SQLite.

```bash
make deps    # uv sync --group dev
make check   # ruff + pytest
make run     # la app en el escritorio
make apk     # el APK de Android
```

La guía técnica (arquitectura, estilo y trampas conocidas) está en
[AGENTS.md](AGENTS.md), con sus skills en `docs/agents/`; los cambios, en [CHANGELOG.md](CHANGELOG.md).

Los dibujos de los ejercicios son nuestros (`scripts/dibujar_ejercicios.py`); no hay fotos de terceros. El catálogo
de 875 ejercicios usa los datos de [Free Exercise DB](https://github.com/yuhonas/free-exercise-db) (Unlicense), no sus
fotos. Letras Bricolage Grotesque y Martian Mono (OFL).

Licencia MIT.
