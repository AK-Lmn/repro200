from pathlib import Path

import pytest

from harness.readme_gen import BEGIN, END, render_table, update_readme
from harness.runner import Result
from harness.spec import PaperSpec


def spec(pid="doe1999", **overrides):
    base = dict(
        id=pid, title="A Paper", authors=["A"], year=1999,
        url="https://example.org", statement="claim", expected=0.5,
        comparison="within", tolerance=0.1, tolerance_kind="abs",
        directory=Path("."),
    )
    base.update(overrides)
    return PaperSpec(**base)


def test_render_table_rows():
    pairs = [
        (spec(), Result(id="doe1999", ok=True, value=0.52)),
        (spec("roe2001", comparison="ge"), Result(id="roe2001", ok=False, value=0.4)),
        (None, Result(id="broken1990", ok=False, problems=["bad spec"])),
    ]
    table = render_table(pairs)
    assert "[A Paper](https://example.org)" in table
    assert "0.5 ±0.1" in table
    assert "≥ 0.5" in table
    assert "✅" in table and "❌" in table
    assert "*invalid spec*" in table


def test_update_readme_roundtrip(tmp_path):
    readme = tmp_path / "README.md"
    readme.write_text(f"# t\n\n{BEGIN}\nstale\n{END}\n\ntail\n")
    pairs = [(spec(), Result(id="doe1999", ok=True, value=0.52))]
    update_readme(readme, pairs)
    text = readme.read_text()
    assert "stale" not in text
    assert "A Paper" in text and text.endswith("tail\n")
    # now current
    assert update_readme(readme, pairs, check=True)


def test_update_readme_check_detects_stale(tmp_path):
    readme = tmp_path / "README.md"
    readme.write_text(f"{BEGIN}\nstale\n{END}\n")
    pairs = [(spec(), Result(id="doe1999", ok=True, value=0.52))]
    assert not update_readme(readme, pairs, check=True)
    assert "stale" in readme.read_text()  # check mode must not write


def test_update_readme_requires_markers(tmp_path):
    readme = tmp_path / "README.md"
    readme.write_text("no markers here\n")
    with pytest.raises(RuntimeError, match="markers"):
        update_readme(readme, [], check=True)
