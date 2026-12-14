---
name: ironflet
description: "Centro de IronFlet, la app gratuita de Android para entrenar en el gimnasio (Python + Flet 0.28, SQLite en el móvil, todo en español): qué es, dónde está cada pieza, qué no se toca sin preguntar a Alex (subir a GitHub, gastar OpenRouter, publicar en TikTok, el contrato de datos) y a qué skill o agente ir. Úsala para «¿por dónde empiezo?», «¿dónde está X en IronFlet?», «¿qué puedo tocar?», «¿qué skill cubre…?», o antes de cualquier cambio en el repo ironflet."
when_to_use: "Una tarea en el repo ironflet cuando no está claro qué skill aplica, o antes de algo que suba, gaste o cambie datos guardados."
---

# IronFlet · centro

> **Dueño:** Alex Nolasco · **Última revisión:** 2026-12-13

`AGENTS.md` en la raíz manda sobre esta página. Esta solo enruta: no guarda cifras que caducan
(versiones, número de tests): mídelas.

## Qué es

Una app para el gimnasio y nada más: Hoy (qué toca), Entreno (marcar series), Plan (la rutina),
Historial (progreso) y Ajustes (rutina, tema, copias). Gratis y para cualquiera; por ahora, todo en
español. Cada ✓ guarda la serie en el historial al momento.

## A qué skill ir

| Si vas a… | Skill |
|---|---|
| Cambiar cómo se ve algo, una pantalla, un botón, un color | `ironflet-pantallas` |
| Tocar la sesión, el historial, el borrador, las copias, la base | `ironflet-datos` |
| Añadir o cambiar una rutina, un ejercicio, su técnica, su clip, su vídeo | `ironflet-rutinas` |
| Ver el cambio funcionando, reproducir una queja | `ironflet-emulador` |
| Sacar una versión, compilar el APK para el móvil, subir una release | `ironflet-release` |
| Escribir textos, pensar en otros idiomas | `ironflet-idioma` |

## Agentes

- `ironflet-revisor`: antes de cada commit, revisa el cambio contra `AGENTS.md`.
- `ironflet-probador`: recorre la app en el emulador como un usuario y cuenta lo que falla.
- `ironflet-rutinas-revisor`: revisa una rutina o un ejercicio nuevo contra el contrato de datos.

## Lo que nunca se hace sin el sí de Alex en la conversación

`git push`, releases o subidas a GitHub (repo público); gastar créditos de OpenRouter; publicar en
TikTok (lo hace él); cambiar `exercise_key()` o el esquema de la base; quitar una función o meter una
que no sea entrenar. El hook `.claude/hooks/guardia.py` pregunta o bloquea los comandos que lo harían.

## Flujo de un cambio

1. Lee `AGENTS.md` y la skill del área.
2. Cambia el código y su test (`tests/test_sesion.py`, `tests/test_pantallas.py`…).
3. `make check`.
4. Si se ve en la app: compila x86_64 y pruébalo en el emulador (`ironflet-emulador`).
5. `CHANGELOG.md` bajo `[Sin publicar]`, y la doc que el cambio deje vieja.
6. Agente `ironflet-revisor`, y commit local con solo tus rutas.
