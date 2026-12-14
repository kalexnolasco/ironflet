# scripts/

Herramientas de desarrollo. Nada de esto corre al abrir la app; todo se lanza a mano o con `make`.

| Fichero | Qué hace |
|---|---|
| `dibujar_ejercicios.py` | Dibuja el clip de cada ejercicio (`assets/movimiento/<slug>.webp`) y una hoja para revisarlos. |
| `make_timer_sounds.py` | Genera el audio del descanso en `assets/sounds/`. |
| `emulador/` | Probar la app en el emulador como un usuario: `arrancar.sh`, `instalar.sh`, `captura.sh`, `toca.sh`, `etiquetas.sh`. Cómo usarlos: skill `ironflet-emulador`. |

---

## Los dibujos de los ejercicios

Cada ejercicio de las rutinas se ve con un muñeco de líneas que hace una repetición: `assets/movimiento/<slug>.webp`,
dibujado por `dibujar_ejercicios.py`. Son nuestros: no hay fotos de terceros (las de Free Exercise DB se quitaron
porque su README avisa de que no son de dominio público). Van dentro del APK (unos 2 MB) y no se descarga nada.

```bash
# Todos (y la hoja para revisarlos de un vistazo, dist/dibujos.png)
.venv/bin/python scripts/dibujar_ejercicios.py
# Solo unos
.venv/bin/python scripts/dibujar_ejercicios.py Barbell_Squat Pushups
```

Cada ejercicio es una postura A y una B (ángulos de tronco, brazo, antebrazo, muslo, pierna y pie, y dónde se apoya el
cuerpo) más su material; el cardio es un ciclo. Revisa la hoja después de tocar una postura.

### Añadir el dibujo de un ejercicio

1. Añade nombre → slug en `exercise_images.EXERCISE_IMAGE`.
2. Comprueba que el slug está también en `exercise_details.py`: si no, ese ejercicio no cuenta en las series por
   grupo muscular.
3. Escribe sus posturas en `EJ[slug]` de `dibujar_ejercicios.py` y genera su clip.
4. `pytest tests/test_exercise_images.py tests/test_movimiento_tecnica.py`.
