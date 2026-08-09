"""CLI: python -m harness {check,readme,new}"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from .readme_gen import update_readme
from .runner import check_all
from .scaffold import new_paper

ROOT = Path(__file__).resolve().parent.parent
PAPERS = ROOT / "papers"
README = ROOT / "README.md"


def cmd_check(args: argparse.Namespace) -> int:
    pairs, all_ok = check_all(PAPERS, only=args.ids or None)
    if not pairs:
        print("no papers found", file=sys.stderr)
        return 1
    for _, result in pairs:
        mark = "PASS" if result.ok else "FAIL"
        line = f"[{mark}] {result.id:<24} {result.seconds:6.2f}s  {result.detail}"
        print(line)
        for problem in result.problems:
            print(f"       - {problem}")
    if args.json:
        Path(args.json).write_text(
            json.dumps([r.to_dict() for _, r in pairs], indent=2) + "\n", encoding="utf-8"
        )
    print(f"\n{sum(r.ok for _, r in pairs)}/{len(pairs)} reproductions pass")
    return 0 if all_ok else 1


def cmd_readme(args: argparse.Namespace) -> int:
    pairs, all_ok = check_all(PAPERS)
    if args.check:
        current = update_readme(README, pairs, check=True)
        if not current:
            print("README table is stale — run: python -m harness readme", file=sys.stderr)
            return 1
        print("README table is up to date")
        return 0 if all_ok else 1
    update_readme(README, pairs)
    print(f"README table regenerated ({len(pairs)} papers)")
    return 0 if all_ok else 1


def cmd_new(args: argparse.Namespace) -> int:
    directory = new_paper(PAPERS, args.id)
    print(f"scaffolded {directory.relative_to(ROOT)}/")
    print("edit paper.toml and reproduce.py, then: python -m harness check", args.id)
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="harness", description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)

    p_check = sub.add_parser("check", help="run reproductions and verify claims")
    p_check.add_argument("ids", nargs="*", help="paper ids (default: all)")
    p_check.add_argument("--json", help="also write results to this JSON file")
    p_check.set_defaults(func=cmd_check)

    p_readme = sub.add_parser("readme", help="regenerate the README table")
    p_readme.add_argument("--check", action="store_true", help="fail if the table is stale")
    p_readme.set_defaults(func=cmd_readme)

    p_new = sub.add_parser("new", help="scaffold a new paper directory")
    p_new.add_argument("id", help="paper id, e.g. bloom1970")
    p_new.set_defaults(func=cmd_new)

    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
