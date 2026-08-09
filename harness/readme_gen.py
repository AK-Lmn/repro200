"""Regenerate the reproduction table in README.md between marker comments."""

from __future__ import annotations

from pathlib import Path

from .runner import Result
from .spec import PaperSpec

BEGIN = "<!-- repro200:begin -->"
END = "<!-- repro200:end -->"


def _fmt(x: float | None) -> str:
    return "—" if x is None else f"{x:.4g}"


def _claim_cell(spec: PaperSpec) -> str:
    if spec.comparison == "ge":
        return f"≥ {spec.expected:.4g}"
    if spec.comparison == "le":
        return f"≤ {spec.expected:.4g}"
    tol = f"±{spec.tolerance:g}" if spec.tolerance_kind == "abs" else f"±{spec.tolerance:.0%}"
    return f"{spec.expected:.4g} {tol}"


def render_table(pairs: list[tuple[PaperSpec | None, Result]]) -> str:
    rows = [
        "| Paper | Year | Headline claim | Expected | Reproduced | Status |",
        "|---|---|---|---|---|---|",
    ]
    for spec, result in pairs:
        status = "✅" if result.ok else "❌"
        if spec is None:
            rows.append(f"| `{result.id}` | — | *invalid spec* | — | — | {status} |")
            continue
        title = f"[{spec.title}]({spec.url})" if spec.url else spec.title
        rows.append(
            f"| {title} | {spec.year} | {spec.statement} "
            f"| {_claim_cell(spec)} | {_fmt(result.value)} | {status} |"
        )
    return "\n".join(rows)


def update_readme(readme: Path, pairs, check: bool = False) -> bool:
    """Rewrite the marker section. With check=True, return whether it was already current."""
    text = readme.read_text(encoding="utf-8")
    if BEGIN not in text or END not in text:
        raise RuntimeError(f"{readme} is missing the {BEGIN} / {END} markers")
    head, rest = text.split(BEGIN, 1)
    _, tail = rest.split(END, 1)
    new = head + BEGIN + "\n" + render_table(pairs) + "\n" + END + tail
    if check:
        return new == text
    if new != text:
        readme.write_text(new, encoding="utf-8")
    return True
