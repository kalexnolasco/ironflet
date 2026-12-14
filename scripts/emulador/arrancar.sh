#!/usr/bin/env bash
# arrancar.sh : enciende el emulador sin ventana y espera a que Android esté listo.
# Si ya hay uno encendido, no hace nada. Falta KVM («ProbeKVM: … permissions»)?
#     sudo usermod -aG kvm $USER   (y volver a entrar en la sesión)
set -euo pipefail
source "$(dirname "$0")/comun.sh"
if "$ADB" devices | grep -q "emulator-.*device$"; then
    echo "ya está encendido"; exit 0
fi
"$ANDROID_HOME/emulator/emulator" -avd "$AVD" -no-window -no-audio -no-boot-anim \
    -gpu swiftshader_indirect > "$CAPTURAS/emulador.log" 2>&1 &
"$ADB" wait-for-device
# sys.boot_completed es lo único fiable: adb responde antes de que se pueda instalar.
until [ "$("$ADB" shell getprop sys.boot_completed 2>/dev/null | tr -d '\r')" = "1" ]; do sleep 3; done
echo "encendido: $AVD"
