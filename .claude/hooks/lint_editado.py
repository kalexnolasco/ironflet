#!/usr/bin/env python3
"""Hook PostToolUse de Edit/Write: ruff sobre el .py recién escrito, con el ruff del venv del repo.

Lo que ruff cuente vuelve a Claude como contexto, para que lo arregle antes del commit. Sin venv, se
calla. Solo biblioteca estándar.
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

MAX = 3000


def main() -> int:
    try:
        datos = json.load(sys.stdin)
    except (json.JSONDecodeError, ValueError):
        return 0
    raiz = Path(os.environ.get("CLAUDE_PROJECT_DIR") or os.getcwd())
    ruta = Path((datos.get("tool_input") or {}).get("file_path") or "")
    ruff = raiz / ".venv/bin/ruff"
    if ruta.suffix != ".py" or not ruta.is_file() or not ruff.is_file():
        return 0
    try:
        ruta.resolve().relative_to(raiz.resolve())
    except ValueError:
        return 0  # fuera del repo
    informe = []
    for cmd in (
        [str(ruff), "check", "--no-cache", str(ruta)],
        [str(ruff), "format", "--no-cache", "--check", str(ruta)],
    ):
        p = subprocess.run(cmd, cwd=raiz, capture_output=True, text=True, timeout=60, check=False)
        if p.returncode:
            informe.append((p.stdout + p.stderr).strip())
    if informe:
        texto = (
            "ruff en "
            + str(ruta.relative_to(raiz.resolve()) if ruta.is_absolute() else ruta)
            + ":\n"
        )
        texto += "\n".join(informe)[:MAX]
        texto += "\n(`.venv/bin/ruff format <fichero>` arregla el formato.)"
        print(
            json.dumps(
                {
                    "hookSpecificOutput": {
                        "hookEventName": "PostToolUse",
                        "additionalContext": texto,
                    }
                },
                ensure_ascii=False,
            )
        )
    return 0


if __name__ == "__main__":
    sys.exit(main())
