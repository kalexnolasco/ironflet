---
name: ironflet-emulador
description: "Probar IronFlet en el emulador de Android como lo usaría una persona: compilar el APK x86_64, instalarlo encima conservando los datos, capturar y tocar con scripts/emulador (arrancar, instalar, captura, toca, etiquetas), el recorrido de usuario que hay que pasar antes de dar un cambio por bueno (empezar, marcar, siguiente, salir y volver, matar la app, terminar, descartar, historial, plan, ajustes, los dos temas) y las trampas del emulador (uiautomator con el reloj en marcha, coordenadas al doble de la captura, APK release sin run-as). Úsala para «pruébalo en el emulador», «reproduce lo que dicen mis amigos», «haz pruebas como un usuario», «¿funciona de verdad?»."
when_to_use: "Después de un cambio que se ve en la app, antes de darlo por hecho, o para reproducir una queja."
---

# IronFlet · emulador

> **Dueño:** Alex Nolasco · **Última revisión:** 2026-12-13

En 1.0 los tests pasaban y el emulador encontró cinco fallos más. Lo que se ve, se prueba aquí.

## Compilar e instalar

```bash
rm -rf build && .venv/bin/python .venv/bin/flet build apk --arch x86_64 < /dev/null   # ~4 min, en segundo plano
scripts/emulador/arrancar.sh            # AVD free-english-test (IRONFLET_AVD para otro)
scripts/emulador/instalar.sh            # encima: conserva los datos, como una actualización real
```

Una ABI (`x86_64`) para el emulador; `arm64-v8a` para el móvil de Alex. Nunca dos (trampa 9).
No existe `--yes`. El APK es release: `run-as` no entra, así que **la base se comprueba por la propia app**
(Historial), como lo vería el usuario.

## Mirar y tocar

```bash
scripts/emulador/captura.sh 01-hoy      # → $IRONFLET_CAPTURAS/01-hoy.png (540×1200) y -full.png
scripts/emulador/etiquetas.sh           # [x1,y1][x2,y2] texto, de lo que hay en pantalla
scripts/emulador/toca.sh "Historial"    # toca por texto
~/Android/Sdk/platform-tools/adb shell input tap 540 630        # por coordenadas
~/Android/Sdk/platform-tools/adb shell input text 40            # escribir en el campo con foco
~/Android/Sdk/platform-tools/adb shell input keyevent BACK      # atrás
```

- **Coordenadas**: las de `input tap` son de la pantalla entera (1080×2400), **el doble** de las de la
  captura reducida. Si juntas dos capturas lado a lado, resta el ancho de la primera antes de doblar.
- **En la pantalla de entreno `uiautomator` no sirve**: el reloj nunca la deja quieta, el volcado falla
  y un fichero viejo engaña. `toca.sh` sale con error 2; usa coordenadas sacadas de una captura.
- Tras cada toque, espera 1,5–3 s antes de capturar.

## El recorrido de usuario

Pásalo entero tras un cambio en pantallas o datos, en claro y luego en oscuro (Ajustes → Oscuro):

1. **Hoy**: dice qué toca; las cifras caben; el día de hoy en amarillo.
2. **Empezar entreno**: escribir un peso, marcar ✓ (con reps vacías usa las sugeridas) → la serie se
   pone verde, arranca el descanso, las pendientes proponen ese peso.
3. Marcar otra serie **con un solo toque** (sin escribir).
4. **Siguiente** y **◀**: siempre se mueven; la lista `02/07 ▾` salta a cualquiera.
5. Escribir sin marcar, **Inicio**, `am force-stop`, abrir: vuelve al mismo ejercicio con lo tecleado
   y el reloj sigue.
6. **X** a Hoy → «Entreno en curso» → **Seguir entrenando**: el reloj se ve (en oscuro también).
7. **Terminar**: el resumen cuadra (series, kg); Hoy dice «Hoy ya entrenaste ✓» y propone el día siguiente.
8. **Historial**: el día con sus series (`40×12`, `12 rep` sin peso); por ejercicio, récords y gráfica.
9. **Añadir series a hoy** → marcar → ⋯ → **Descartar**: el historial vuelve a lo de antes, no a cero.
10. **Plan**: fases, «Estoy en esta fase», un día → «Entrenar el día N»; ficha «Cómo se hace» en español.
11. **Ajustes**: tema, **Guardar copia** (aparece en `/sdcard/Download/`), cambiar de rutina (bloqueado
    con un entreno abierto).

Cuenta lo que falla con la captura y el paso. El agente `ironflet-probador` hace este recorrido.
