---
name: ironflet-release
description: "Sacar una versión de IronFlet: SemVer y dónde vive la versión (VERSION, pyproject.toml, pantallas/ajustes.py), el CHANGELOG en español (Keep a Changelog), la plantilla Android de build_template (manifiesto, main.dart, icono adaptativo, splash), compilar el APK arm64 para el móvil de Alex o las tres ABI, el commit local con formato y correo personal, y la release en GitHub (repo público: solo con el sí de Alex). Úsala para «saca la versión», «compila el APK para mi móvil», «súbelo a GitHub», «cambia el icono»."
when_to_use: "Al cerrar una versión, al tocar build_template/, el icono o el splash, o antes de subir nada a GitHub."
---

# IronFlet · versión y APK

> **Dueño:** Alex Nolasco · **Última revisión:** 2026-12-13

## La versión

SemVer, en tres sitios que van juntos: `VERSION`, `[project] version` de `pyproject.toml` y `VERSION`
de `pantallas/ajustes.py` (lo que enseña Ajustes). `CHANGELOG.md` en español: lo nuevo bajo
`[Sin publicar]`, que al cerrar pasa a `## [X.Y.Z] — AAAA-MM-DD` con una frase en negrita que la resume.

## Icono, splash y plantilla

- `assets/icon.png` (1024², «IF» sobre el verde de la marca, con la barra amarilla) y `assets/splash.png`.
  `[tool.flet.android] adaptive_icon_background` y `[tool.flet.splash]` en `pyproject.toml`.
- `build_template/`: plantilla propia de `flet build`. `lib/main.dart` (ya no pide notificaciones al
  instalar), `AndroidManifest.xml`. Un recurso que solo nombra Dart va en `res/raw/keep.xml` o el
  *resource shrinker* lo borra.
- Dependencias de `[project] dependencies` se instalan en la APK contra pypi.flet.dev: mira antes que
  haya rueda `android_24_arm64_v8a`.

## Compilar

```bash
rm -rf build && .venv/bin/python .venv/bin/flet build apk --arch arm64-v8a < /dev/null   # su móvil
mkdir -p dist && cp build/apk/app-release.apk dist/IronFlet-X.Y.Z-arm64.apk           # dist/ no va a git
```

`make apk` saca las tres ABI. Nunca dos. Antes, el recorrido del emulador (`ironflet-emulador`) en x86_64.
El APK pesa ~40 MB: no cabe por el envío de ficheros al móvil (30 MB); llega por la release de GitHub.

## Commit

Local, `:emoji: [TIPO] asunto en español`, cuerpo corto, solo tus rutas, sin `--no-verify` ni trailer
de IA, con el correo personal de Alex (el del `git config` del repo). Antes, el agente `ironflet-revisor`.

## Release en GitHub

`github.com/kalexnolasco/ironflet` es **público**: subir necesita el sí de Alex en la conversación, para
esa subida (un sí anterior no vale para la siguiente). Con el sí:

```bash
gh release create vX.Y.Z dist/IronFlet-X.Y.Z-arm64.apk --repo kalexnolasco/ironflet \
    --target feature/rir --prerelease --title "IronFlet X.Y.Z" --notes-file <notas>
```

Las notas, del CHANGELOG, en español y para quien instala. El hook `guardia.py` pregunta antes de
`git push` y `gh release`.
