from pathlib import Path

from harness.runner import check_all, run_paper
from harness.spec import load_spec

ROOT = Path(__file__).resolve().parent.parent

TOML = """\
[paper]
id = "{pid}"
title = "T"
authors = ["A"]
year = 1999
url = "https://example.org"

[claim]
statement = "S"
expected = 0.5
comparison = "within"
tolerance = 0.1

[run]
seed = 7
timeout_s = 20
"""

GOOD_SCRIPT = """\
import argparse, json
p = argparse.ArgumentParser(); p.add_argument("--seed", type=int)
p.parse_args()
print("some progress noise")
print(json.dumps({"value": 0.52}))
"""


def make_paper(tmp_path, pid="doe1999", script=GOOD_SCRIPT):
    d = tmp_path / pid
    d.mkdir()
    (d / "paper.toml").write_text(TOML.format(pid=pid))
    (d / "reproduce.py").write_text(script)
    return d


def test_passing_paper(tmp_path):
    result = run_paper(load_spec(make_paper(tmp_path)))
    assert result.ok
    assert result.value == 0.52
    assert result.problems == []


def test_value_out_of_tolerance(tmp_path):
    script = GOOD_SCRIPT.replace("0.52", "0.9")
    result = run_paper(load_spec(make_paper(tmp_path, script=script)))
    assert not result.ok
    assert any("claim check failed" in p for p in result.problems)


def test_crash_reported(tmp_path):
    result = run_paper(load_spec(make_paper(tmp_path, script="raise SystemExit(3)\n")))
    assert not result.ok
    assert any("exit code 3" in p for p in result.problems)


def test_bad_output_reported(tmp_path):
    result = run_paper(load_spec(make_paper(tmp_path, script="print('not json')\n")))
    assert not result.ok
    assert any("not JSON" in p for p in result.problems)


def test_non_stdlib_import_blocks_run(tmp_path):
    script = "import numpy\n" + GOOD_SCRIPT
    result = run_paper(load_spec(make_paper(tmp_path, script=script)))
    assert not result.ok
    assert any("non-stdlib import: numpy" in p for p in result.problems)


def test_line_budget_enforced(tmp_path):
    script = GOOD_SCRIPT + "\n".join(f"x{i} = {i}" for i in range(201)) + "\n"
    result = run_paper(load_spec(make_paper(tmp_path, script=script)))
    assert not result.ok
    assert any("budget 200" in p for p in result.problems)


def test_check_all_flags_invalid_spec(tmp_path):
    make_paper(tmp_path)
    bad = tmp_path / "bad2000"
    bad.mkdir()
    (bad / "paper.toml").write_text("[paper]\nid='bad2000'\n")
    pairs, all_ok = check_all(tmp_path)
    assert not all_ok
    by_id = {r.id: r for _, r in pairs}
    assert by_id["doe1999"].ok
    assert not by_id["bad2000"].ok


def test_check_all_unknown_id(tmp_path):
    make_paper(tmp_path)
    pairs, all_ok = check_all(tmp_path, only=["nope1900"])
    assert not all_ok
    assert pairs[0].__class__  # one synthetic failure entry
    assert pairs[0][1].problems == ["no such paper directory"]


def test_karger_integration_runs_fast():
    """End-to-end on the quickest real paper in the repo."""
    spec = load_spec(ROOT / "papers" / "karger1993")
    result = run_paper(spec)
    assert result.ok, result.problems
    assert result.value >= spec.expected
