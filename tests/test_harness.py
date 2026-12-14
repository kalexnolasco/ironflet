"""El harness de Claude Code: skills, agentes y hooks que no se pudren en silencio.

Cada skill tiene su frontmatter (name igual a su carpeta, description), cada fichero `.py` que cita
existe, los agentes nombran sus herramientas, y la guardia bloquea lo que AGENTS.md dice que nunca.
"""

from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path

import pytest

RAIZ = Path(__file__).resolve().parent.parent
SKILLS = RAIZ / "docs" / "agents"
AGENTES = RAIZ / ".claude" / "agents"
GUARDIA = RAIZ / ".claude" / "hooks" / "guardia.py"


def _frontmatter(ruta: Path) -> dict[str, str]:
    texto = ruta.read_text(encoding="utf-8")
    m = re.match(r"^---\n(.*?)\n---\n", texto, re.S)
    assert m, f"{ruta} no empieza con frontmatter"
    campos = {}
    for linea in m.group(1).splitlines():
        clave, _, valor = linea.partition(":")
        campos[clave.strip()] = valor.strip().strip('"')
    return campos


def _skills() -> list[Path]:
    return sorted(SKILLS.glob("*/SKILL.md"))


def test_las_skills_existen_y_se_enlazan():
    assert (RAIZ / ".claude" / "skills").resolve() == SKILLS.resolve()
    nombres = {p.parent.name for p in _skills()}
    assert {"ironflet", "ironflet-pantallas", "ironflet-datos", "ironflet-emulador"} <= nombres


@pytest.mark.parametrize("ruta", _skills(), ids=lambda p: p.parent.name)
def test_frontmatter_de_cada_skill(ruta: Path):
    campos = _frontmatter(ruta)
    assert campos.get("name") == ruta.parent.name
    assert len(campos.get("description", "")) > 80


@pytest.mark.parametrize("ruta", _skills(), ids=lambda p: p.parent.name)
def test_los_ficheros_que_cita_cada_skill_existen(ruta: Path):
    citados = set(
        re.findall(r"`((?:[\w./~-]+/)?[\w-]+\.(?:py|sh))`", ruta.read_text(encoding="utf-8"))
    )
    faltan = [
        c
        for c in citados
        if not c.startswith("~") and not (RAIZ / c).exists() and not list(RAIZ.glob(f"**/{c}"))
    ]
    assert not faltan, f"{ruta.parent.name} cita ficheros que no existen: {faltan}"


def test_agents_md_nombra_cada_skill_y_agente():
    texto = (RAIZ / "AGENTS.md").read_text(encoding="utf-8")
    for p in _skills():
        assert f"`{p.parent.name}`" in texto, p.parent.name
    for p in AGENTES.glob("*.md"):
        assert f"`{p.stem}`" in texto, p.stem
    assert not (RAIZ / "CLAUDE.md").exists(), "un CLAUDE.md taparía AGENTS.md"


@pytest.mark.parametrize("ruta", sorted(AGENTES.glob("*.md")), ids=lambda p: p.stem)
def test_frontmatter_de_cada_agente(ruta: Path):
    campos = _frontmatter(ruta)
    assert campos.get("name") == ruta.stem
    assert campos.get("tools") and "Edit" not in campos["tools"] and "Write" not in campos["tools"]


def _decision(comando: str) -> str:
    p = subprocess.run(
        [sys.executable, str(GUARDIA)],
        input=json.dumps({"tool_input": {"command": comando}}),
        capture_output=True,
        text=True,
        check=True,
    )
    return json.loads(p.stdout)["hookSpecificOutput"]["permissionDecision"] if p.stdout else "-"


@pytest.mark.parametrize(
    ("comando", "esperado"),
    [
        ("git push origin feature/rir", "ask"),
        ("git -C . push", "ask"),
        ("gh release create v1.0.0 x.apk", "ask"),
        ("curl -s https://openrouter.ai/api/v1/chat", "ask"),
        ("git commit --no-verify -m x -- a.py", "deny"),
        ("git add -A", "deny"),
        ("git commit -am x", "deny"),
        ("flet build apk --arch arm64-v8a x86_64", "deny"),
        ("git commit -n -m x -- a.py", "deny"),
        ("env git push", "ask"),
        ("bash -c 'git push origin main'", "ask"),
        ("gh pr create --fill", "ask"),
        ("gh api -X POST repos/x/y/releases", "ask"),
        ("gh api repos/x/y/releases", "-"),
        ("grep -rn OPENROUTER .", "-"),
        ("OPENROUTER_API_KEY=x python3 clip.py", "ask"),
        ("git commit -m ':bug: [FIX] x' -- a.py", "-"),
        ("gh release list", "-"),
        ("flet build apk --arch x86_64", "-"),
        ("flet build apk --arch arm64-v8a armeabi-v7a x86_64", "-"),
    ],
)
def test_la_guardia(comando: str, esperado: str):
    assert _decision(comando) == esperado


def test_la_guardia_lee_el_fichero_de_commit_f(tmp_path):
    mensaje = tmp_path / "msg"
    mensaje.write_text(":bug: [FIX] x\n\nCo-Authored-By: alguien\n", encoding="utf-8")
    assert _decision(f"git commit -F {mensaje} -- a.py") == "deny"
    mensaje.write_text(":bug: [FIX] x\n", encoding="utf-8")
    assert _decision(f"git commit -F {mensaje} -- a.py") == "-"


def test_settings_carga_los_hooks():
    ajustes = json.loads((RAIZ / ".claude" / "settings.json").read_text(encoding="utf-8"))
    for evento in ajustes["hooks"].values():
        for grupo in evento:
            for hook in grupo["hooks"]:
                fichero = hook["command"].split('"/', 1)[1]
                assert (RAIZ / fichero).is_file(), fichero


def test_el_apk_no_lleva_el_harness_ni_otras_apk():
    import tomllib

    excluidos = set(
        tomllib.loads((RAIZ / "pyproject.toml").read_text(encoding="utf-8"))["tool"]["flet"]["app"][
            "exclude"
        ]
    )
    assert {".claude", "docs", "dist", "scripts", "tests"} <= excluidos
