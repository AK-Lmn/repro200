from pathlib import Path

import pytest

from harness.spec import SpecError, discover, load_spec

VALID = """\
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
tolerance_kind = "abs"

[run]
seed = 7
timeout_s = 5
"""


def make_paper(tmp_path: Path, pid: str = "doe1999", toml: str | None = None) -> Path:
    d = tmp_path / pid
    d.mkdir()
    (d / "paper.toml").write_text(toml if toml is not None else VALID.format(pid=pid))
    (d / "reproduce.py").write_text("print('{\"value\": 0.5}')\n")
    return d


def test_valid_spec_loads(tmp_path):
    spec = load_spec(make_paper(tmp_path))
    assert spec.id == "doe1999"
    assert spec.expected == 0.5
    assert spec.seed == 7
    assert spec.timeout_s == 5


def test_missing_toml(tmp_path):
    d = tmp_path / "x"
    d.mkdir()
    with pytest.raises(SpecError, match="paper.toml not found"):
        load_spec(d)


def test_id_must_match_directory(tmp_path):
    d = make_paper(tmp_path, "actual", toml=VALID.format(pid="other"))
    with pytest.raises(SpecError, match="must match directory"):
        load_spec(d)


def test_missing_required_keys_all_reported(tmp_path):
    d = make_paper(tmp_path, toml="[paper]\nid = 'doe1999'\n")
    with pytest.raises(SpecError) as exc:
        load_spec(d)
    msg = str(exc.value)
    assert "title" in msg and "statement" in msg and "expected" in msg


def test_bad_comparison(tmp_path):
    toml = VALID.format(pid="doe1999").replace('"within"', '"approx"')
    with pytest.raises(SpecError, match="comparison must be one of"):
        load_spec(make_paper(tmp_path, toml=toml))


def test_within_requires_tolerance(tmp_path):
    toml = VALID.format(pid="doe1999").replace("tolerance = 0.1\n", "")
    with pytest.raises(SpecError, match="tolerance must be a positive number"):
        load_spec(make_paper(tmp_path, toml=toml))


def test_ge_needs_no_tolerance(tmp_path):
    toml = VALID.format(pid="doe1999").replace('"within"', '"ge"').replace("tolerance = 0.1\n", "")
    spec = load_spec(make_paper(tmp_path, toml=toml))
    assert spec.comparison == "ge"


def test_missing_reproduce_py(tmp_path):
    d = make_paper(tmp_path)
    (d / "reproduce.py").unlink()
    with pytest.raises(SpecError, match="reproduce.py not found"):
        load_spec(d)


def test_discover_sorted(tmp_path):
    make_paper(tmp_path, "b2000", toml=VALID.format(pid="b2000"))
    make_paper(tmp_path, "a1999", toml=VALID.format(pid="a1999"))
    (tmp_path / "not-a-paper").mkdir()
    assert [d.name for d in discover(tmp_path)] == ["a1999", "b2000"]
