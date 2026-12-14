# Contribuir a IronFlet

Gracias por el interés. IronFlet es una app gratuita de Android para entrenar en el gimnasio, y por
ahora está toda en español.

## Lo que hay que leer

- [AGENTS.md](AGENTS.md): qué es la app, la arquitectura, el estilo, lo que no se toca sin preguntar
  y las trampas conocidas. Vale igual para personas que para agentes.
- [docs/agents/](docs/agents/): una guía por área (pantallas, datos, rutinas, emulador, versión,
  idioma). Empieza por `ironflet/SKILL.md`.

## Preparar

```bash
git clone https://github.com/kalexnolasco/ironflet
cd ironflet
make deps                        # uv sync --group dev
uv run pre-commit install        # lint y formato antes de cada commit
```

No hay nada que levantar: la app guarda en un SQLite y los tests crean el suyo en un temporal.

## Flujo de trabajo

1. Una rama desde `feature/rir` (hoy la de trabajo; `main` es la 0.1.0 publicada).
2. El cambio y su test.
3. `make check` (ruff + pytest, lo mismo que CI).
4. Si se ve en la app, pruébalo en el emulador como un usuario: guía `ironflet-emulador`.
5. Una línea en `CHANGELOG.md` bajo `[Sin publicar]`, y la documentación que el cambio deje vieja.
6. Commit con formato `:emoji: [TIPO] asunto`, en español, solo con tus ficheros.

## Reportar un fallo

Usa la plantilla de la pestaña Issues: versión (Ajustes, abajo del todo), móvil, pasos para
reproducirlo y, si puedes, una captura.

## Créditos y licencias de terceros

- **Fotos e instrucciones de ejercicios**: [Free Exercise DB](https://github.com/yuhonas/free-exercise-db),
  Unlicense / dominio público.
- **Rutinas**: programas publicados transcritos como datos (series × reps + ejercicios); la de
  CambiaTuFísico sigue la clasificación pública de [cambiatufisico.com](https://www.cambiatufisico.com).
  Los textos de la app son originales.
- **Letras**: Bricolage Grotesque y Martian Mono, SIL Open Font License (`assets/fonts/`).

## Licencia de tus aportaciones

Al abrir un PR aceptas que tu contribución se licencie bajo MIT, igual que el resto del proyecto.
