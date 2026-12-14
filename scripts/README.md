# scripts/

Herramientas de desarrollo. Nada de esto corre al abrir la app; todo se lanza a mano o con `make`.

| Fichero | Qué hace |
|---|---|
| `build_exercise_bundle.py` | Rehace el `.tar.gz` de fotos de ejercicios que se publica en una release de GitHub y apunta el manifiesto que leen los tests. |
| `exercise_sources.json` | Dato generado: qué slugs tienen de verdad la release publicada y el catálogo de origen. **Va en git a propósito**; lo lee `tests/test_asset_manager.py`. |
| `make_timer_sounds.py` | Genera el audio del descanso en `assets/sounds/`. |
| `emulador/` | Probar la app en el emulador como un usuario: `arrancar.sh`, `instalar.sh`, `captura.sh`, `toca.sh`, `etiquetas.sh`. Cómo usarlos: skill `ironflet-emulador`. |

---

## Fotos de los ejercicios

### Cómo llegan a la app

Las fotos no van en el APK ni en git (`.gitignore` excluye `assets/exercises/`). `asset_manager.py`
las instala al usarse desde **dos** sitios:

1. **El `.tar.gz` de la release**: una sola petición para todas. El camino rápido.
2. **Free Exercise DB**, foto a foto: el camino de reparación, para lo que el `.tar.gz` no trajo.

La reparación existe porque el `.tar.gz` es una *foto fija* de `exercise_images.EXERCISE_IMAGE` el día
que se hizo (`v0.1.0` tiene 68 slugs). Lo que se añadió después llega foto a foto, y
`asset_manager.missing_summary()` dice si falta algo. Pero decenas de peticiones con el wifi del
gimnasio no es como deberían llegar: publicar un `.tar.gz` completo vuelve a dejarlas todas en una.

### Rehacer el paquete

```bash
# ¿Se puede conseguir cada slug del catálogo? No escribe nada.
.venv/bin/python scripts/build_exercise_bundle.py --check

# Hacerlo. Coge las imágenes de ./assets/exercises o de la caché si ya están, y de origen si no:
# en una máquina con las fotos instaladas es instantáneo y sin red.
.venv/bin/python scripts/build_exercise_bundle.py
# → build/exercises.tar.gz

# Descargarlo todo de nuevo.
.venv/bin/python scripts/build_exercise_bundle.py --clean
```

El script vuelve a abrir lo que escribió y falla si al archivo le falta algo del catálogo.

### Publicarlo

Subir una release es público: **solo con el sí de Alex** (skill `ironflet-release`).

```bash
gh release create v0.2.0 build/exercises.tar.gz \
    --repo kalexnolasco/ironflet --title v0.2.0 --notes "Fotos de ejercicios"
```

Después, **sube `asset_manager.RELEASE_VERSION` a `v0.2.0`**: va en el fichero que marca «el paquete
de esta release ya se descomprimió aquí», y sin cambiarlo cada móvil con el paquete viejo cree que ya
lo tiene y nunca baja el nuevo. Por último, vuelve a apuntar el manifiesto:

```bash
.venv/bin/python scripts/build_exercise_bundle.py --refresh-manifest
```

### Añadir la foto de un ejercicio

1. Añade nombre → slug en `exercise_images.EXERCISE_IMAGE`. El slug es el campo `id` de
   `dist/exercises.json` en [free-exercise-db](https://github.com/yuhonas/free-exercise-db).
2. Comprueba que el slug está también en `exercise_details.py`: si no, ese ejercicio no cuenta en
   las series por grupo muscular.
3. `pytest tests/test_asset_manager.py`. Si el slug es nuevo, el test de cobertura falla hasta que
   vuelvas a apuntar el manifiesto: ese fallo es el aviso de que en el móvil faltaría.
4. Si quieres, rehaz y publica el paquete para que llegue en una petición.

La app funciona sin el paso 4: la reparación la baja.

### Licencia

Las fotos son de [Free Exercise DB](https://github.com/yuhonas/free-exercise-db), Unlicense / dominio
público. Se redistribuye el subconjunto que usa la app.
