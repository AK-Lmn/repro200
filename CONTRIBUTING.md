# Contributing a paper

**One paper per PR.** A PR adds exactly one `papers/<id>/` directory (and the regenerated README table row). This keeps review focused: one claim, one script, one diff.

## Choosing a paper

Good candidates have a **quantitative headline claim** that a short, deterministic, CPU-cheap program can check:

- An accuracy/error guarantee (HyperLogLog's `1.04/√m`, Bloom's false-positive formula)
- A probability bound (Karger's `≥ 2/(n(n−1))`)
- An unbiasedness/consistency claim (MinHash = Jaccard, MCMC recovers the target moment)
- An exactly derivable instance of a qualitative claim is fine, if the derivation is in the docstring (see `bergstra2012`)

Poor candidates: claims that need GPUs, datasets that must be downloaded, results that depend on wall-clock or hardware, or papers whose headline is a benchmark table you can't recompute.

## The rules

1. **≤ 200 code lines** in `reproduce.py` (blank lines and `#` comments are free; docstrings count). The point is readability, not golf — spend the budget on clarity.
2. **Stdlib only.** No third-party imports; CI rejects them. This is what keeps every reproduction runnable in 2036.
3. **Standalone.** `python reproduce.py --seed 42` must work from the paper directory with no setup. Accept `--seed` even if unused.
4. **Deterministic.** Same seed ⇒ same output, on any platform. Use `random.Random(seed)` and `hashlib` — never the built-in `hash()` (randomized per process) or wall-clock anything.
5. **Output contract.** Last stdout line is a JSON object with a numeric `"value"`. Extra keys (theory value, trial counts, acceptance rates) are encouraged — they make failures diagnosable.
6. **Honest tolerance.** The tolerance must be defensible from the statistics of your simulation (e.g. a few standard errors of your estimator), stated or derivable from the docstring. A tolerance wide enough to pass a broken implementation defeats the repo.
7. **Docstring = mini-abstract.** Top of `reproduce.py`: what the paper claims, how this script instantiates it, and what `value` measures. A reader should not need the paper to follow the code.
8. **Fast.** Target ≤ 30 s on a laptop; hard timeout is in `paper.toml` (keep it ≤ 120 s).

## paper.toml

```toml
[paper]
id = "lastname2003"        # must equal the directory name
title = "..."
authors = ["..."]
year = 2003
venue = ""                  # optional
url = "https://doi.org/..." # DOI or stable open-access link

[claim]
statement = "One sentence, with the number in it"
expected = 0.123
comparison = "within"       # within | ge | le
tolerance = 0.01            # required for "within"
tolerance_kind = "abs"      # abs | rel

[run]
seed = 42
timeout_s = 60
```

## Checklist before opening the PR

```bash
python -m harness check <id>     # your paper passes
python -m harness check          # nothing else broke
python -m harness readme         # table regenerated (commit the README change)
python -m pytest -q              # harness tests still pass
```

CI runs exactly these, on Python 3.11–3.13, plus a weekly scheduled re-run of everything — your reproduction is signing up to keep passing forever.
