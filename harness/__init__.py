"""repro200 — a harness for 200-line paper reproductions.

Each paper lives in papers/<id>/ as two files:
  paper.toml    metadata + the headline claim (expected value, tolerance)
  reproduce.py  a standalone stdlib-only script, <= 200 code lines,
                that prints a JSON object with a "value" key on its
                last stdout line.

The harness re-runs every reproduction and checks the value still
lands within tolerance of the paper's headline number.
"""

__version__ = "0.1.0"

MAX_CODE_LINES = 200
