from pathlib import Path

from harness.checks import compare, count_code_lines, stdlib_violations
from harness.spec import PaperSpec


def make_spec(**overrides) -> PaperSpec:
    base = dict(
        id="doe1999", title="T", authors=["A"], year=1999, url="u",
        statement="S", expected=1.0, comparison="within",
        tolerance=0.1, tolerance_kind="abs", directory=Path("."),
    )
    base.update(overrides)
    return PaperSpec(**base)


def test_count_code_lines_skips_blanks_and_comments(tmp_path):
    f = tmp_path / "x.py"
    f.write_text("# comment\n\nimport json\n\n  # indented comment\nx = 1\n")
    assert count_code_lines(f) == 2


def test_count_code_lines_counts_docstrings(tmp_path):
    f = tmp_path / "x.py"
    f.write_text('"""doc\nstring\n"""\nx = 1\n')
    assert count_code_lines(f) == 4


def test_stdlib_ok(tmp_path):
    f = tmp_path / "x.py"
    f.write_text("import json\nimport hashlib\nfrom pathlib import Path\n")
    assert stdlib_violations(f) == []


def test_stdlib_flags_third_party(tmp_path):
    f = tmp_path / "x.py"
    f.write_text("import numpy\nfrom scipy.stats import norm\nimport json\n")
    assert stdlib_violations(f) == ["numpy", "scipy"]


def test_stdlib_flags_relative_import(tmp_path):
    f = tmp_path / "x.py"
    f.write_text("from . import helper\n")
    assert stdlib_violations(f) == ["."]


def test_compare_within_abs():
    spec = make_spec()
    assert compare(1.05, spec)[0]
    assert not compare(1.2, spec)[0]


def test_compare_within_rel():
    spec = make_spec(expected=100.0, tolerance=0.1, tolerance_kind="rel")
    assert compare(109.0, spec)[0]
    assert not compare(111.0, spec)[0]


def test_compare_ge():
    spec = make_spec(comparison="ge", expected=0.5)
    assert compare(0.5, spec)[0]
    assert compare(0.9, spec)[0]
    assert not compare(0.49, spec)[0]


def test_compare_le():
    spec = make_spec(comparison="le", expected=0.5)
    assert compare(0.5, spec)[0]
    assert not compare(0.51, spec)[0]
