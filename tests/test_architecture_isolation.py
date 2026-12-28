"""Guardrail tests verifying Track A and Track B remain strictly isolated."""

from __future__ import annotations

import ast
from pathlib import Path

APP_DIR = Path(__file__).resolve().parent.parent / "backend" / "app"


def _collect_imports(package_dir: Path) -> set[str]:
    imports: set[str] = set()
    for py_file in package_dir.rglob("*.py"):
        tree = ast.parse(py_file.read_text(encoding="utf-8"), filename=str(py_file))
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    imports.add(alias.name)
            elif isinstance(node, ast.ImportFrom) and node.module:
                imports.add(node.module)
    return imports


def test_positional_does_not_import_intraday() -> None:
    imports = _collect_imports(APP_DIR / "positional")
    forbidden = [mod for mod in imports if mod.startswith("app.intraday")]
    assert forbidden == [], f"positional must not import intraday: {forbidden}"


def test_intraday_does_not_import_positional() -> None:
    imports = _collect_imports(APP_DIR / "intraday")
    forbidden = [mod for mod in imports if mod.startswith("app.positional")]
    assert forbidden == [], f"intraday must not import positional: {forbidden}"


def test_shared_does_not_import_track_specific_packages() -> None:
    imports = _collect_imports(APP_DIR / "shared")
    forbidden = [
        mod
        for mod in imports
        if mod.startswith("app.positional") or mod.startswith("app.intraday")
    ]
    assert forbidden == [], f"shared must not import track packages: {forbidden}"
