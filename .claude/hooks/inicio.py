#!/usr/bin/env python3
"""Hook SessionStart: dónde está la sesión antes de tocar nada.

Dice la rama, lo que ya está sin commit (de otra sesión, quizá) y avisa si aparece un CLAUDE.md,
que haría que Claude Code dejara de leer AGENTS.md. Solo lee. Solo biblioteca estándar.
"""

from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

MAX_RUTAS = 12


def git(raiz: Path, *args: str) -> str:
    try:
        return subprocess.run(
            ["git", "-C", str(raiz), *args], capture_output=True, text=True, timeout=15, check=False
        ).stdout.rstrip()
    except (OSError, subprocess.SubprocessError):
        return ""


def main() -> int:
    raiz = Path(os.environ.get("CLAUDE_PROJECT_DIR") or os.getcwd())
    rama = git(raiz, "branch", "--show-current") or "HEAD suelta"
    sucio = git(raiz, "status", "--porcelain").splitlines()
    lineas = [
        f"IronFlet: rama {rama}. Lee AGENTS.md y la skill `ironflet` antes de cambiar nada; todo en español."
    ]
    if sucio:
        rutas = ", ".join(s[3:] for s in sucio[:MAX_RUTAS]) + (
            " …" if len(sucio) > MAX_RUTAS else ""
        )
        lineas.append(
            f"Ya hay cambios sin commit ({len(sucio)}), no tuyos si no los hiciste: {rutas}"
        )
    sombras = [
        str(raiz / n)
        for n in ("CLAUDE.md", "CLAUDE.local.md", ".claude/CLAUDE.md")
        if (raiz / n).is_file()
    ]
    if sombras:
        lineas.append(f"AVISO: {', '.join(sombras)} tapa AGENTS.md: pásalo a AGENTS.md o bórralo.")
    print("\n".join(lineas))
    return 0


if __name__ == "__main__":
    sys.exit(main())
