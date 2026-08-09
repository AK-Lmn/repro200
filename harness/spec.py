"""Load and validate paper.toml files."""

from __future__ import annotations

import tomllib
from dataclasses import dataclass, field
from pathlib import Path

COMPARISONS = ("within", "ge", "le")
TOLERANCE_KINDS = ("abs", "rel")


class SpecError(Exception):
    """A paper.toml is missing or invalid."""


@dataclass
class PaperSpec:
    id: str
    title: str
    authors: list[str]
    year: int
    url: str
    statement: str
    expected: float
    comparison: str
    directory: Path
    venue: str = ""
    tolerance: float = 0.0
    tolerance_kind: str = "abs"
    seed: int = 0
    timeout_s: float = 120.0
    extra: dict = field(default_factory=dict)

    @property
    def script(self) -> Path:
        return self.directory / "reproduce.py"


def _require(table: dict, section: str, key: str, kind, errors: list[str]):
    value = table.get(key)
    if value is None:
        errors.append(f"[{section}] missing required key '{key}'")
        return None
    if kind is float and isinstance(value, int) and not isinstance(value, bool):
        value = float(value)
    if not isinstance(value, kind):
        errors.append(f"[{section}].{key} must be {kind.__name__}, got {type(value).__name__}")
        return None
    return value


def load_spec(directory: Path) -> PaperSpec:
    """Parse papers/<id>/paper.toml, raising SpecError with every problem found."""
    toml_path = directory / "paper.toml"
    if not toml_path.is_file():
        raise SpecError(f"{directory.name}: paper.toml not found")
    try:
        data = tomllib.loads(toml_path.read_text(encoding="utf-8"))
    except tomllib.TOMLDecodeError as exc:
        raise SpecError(f"{directory.name}: paper.toml is not valid TOML: {exc}") from exc

    errors: list[str] = []
    paper = data.get("paper", {})
    claim = data.get("claim", {})
    run = data.get("run", {})

    pid = _require(paper, "paper", "id", str, errors)
    title = _require(paper, "paper", "title", str, errors)
    authors = _require(paper, "paper", "authors", list, errors)
    year = _require(paper, "paper", "year", int, errors)
    url = _require(paper, "paper", "url", str, errors)

    statement = _require(claim, "claim", "statement", str, errors)
    expected = _require(claim, "claim", "expected", float, errors)
    comparison = _require(claim, "claim", "comparison", str, errors)

    if comparison is not None and comparison not in COMPARISONS:
        errors.append(f"[claim].comparison must be one of {COMPARISONS}, got '{comparison}'")
    tolerance = claim.get("tolerance")
    tolerance_kind = claim.get("tolerance_kind", "abs")
    if comparison == "within":
        if not isinstance(tolerance, (int, float)) or isinstance(tolerance, bool) or tolerance <= 0:
            errors.append("[claim].tolerance must be a positive number when comparison = 'within'")
        if tolerance_kind not in TOLERANCE_KINDS:
            errors.append(f"[claim].tolerance_kind must be one of {TOLERANCE_KINDS}, got '{tolerance_kind}'")

    if pid is not None and pid != directory.name:
        errors.append(f"[paper].id '{pid}' must match directory name '{directory.name}'")

    if not (directory / "reproduce.py").is_file():
        errors.append("reproduce.py not found next to paper.toml")

    if errors:
        raise SpecError(f"{directory.name}: " + "; ".join(errors))

    return PaperSpec(
        id=pid,
        title=title,
        authors=[str(a) for a in authors],
        year=year,
        venue=str(paper.get("venue", "")),
        url=url,
        statement=statement,
        expected=float(expected),
        comparison=comparison,
        tolerance=float(tolerance or 0.0),
        tolerance_kind=tolerance_kind,
        seed=int(run.get("seed", 0)),
        timeout_s=float(run.get("timeout_s", 120)),
        directory=directory,
    )


def discover(papers_dir: Path) -> list[Path]:
    """Return sorted paper directories (anything containing a paper.toml)."""
    if not papers_dir.is_dir():
        return []
    return sorted(p for p in papers_dir.iterdir() if (p / "paper.toml").is_file())
