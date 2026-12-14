#!/usr/bin/env python3
"""Hook PreToolUse de Bash: lo de «Nunca sin preguntar a Alex» de AGENTS.md, aplicado y no recordado.

Lee el JSON del hook por stdin y contesta una decisión por stdout:
  deny  lo que ninguna orden arregla: --no-verify o `commit -n`, `git add -A`/`.`, `commit -a`, un trailer
        de IA en el mensaje (también en el fichero de `-F`), `flet build apk` con dos ABI;
  ask   lo que necesita el sí de Alex en la conversación: `git push`, `gh release`/`repo`/`pr`/`issue` que
        escriben, `gh api` que no es GET, y cualquier llamada a OpenRouter (cuesta dinero).
Mira dentro de `bash -c '…'` y salta `env`, `sudo`, `xargs`… Lo demás no recibe respuesta y sigue el
flujo normal de permisos. Solo biblioteca estándar.
"""

from __future__ import annotations

import json
import re
import shlex
import sys
from pathlib import Path

FIRMA_IA = re.compile(r"(?im)^\s*co-authored-by:|generated with \[?claude")
SEPARADORES = {";", "&&", "||", "|", "&", "(", ")", "|&"}
ABIS = ("arm64-v8a", "armeabi-v7a", "x86_64", "x86")


def segmentos(comando: str) -> list[list[str]]:
    """Los comandos simples, como listas de palabras (los separadores del shell los cortan)."""
    lexer = shlex.shlex(comando, posix=True, punctuation_chars=";&|()")
    lexer.whitespace_split = True
    lexer.commenters = ""
    out: list[list[str]] = [[]]
    try:
        for tok in lexer:
            if tok in SEPARADORES or set(tok) <= set(";&|()"):
                out.append([])
            else:
                out[-1].append(tok)
    except ValueError:  # una comilla sin cerrar (un heredoc): por líneas
        out = [linea.split() for linea in comando.splitlines()]
    return [s for s in out if s]


#: Programas que solo lanzan otro: se saltan para ver el de verdad (`env git push`).
LANZADORES = {"env", "command", "exec", "nohup", "time", "sudo", "xargs", "nice", "timeout"}
#: Programas que solo leen o buscan: nombrar OpenRouter en ellos no gasta nada.
LECTORES = {"grep", "rg", "cat", "less", "head", "tail", "sed", "awk", "ls", "find", "echo", "wc"}
SHELLS = {"bash", "sh", "zsh", "dash"}
METODOS_GH = {"-X", "--method"}


def programa(tokens: list[str]) -> tuple[str, list[str]]:
    """(nombre del programa, sus argumentos), saltando `VAR=x` y los lanzadores delante."""
    i = 0
    while i < len(tokens):
        t = tokens[i]
        if "=" in t and not t.startswith("-"):
            i += 1
        elif Path(t).name in LANZADORES:
            i += 1
            # opciones del lanzador (`env -i`, `timeout 30`, `xargs -n1`)
            while i < len(tokens) and (tokens[i].startswith("-") or tokens[i].isdigit()):
                i += 1
        else:
            break
    if i >= len(tokens):
        return "", []
    return Path(tokens[i]).name, tokens[i + 1 :]


def _fichero_mensaje(args: list[str]) -> str:
    """El texto del fichero de `git commit -F <fichero>`, si se puede leer."""
    for i, a in enumerate(args):
        ruta = None
        if a in ("-F", "--file") and i + 1 < len(args):
            ruta = args[i + 1]
        elif a.startswith("--file="):
            ruta = a.split("=", 1)[1]
        if ruta and ruta != "-":
            try:
                return Path(ruta).read_text(encoding="utf-8", errors="replace")
            except OSError:
                return ""
    return ""


def git_sub(args: list[str]) -> tuple[str, list[str]]:
    i = 0
    while i < len(args) and args[i].startswith("-"):
        i += 2 if args[i] in ("-C", "-c", "--git-dir", "--work-tree") else 1
    return (args[i], args[i + 1 :]) if i < len(args) else ("", [])


def juzgar(comando: str) -> tuple[str, str] | None:
    for seg in segmentos(comando):
        prog, args = programa(seg)
        if prog in SHELLS and "-c" in args:
            i = args.index("-c")
            if i + 1 < len(args):
                dentro = juzgar(args[i + 1])
                if dentro:
                    return dentro
            continue
        texto = " ".join(seg)
        if prog not in LECTORES and ("openrouter.ai" in texto.lower() or "OPENROUTER" in texto):
            return (
                "ask",
                "Llama a OpenRouter: gasta créditos y necesita el sí de Alex en esta conversación.",
            )
        if prog == "git":
            sub, resto = git_sub(args)
            cortos = {
                c
                for a in resto
                if a.startswith("-") and not a.startswith("--") and a != "-"
                for c in a[1:]
            }
            if "--no-verify" in resto or (sub == "commit" and "n" in cortos):
                return (
                    "deny",
                    "Nunca --no-verify ni -n (AGENTS.md): arregla lo que el hook rechaza.",
                )
            if sub == "push":
                return (
                    "ask",
                    "git push sube al repo público: solo con la orden de Alex en esta conversación.",
                )
            if sub == "add" and any(a in ("-A", "--all", ".") for a in resto):
                return "deny", "Solo tus rutas: `git add <rutas>` o `git commit -m … -- <rutas>`."
            if sub == "commit":
                if "a" in cortos or "--all" in resto:
                    return "deny", "Sin `commit -a`: solo tus rutas (`git commit -m … -- <rutas>`)."
                if FIRMA_IA.search(comando) or FIRMA_IA.search(_fichero_mensaje(resto)):
                    return "deny", "Sin trailer de IA en el commit (política de Alex)."
        elif prog == "gh":
            if (
                args[:1] == ["release"]
                and args[1:2]
                and args[1] not in ("list", "view", "download")
            ):
                return (
                    "ask",
                    "Una release en GitHub es pública: solo con el sí de Alex para esta subida.",
                )
            if args[:1] == ["repo"] and args[1:2] and args[1] not in ("view", "list", "clone"):
                return "ask", "Cambia el repo en GitHub: necesita el sí de Alex."
            if (
                args[:1] in (["pr"], ["issue"])
                and args[1:2]
                and args[1]
                not in (
                    "list",
                    "view",
                    "status",
                    "diff",
                    "checks",
                )
            ):
                return "ask", "Escribe en GitHub (público): necesita el sí de Alex."
            if args[:1] == ["api"]:
                metodo = next(
                    (args[i + 1] for i, a in enumerate(args[:-1]) if a in METODOS_GH), "GET"
                )
                campos = any(a in ("-f", "-F", "--field", "--raw-field", "--input") for a in args)
                if metodo.upper() != "GET" or campos:
                    return "ask", "gh api que escribe en GitHub: necesita el sí de Alex."
        elif prog == "flet" or (
            prog.startswith("python") and any(Path(a).name == "flet" for a in args[:2])
        ):
            if "build" in args:
                elegidas: set[str] = set()
                tras_arch = False
                for a in args:
                    if a.startswith("--arch="):
                        elegidas.update(x for x in a[7:].replace(",", " ").split() if x in ABIS)
                        tras_arch = False
                    elif a == "--arch":
                        tras_arch = True
                    elif a.startswith("-"):
                        tras_arch = False
                    elif tras_arch:
                        elegidas.update(x for x in a.replace(",", " ").split() if x in ABIS)
                n = len(elegidas)
                if n == 2:
                    return (
                        "deny",
                        "flet build apk con dos ABI deja la segunda sin módulos: una o las tres.",
                    )
    return None


def main() -> int:
    try:
        datos = json.load(sys.stdin)
    except (json.JSONDecodeError, ValueError):
        return 0
    comando = (datos.get("tool_input") or {}).get("command") or ""
    veredicto = juzgar(comando)
    if veredicto:
        decision, motivo = veredicto
        print(
            json.dumps(
                {
                    "hookSpecificOutput": {
                        "hookEventName": "PreToolUse",
                        "permissionDecision": decision,
                        "permissionDecisionReason": motivo,
                    }
                },
                ensure_ascii=False,
            )
        )
    return 0


if __name__ == "__main__":
    sys.exit(main())
