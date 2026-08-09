import subprocess
import sys

import pytest

from harness.scaffold import new_paper
from harness.spec import SpecError, load_spec


def test_scaffold_creates_loadable_spec(tmp_path):
    d = new_paper(tmp_path, "new2026")
    spec = load_spec(d)  # template must be valid out of the box
    assert spec.id == "new2026"


def test_scaffold_script_runs_and_emits_value(tmp_path):
    d = new_paper(tmp_path, "new2026")
    proc = subprocess.run(
        [sys.executable, str(d / "reproduce.py"), "--seed", "1"],
        capture_output=True, text=True, timeout=30,
    )
    assert proc.returncode == 0
    assert '"value"' in proc.stdout


def test_scaffold_refuses_overwrite(tmp_path):
    new_paper(tmp_path, "new2026")
    with pytest.raises(FileExistsError):
        new_paper(tmp_path, "new2026")
