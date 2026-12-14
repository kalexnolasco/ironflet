# shellcheck shell=bash
# Variables de los scripts del emulador. Se cargan con `source`, no se ejecutan.
ANDROID_HOME="${ANDROID_HOME:-$HOME/Android/Sdk}"
ADB="$ANDROID_HOME/platform-tools/adb"
PKG="com.flet.ironflet"
AVD="${IRONFLET_AVD:-free-english-test}"
CAPTURAS="${IRONFLET_CAPTURAS:-${TMPDIR:-/tmp}/ironflet-capturas}"
mkdir -p "$CAPTURAS"
