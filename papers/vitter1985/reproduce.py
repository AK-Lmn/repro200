"""Vitter (1985): Algorithm R maintains a uniform random sample of size n
from a stream of unknown length in one pass — item t (1-indexed, t > n) is
kept with probability n/t and evicts a uniformly random reservoir slot, and
the invariant that every item seen so far is present with probability
exactly n/t survives each step. At end of stream every item has inclusion
probability exactly n/N.

The interesting item is the LAST one: naive schemes over- or under-sample
late arrivals. We run 50,000 independent passes over a 100-item stream with
a 10-slot reservoir and report the empirical inclusion frequency of the
final item. The invariant says 10/100 = 0.1; the tolerance (±0.005) is
~3.7 standard errors of a Binomial(50000, 0.1) frequency. The JSON extras
report the first item's frequency and the worst deviation across all 100
positions, so a positional bias anywhere would be visible.
"""
import argparse
import json
import random

STREAM_LEN = 100
RESERVOIR = 10
TRIALS = 50_000


def one_pass(rng: random.Random) -> list[int]:
    reservoir = list(range(RESERVOIR))
    for t in range(RESERVOIR, STREAM_LEN):
        slot = rng.randrange(t + 1)     # keep item t with probability n/(t+1)
        if slot < RESERVOIR:
            reservoir[slot] = t
    return reservoir


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()
    rng = random.Random(args.seed)

    counts = [0] * STREAM_LEN
    for _ in range(TRIALS):
        for item in one_pass(rng):
            counts[item] += 1

    freqs = [c / TRIALS for c in counts]
    target = RESERVOIR / STREAM_LEN
    print(json.dumps({
        "paper": "vitter1985",
        "value": freqs[-1],
        "first_item_freq": freqs[0],
        "max_abs_deviation": round(max(abs(f - target) for f in freqs), 6),
        "trials": TRIALS,
    }))


if __name__ == "__main__":
    main()
