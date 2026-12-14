#!/usr/bin/env bash
# instalar.sh [apk] : instala encima (conserva los datos, como una actualización de verdad) y abre la app.
# Sin argumento, el de build/apk. Compílalo antes con:  flet build apk --arch x86_64
set -euo pipefail
source "$(dirname "$0")/comun.sh"
APK="${1:-$(dirname "$0")/../../build/apk/app-release.apk}"
"$ADB" install -r "$APK" | tail -1
"$ADB" shell am force-stop "$PKG"
"$ADB" shell monkey -p "$PKG" -c android.intent.category.LAUNCHER 1 > /dev/null 2>&1
sleep "${IRONFLET_ESPERA:-14}"   # CPython tarda en arrancar dentro del APK
echo "abierta"
