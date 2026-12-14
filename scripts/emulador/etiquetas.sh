#!/usr/bin/env bash
# etiquetas.sh : lo que hay en pantalla, una línea por elemento: [x1,y1][x2,y2] texto.
# Misma limitación que toca.sh en la pantalla de entreno.
set -euo pipefail
source "$(dirname "$0")/comun.sh"
"$ADB" shell rm -f /sdcard/u.xml
"$ADB" shell uiautomator dump /sdcard/u.xml > /dev/null 2>&1 || { echo "sin volcado" >&2; exit 2; }
"$ADB" shell cat /sdcard/u.xml | grep -o 'content-desc="[^"]\+"[^>]*bounds="[^"]*"' \
    | sed -E 's/content-desc="([^"]*)".*bounds="([^"]*)"/\2 \1/'
