# scripts/

Herramientas de desarrollo. Nada de esto corre al abrir la app; todo se lanza a mano o con `make`.

| Fichero | Qué hace |
|---|---|
| `dibujos_app.py` | Pasa los dibujos de la web (`web/dibujos/`) a clips para la app: `assets/dibujos/<ficha>-1.webp` y `-2.webp`. Necesita `node` y Google Chrome. |
| `dibujar_ejercicios.py` | El muñeco de líneas (`assets/movimiento/<slug>.webp`) de los ejercicios que aún no tienen dibujo. |
| `make_timer_sounds.py` | Genera el audio del descanso en `assets/sounds/`. |
| `emulador/` | Probar la app en el emulador como un usuario: `arrancar.sh`, `instalar.sh`, `captura.sh`, `toca.sh`, `etiquetas.sh`. Cómo usarlos: skill `ironflet-emulador`. |

---

## Los dibujos de los ejercicios

La app enseña los mismos dibujos que la web, en dos vistas y con los músculos en color. Son nuestros: no hay fotos de
terceros. Van dentro del APK (unos 11 MB) y no se descarga nada.

```bash
.venv/bin/python scripts/dibujos_app.py            # todos (unos 10 minutos)
.venv/bin/python scripts/dibujos_app.py sentadilla # solo unos, por su ficha
```

Al cambiar un dibujo de `web/dibujos/ejercicios/`, vuelve a sacar su clip: si no, la app se queda con el viejo.

### Añadir el dibujo de un ejercicio

1. Añade nombre → slug en `exercise_images.EXERCISE_IMAGE`.
2. Comprueba que el slug está también en `exercise_details.py`: si no, ese ejercicio no cuenta en las series por
   grupo muscular.
3. Escribe su ficha en `web/dibujos/ejercicios/<ficha>.js` (cómo, en `web/dibujos/LEEME.md`) y sus datos en
   `web/ejercicios.json`.
4. Añade nombre → ficha en `assets/dibujos/claves.json` y corre `scripts/dibujos_app.py <ficha>`.
5. `pytest tests/test_exercise_images.py tests/test_movimiento_tecnica.py`.

Tres ejercicios que ningún plan usa (remo con barra en supinación, press militar en multipower y press francés con
mancuernas) siguen con el muñeco de líneas de `dibujar_ejercicios.py`. Al darles su dibujo, ese script sobra.
