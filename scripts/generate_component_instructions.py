#!/usr/bin/env python3
"""Genera las instrucciones por componente desde el registro central (ADR-024).

Lee `.harness/components.yaml`, valida el registro contra la raiz del workspace y
los perfiles de `profiles/`, resuelve el token `<componente>` de cada plantilla
`*.instructions.md` y planifica la salida en `.github/instructions/`.

Uso:
    python scripts/generate_component_instructions.py            # equivale a --check
    python scripts/generate_component_instructions.py --check    # no escribe; exit 1 si hay deriva
    python scripts/generate_component_instructions.py --write    # escribe/actualiza la salida

Salida: 0 = sincronizado/escrito · 1 = deriva, registro invalido o token sin resolver
        2 = bloqueo de entorno (falta el registro o un directorio base)
"""

from __future__ import annotations

import re
import sys
from dataclasses import dataclass
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import harness_yaml  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
WORKSPACE_ROOT = ROOT.parent
PROFILES_ROOT = ROOT / "profiles"
REGISTRY_FILE = ROOT / ".harness" / "components.yaml"
OUT_DIR = ROOT / ".github" / "instructions"

TOKEN = "<componente>"
RESIDUAL_TOKEN = re.compile(r"<\s*componente|componente\s*>", re.IGNORECASE)
NAME_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
DRIVE_RE = re.compile(r"^[A-Za-z]:")

_ORIGINAL_ENCODING = getattr(sys.stdout, "encoding", None) or "ascii"

try:  # pragma: no cover - red de seguridad
    sys.stdout.reconfigure(errors="replace")  # type: ignore[attr-defined]
    sys.stderr.reconfigure(errors="replace")  # type: ignore[attr-defined]
except (AttributeError, OSError, ValueError):  # pragma: no cover
    pass


def _supports_unicode() -> bool:
    """¿La salida original puede representar los simbolos de marca?"""
    try:
        "✔✘·".encode(_ORIGINAL_ENCODING)
    except (UnicodeEncodeError, LookupError, TypeError):
        return False
    return True


@dataclass(frozen=True)
class Component:
    name: str
    path: str
    profile: str


def _as_text(value: object) -> str:
    return "" if value is None else str(value)


def load_registry(path: Path) -> list[Component]:
    """Carga el registro `components.yaml` en objetos `Component` (sin validar)."""
    registry_path = Path(path)
    if not registry_path.is_file():
        raise FileNotFoundError(f"no existe el registro {registry_path}")
    data = harness_yaml.load(str(registry_path))
    if not isinstance(data, dict):
        raise ValueError("la raiz del registro no es un mapa")
    raw = data.get("components")
    if raw is None:
        raise ValueError("falta la clave 'components'")
    if not isinstance(raw, list):
        raise ValueError("'components' debe ser una lista")
    components: list[Component] = []
    for entry in raw:
        if not isinstance(entry, dict):
            raise ValueError("cada componente debe ser un mapa con name, path y profile")
        components.append(
            Component(
                name=_as_text(entry.get("name")),
                path=_as_text(entry.get("path")),
                profile=_as_text(entry.get("profile")),
            )
        )
    return components


def _is_valid_relative_path(value: str) -> bool:
    if not value or value != value.strip():
        return False
    if "\\" in value or value.startswith("/") or value.startswith("~"):
        return False
    if DRIVE_RE.match(value):
        return False
    parts = value.split("/")
    return all(part not in ("", ".", "..") for part in parts)


def _is_safe_profile(value: str) -> bool:
    if not value or value != value.strip():
        return False
    return "/" not in value and "\\" not in value and value not in (".", "..")


def validate_registry(components: list[Component], workspace_root: Path, profiles_root: Path) -> list[str]:
    """Aplica las 7 reglas de `design.md` §3.1 y devuelve la lista de problemas."""
    workspace_root = Path(workspace_root)
    profiles_root = Path(profiles_root)
    problems: list[str] = []
    seen_names: set[str] = set()
    seen_paths: set[str] = set()
    checked_profiles: set[str] = set()

    for component in components:
        label = f"componente '{component.name}'"

        if not NAME_RE.match(component.name):
            problems.append(f"{label}: name invalido")
        if component.name in seen_names:
            problems.append(f"{label}: name duplicado")
        else:
            seen_names.add(component.name)

        path = component.path
        if not _is_valid_relative_path(path):
            problems.append(f"{label}: path invalido ({path})")
        elif path.lower() in seen_paths:
            problems.append(f"{label}: path duplicado ({path})")
        else:
            seen_paths.add(path.lower())
            if not (workspace_root / path).is_dir():
                problems.append(f"{label}: no existe la carpeta '{path}'")

        profile = component.profile
        profile_dir = profiles_root / profile if _is_safe_profile(profile) else None
        if profile_dir is None or not profile_dir.is_dir():
            problems.append(f"{label}: perfil inexistente ({profile})")
        elif profile not in checked_profiles:
            checked_profiles.add(profile)
            if not sorted(profile_dir.glob("*.instructions.md")):
                problems.append(f"perfil '{profile}': sin plantillas *.instructions.md")
    return problems


def render_instructions(source_text: str, component_path: str) -> str:
    """Sustituye todas las apariciones de `<componente>` y falla si queda token residual."""
    rendered = source_text.replace(TOKEN, component_path)
    if RESIDUAL_TOKEN.search(rendered):
        raise ValueError("token sin resolver: la plantilla conserva '<componente>' malformado o sin sustituir")
    return rendered


def _header(profile: str, filename: str) -> str:
    return (
        "<!-- GENERADO por scripts/generate_component_instructions.py — NO EDITAR A MANO.\n"
        f"     Fuente: profiles/{profile}/{filename} + .harness/components.yaml\n"
        "     Para cambiarlo: edita la plantilla o el registro y ejecuta --write. -->"
    )


def _with_header(text: str, header: str) -> str:
    lines = text.split("\n")
    if lines and lines[0].strip() == "---":
        for index in range(1, len(lines)):
            if lines[index].strip() == "---":
                head = "\n".join(lines[: index + 1])
                body = "\n".join(lines[index + 1 :]).lstrip("\n")
                return f"{head}\n\n{header}\n\n{body}"
    return f"{header}\n\n{text}"


def output_name(component: Component, source_name: str) -> str:
    """Nombre de salida segun `design.md` §3.2 (`<name>` o `<name>-<otro>`)."""
    base = source_name[: -len(".instructions.md")]
    if base == component.profile:
        return f"{component.name}.instructions.md"
    return f"{component.name}-{base}.instructions.md"


def plan_outputs(components: list[Component], profiles_root: Path, out_dir: Path) -> dict[Path, str]:
    """Calcula en memoria la salida completa, ordenada por `(name, filename)`."""
    profiles_root = Path(profiles_root)
    out_dir = Path(out_dir)
    plan: dict[Path, str] = {}
    for component in sorted(components, key=lambda item: item.name):
        profile_dir = profiles_root / component.profile
        if not profile_dir.is_dir():
            raise ValueError(f"componente '{component.name}': perfil inexistente ({component.profile})")
        templates = sorted(profile_dir.glob("*.instructions.md"), key=lambda p: p.name)
        for template in templates:
            source_text = template.read_text(encoding="utf-8")
            rendered = render_instructions(source_text, component.path)
            content = _with_header(rendered, _header(component.profile, template.name))
            plan[out_dir / output_name(component, template.name)] = content
    return plan


def diff_outputs(plan: dict[Path, str], out_dir: Path) -> list[str]:
    """Compara el plan con el disco: falta un archivo, sobra un archivo o difiere."""
    out_dir = Path(out_dir)
    planned = {Path(path).name: content for path, content in plan.items()}
    differences: list[str] = []
    for name in sorted(planned):
        target = out_dir / name
        if not target.is_file():
            differences.append(f"falta el generado {name}")
            continue
        current = target.read_bytes().decode("utf-8", errors="replace")
        if current != planned[name]:
            differences.append(f"desactualizado {name}: el contenido difiere del plan")
    if out_dir.is_dir():
        for existing in sorted(out_dir.glob("*.instructions.md"), key=lambda p: p.name):
            if existing.name not in planned:
                differences.append(f"sobra el generado {existing.name}: no esta en el plan")
    return differences


def write_outputs(plan: dict[Path, str]) -> None:
    """Escribe el plan en disco: UTF-8 sin BOM y LF (bytes, sin traduccion de saltos)."""
    for path in sorted(plan, key=lambda item: Path(item).name):
        target = Path(path)
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(plan[path].encode("utf-8"))


def _marks() -> tuple[str, str]:
    if _supports_unicode():
        return "✘", "✔"
    return "x", "ok"


def main(argv: list[str] | None = None) -> int:
    args = list(sys.argv[1:] if argv is None else argv)
    mode_write = False
    for arg in args:
        if arg in ("-h", "--help"):
            print((__doc__ or "").strip())
            return 0
        if arg == "--write":
            mode_write = True
        elif arg == "--check":
            continue
        else:
            print(f"Argumento desconocido: {arg}", file=sys.stderr)
            return 2

    fail_mark, ok_mark = _marks()

    def fail(message: str) -> None:
        print(f"  {fail_mark} {message}", file=sys.stderr)

    def ok(message: str) -> None:
        print(f"  {ok_mark} {message}")

    print("== generate_component_instructions ==")
    print("Modo: write (escribe la salida)" if mode_write else "Modo: check (no escribe)")

    if not REGISTRY_FILE.is_file():
        fail(
            "BLOQUEO: no existe .harness/components.yaml. "
            "Crea el registro de componentes (design.md §3.1) y vuelve a ejecutar."
        )
        return 2
    if not PROFILES_ROOT.is_dir():
        fail("BLOQUEO: no existe el directorio base profiles/ en el harness")
        return 2
    if not WORKSPACE_ROOT.is_dir():
        fail("BLOQUEO: no existe la raiz del workspace (carpeta padre del harness)")
        return 2

    try:
        components = load_registry(REGISTRY_FILE)
    except FileNotFoundError:
        fail("BLOQUEO: no existe .harness/components.yaml")
        return 2
    except ValueError as exc:
        fail(f"registro invalido: {exc}")
        print("== INVALIDO ==")
        return 1

    problems = validate_registry(components, WORKSPACE_ROOT, PROFILES_ROOT)
    if problems:
        for problem in problems:
            fail(problem)
        print(f"== INVALIDO: {len(problems)} problema(s) de registro ==")
        return 1

    try:
        plan = plan_outputs(components, PROFILES_ROOT, OUT_DIR)
    except ValueError as exc:
        fail(str(exc))
        print("== INVALIDO ==")
        return 1

    if mode_write:
        write_outputs(plan)
        for path in sorted(plan, key=lambda item: Path(item).name):
            ok(f"{Path(path).name} (escrito)")
        print("== ESCRITO ==")
        return 0

    differences = diff_outputs(plan, OUT_DIR)
    if differences:
        for difference in differences:
            fail(difference)
        print(f"== DESINCRONIZADO: {len(differences)} diferencia(s) (ejecuta --write) ==")
        return 1

    for path in sorted(plan, key=lambda item: Path(item).name):
        ok(f"{Path(path).name} (sincronizado)")
    print("== SINCRONIZADO ==")
    return 0


if __name__ == "__main__":
    sys.exit(main())
