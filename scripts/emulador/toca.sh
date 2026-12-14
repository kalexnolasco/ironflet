#!/usr/bin/env bash
# toca.sh "<texto>" : toca el centro del primer elemento cuya etiqueta contiene el texto.
# Usa `uiautomator dump`, que NO funciona en la pantalla de entreno: el reloj no la deja quieta y el
# volcado se queda con la pantalla anterior. Ahí, coordenadas (captura.sh) y `adb shell input tap`.
set -euo pipefail
source "$(dirname "$0")/comun.sh"
"$ADB" shell rm -f /sdcard/u.xml
if ! "$ADB" shell uiautomator dump /sdcard/u.xml > /dev/null 2>&1 \
    || ! "$ADB" shell ls /sdcard/u.xml > /dev/null 2>&1; then
    echo "uiautomator no pudo volcar la pantalla (¿el entreno con el reloj en marcha?)" >&2; exit 2
fi
B=$("$ADB" shell cat /sdcard/u.xml | grep -o "content-desc=\"[^\"]*$1[^\"]*\"[^>]*bounds=\"[^\"]*\"" \
    | head -1 | grep -o 'bounds="[^"]*"' | grep -o '[0-9]\+' || true)
set -- $B
[ -z "${4:-}" ] && { echo "no encontrado" >&2; exit 1; }
"$ADB" shell input tap $(( ($1 + $3) / 2 )) $(( ($2 + $4) / 2 ))
echo "tocado en $(( ($1 + $3) / 2 )),$(( ($2 + $4) / 2 ))"
