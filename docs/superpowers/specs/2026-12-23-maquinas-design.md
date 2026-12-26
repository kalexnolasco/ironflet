# Máquinas · diseño

> **Dueño:** Alex Nolasco · **Fecha:** 2026-12-23, cambiado el 2026-12-26 · **Estado:** pedido por Alex

## Qué y por qué

En el gimnasio hay máquinas que no conoces. Una sección con todas: eliges una y ves los ejercicios que se hacen en ella.

El primer diseño reconocía la máquina por una foto con IA. Se llegó a hacer y Alex la quitó antes de publicarla: sus
amigos del gimnasio prefieren elegirla en una lista. «Lo mejor es poder una sección de máquinas, seleccionar la máquina
y ver todos los ejercicios».

## Reglas

- Sin foto, sin IA, sin clave y sin Internet.
- Los ejercicios salen del catálogo, con su clave de siempre (`exercise_key`): no se abre un historial suelto.
- No toca planes ni historial.

## Piezas

1. `maquinas.py`: las máquinas, sus otros nombres, cómo reconocerlas y sus ejercicios; búsqueda; «mi gimnasio»
   (preferencia `mis_maquinas`, lista de ids). Añadir una máquina es añadir una entrada.
2. `pantallas/maquinas.py`: la pestaña. También se llega desde «Añadir ejercicio», y entonces «atrás» vuelve al entreno.
