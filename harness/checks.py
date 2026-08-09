"""Static checks (line budget, stdlib-only imports) and the tolerance comparison."""

from __future__ import annotations

import ast
import sys
from pathlib import Path

from . import MAX_CODE_LINES
from .spec import PaperSpec


def count_code_lines(path: Path) -> int:
    """Count non-blank, non-comment lines. Docstrings count against the budget."""
    n = 0
    for line in path.read_text(encoding="utf-8").splitlines():
        stripped = line.strip()
        if stripped and not stripped.startswith("#"):
            n += 1
    return n


def stdlib_violations(path: Path) -> list[str]:
    """Return imported top-level modules that are not in the standard library."""
    tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
    bad = []
    for node in ast.walk(tree):
        names: list[str] = []
        if isinstance(node, ast.Import):
            names = [alias.name.split(".")[0] for alias in node.names]
        elif isinstance(node, ast.ImportFrom):
            if node.level:  # relative import — reproduce.py must be standalone
                bad.append("." * node.level + (node.module or ""))
                continue
            if node.module:
                names = [node.module.split(".")[0]]
        for name in names:
            if name not in sys.stdlib_module_names and name not in bad:
                bad.append(name)
    return bad


def compare(value: float, spec: PaperSpec) -> tuple[bool, str]:
    """Check a reproduced value against the claim. Returns (ok, human detail)."""
    if spec.comparison == "ge":
        ok = value >= spec.expected
        return ok, f"value {value:.6g} {'≥' if ok else '<'} expected bound {spec.expected:.6g}"
    if spec.comparison == "le":
        ok = value <= spec.expected
        return ok, f"value {value:.6g} {'≤' if ok else '>'} expected bound {spec.expected:.6g}"
    # within
    delta = abs(value - spec.expected)
    if spec.tolerance_kind == "rel":
        limit = spec.tolerance * abs(spec.expected)
        kind = f"rel tol {spec.tolerance:g}"
    else:
        limit = spec.tolerance
        kind = f"abs tol {spec.tolerance:g}"
    ok = delta <= limit
    return ok, (
        f"value {value:.6g} vs expected {spec.expected:.6g} "
        f"(|Δ| = {delta:.3g}, limit {limit:.3g}, {kind})"
    )


def static_problems(spec: PaperSpec) -> list[str]:
    """All static-format violations for a paper (empty list = clean)."""
    problems = []
    lines = count_code_lines(spec.script)
    if lines > MAX_CODE_LINES:
        problems.append(f"reproduce.py has {lines} code lines (budget {MAX_CODE_LINES})")
    try:
        for name in stdlib_violations(spec.script):
            problems.append(f"non-stdlib import: {name}")
    except SyntaxError as exc:
        problems.append(f"reproduce.py does not parse: {exc}")
    return problems
