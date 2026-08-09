"""Run one reproduction end to end and judge it against its claim."""

from __future__ import annotations

import json
import subprocess
import sys
import time
from dataclasses import dataclass, field
from pathlib import Path

from .checks import compare, static_problems
from .spec import PaperSpec, SpecError, discover, load_spec


@dataclass
class Result:
    id: str
    ok: bool
    value: float | None = None
    seconds: float = 0.0
    detail: str = ""
    problems: list[str] = field(default_factory=list)

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "ok": self.ok,
            "value": self.value,
            "seconds": round(self.seconds, 3),
            "detail": self.detail,
            "problems": self.problems,
        }


def run_paper(spec: PaperSpec) -> Result:
    result = Result(id=spec.id, ok=False)
    result.problems = static_problems(spec)
    if result.problems:
        return result

    cmd = [sys.executable, str(spec.script), "--seed", str(spec.seed)]
    start = time.monotonic()
    try:
        proc = subprocess.run(
            cmd, capture_output=True, text=True, timeout=spec.timeout_s,
            cwd=spec.directory,
        )
    except subprocess.TimeoutExpired:
        result.seconds = time.monotonic() - start
        result.problems.append(f"timed out after {spec.timeout_s:g}s")
        return result
    result.seconds = time.monotonic() - start

    if proc.returncode != 0:
        tail = (proc.stderr or proc.stdout).strip().splitlines()[-3:]
        result.problems.append(
            f"exit code {proc.returncode}: " + " | ".join(tail) if tail else f"exit code {proc.returncode}"
        )
        return result

    lines = [ln for ln in proc.stdout.strip().splitlines() if ln.strip()]
    if not lines:
        result.problems.append("no stdout — last line must be a JSON object with a 'value' key")
        return result
    try:
        payload = json.loads(lines[-1])
        value = float(payload["value"])
    except (json.JSONDecodeError, KeyError, TypeError, ValueError):
        result.problems.append(f"last stdout line is not JSON with a numeric 'value': {lines[-1][:120]!r}")
        return result

    result.value = value
    result.ok, result.detail = compare(value, spec)
    if not result.ok:
        result.problems.append("claim check failed: " + result.detail)
    return result


def check_all(papers_dir: Path, only: list[str] | None = None) -> tuple[list[tuple[PaperSpec | None, Result]], bool]:
    """Run every paper (or the given ids). Returns ([(spec, result)], all_ok)."""
    pairs: list[tuple[PaperSpec | None, Result]] = []
    dirs = discover(papers_dir)
    if only:
        known = {d.name for d in dirs}
        for pid in only:
            if pid not in known:
                pairs.append((None, Result(id=pid, ok=False, problems=["no such paper directory"])))
        dirs = [d for d in dirs if d.name in set(only)]
    for directory in dirs:
        try:
            spec = load_spec(directory)
        except SpecError as exc:
            pairs.append((None, Result(id=directory.name, ok=False, problems=[str(exc)])))
            continue
        pairs.append((spec, run_paper(spec)))
    all_ok = bool(pairs) and all(r.ok for _, r in pairs)
    return pairs, all_ok
