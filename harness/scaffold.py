"""`python -m harness new <id>` — scaffold a new paper directory."""

from __future__ import annotations

from pathlib import Path

PAPER_TOML = '''\
[paper]
id = "{pid}"
title = "TODO: paper title"
authors = ["TODO"]
year = 2000
venue = ""
url = "https://doi.org/TODO"

[claim]
# One sentence: the quantitative claim your script reproduces.
statement = "TODO"
# The paper's headline number (or an exactly derivable instance of it).
expected = 0.0
# "within" (± tolerance), "ge" (value must be >= expected), or "le".
comparison = "within"
tolerance = 0.01
tolerance_kind = "abs"   # or "rel"

[run]
seed = 42
timeout_s = 120
'''

REPRODUCE_PY = '''\
"""TODO: 2-5 sentences — what the paper claims and how this script checks it.

Reproduces: <author year>, "<title>".
Headline number: <what `value` measures and why the tolerance is fair>.
"""
import argparse
import json
import random


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()
    rng = random.Random(args.seed)

    value = rng.random()  # TODO: the actual reproduction

    print(json.dumps({{"paper": "{pid}", "value": value}}))


if __name__ == "__main__":
    main()
'''


def new_paper(papers_dir: Path, pid: str) -> Path:
    directory = papers_dir / pid
    if directory.exists():
        raise FileExistsError(f"{directory} already exists")
    directory.mkdir(parents=True)
    (directory / "paper.toml").write_text(PAPER_TOML.format(pid=pid), encoding="utf-8")
    (directory / "reproduce.py").write_text(REPRODUCE_PY.format(pid=pid), encoding="utf-8")
    return directory
