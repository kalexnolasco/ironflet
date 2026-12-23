# ¿Qué máquina es? · diseño

> **Dueño:** Alex Nolasco · **Fecha:** 2026-12-23 · **Estado:** aprobado por Alex («vamos con tu recomendación»)

## Qué y por qué

En el gimnasio hay máquinas que no conoces. Alex: «agregar la opción de pasarle una foto de la máquina … y diga los
ejercicios que se pueden hacer». Haces la foto, la app propone qué máquina es y enseña sus ejercicios.

## Caminos mirados

| Camino | A favor | En contra |
|---|---|---|
| Solo una lista con dibujos | Gratis, sin Internet | No es lo que se pidió |
| **Foto con IA y la lista detrás (elegido)** | Rápido; sin clave o sin cobertura sigue sirviendo | Cada uno pone su clave |
| Un modelo dentro del móvil | Sin Internet ni clave | No hay fotos con las que enseñarlo; engorda el APK |
| Un servidor con la clave de Alex | Nada que configurar | Lo paga Alex y cualquiera puede abusar |

## Reglas

- La IA solo elige **identificadores de `maquinas.py`**. Los ejercicios salen del catálogo, nunca de la IA.
- Propone hasta 3 y **decide la persona**. Si no reconoce ninguna, queda la lista.
- La clave de OpenRouter es de cada uno, va en `agent_openrouter_key` (ya excluida de las copias) y no se pinta.
- Se avisa de que la foto sale del móvil **antes** de la primera. La app no la guarda: se borra al leerla.
- No toca planes, historial ni `exercise_key()`.
- Fuera de esto: máquinas inventadas por la IA, guardar fotos, reconocer pesas sueltas.

## Piezas

1. `maquinas.py`: las máquinas, con sus otros nombres, cómo reconocerlas y sus ejercicios; búsqueda; «mi gimnasio»
   (preferencia `mis_maquinas`, lista de ids).
2. `foto_maquina.py`: pedir la foto a Android, recogerla y preguntar a la IA. Sin Flet, para probarlo solo.
3. `FotoActivity.kt`: abre la cámara o la galería, endereza y encoge la foto (1024 px) y la deja en la caché.
   Python la llama con `launch_url("ironflet-foto://camara")`: sin sondeo en Dart ni permiso de cámara.
4. `pantallas/maquinas.py`: la pantalla. Se entra desde Hoy y desde «Añadir un ejercicio».
5. Ajustes: poner o quitar la clave.

## Cómo se comprueba

Tests de las tres piezas de Python con la IA simulada, y el recorrido en el emulador (cámara, galería, cancelar, sin
clave). Acertar con fotos reales de un gimnasio gasta créditos: necesita el sí de Alex.
