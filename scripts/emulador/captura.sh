#!/usr/bin/env bash
# captura.sh <nombre> : captura de pantalla a 540×1200 (la mitad), para mirarla.
# Ojo: las coordenadas para tocar son las de la pantalla entera, el doble de las de la captura.
set -euo pipefail
source "$(dirname "$0")/comun.sh"
"$ADB" exec-out screencap -p > "$CAPTURAS/$1-full.png"
python3 - "$CAPTURAS/$1-full.png" "$CAPTURAS/$1.png" <<'PY'
import sys
from PIL import Image
Image.open(sys.argv[1]).resize((540, 1200)).save(sys.argv[2])
PY
echo "$CAPTURAS/$1.png"
