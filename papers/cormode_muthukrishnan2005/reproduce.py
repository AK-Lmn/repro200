"""Cormode & Muthukrishnan (2005): Count-Min point queries.

For an insertion-only stream, the estimate of an item frequency never falls
below its true frequency. With width ceil(e/epsilon) and depth
ceil(ln(1/delta)), its additive error is at most epsilon times the stream's
L1 norm with probability at least 1-delta.

We build that sketch over a fixed, skewed stream, query every item, verify the
one-sided property, and report the worst additive error divided by stream
length. The seeded pairwise-independent hashes make the run deterministic.
"""
import argparse
import json
import math
import random

EPSILON = 0.02
DELTA = 0.01
WIDTH = math.ceil(math.e / EPSILON)
DEPTH = math.ceil(math.log(1 / DELTA))
UNIVERSE = 512
STREAM_LENGTH = 50_000
PRIME = (1 << 61) - 1


class CountMinSketch:
    def __init__(self, seed: int) -> None:
        rng = random.Random(seed)
        self.table = [[0] * WIDTH for _ in range(DEPTH)]
        self.hashes = [
            (rng.randrange(1, PRIME), rng.randrange(PRIME))
            for _ in range(DEPTH)
        ]

    @staticmethod
    def _bucket(item: int, coefficients: tuple[int, int]) -> int:
        a, b = coefficients
        return ((a * item + b) % PRIME) % WIDTH

    def add(self, item: int) -> None:
        for row, coefficients in zip(self.table, self.hashes):
            row[self._bucket(item, coefficients)] += 1

    def estimate(self, item: int) -> int:
        return min(
            row[self._bucket(item, coefficients)]
            for row, coefficients in zip(self.table, self.hashes)
        )


def run(seed: int) -> dict:
    sketch = CountMinSketch(seed)
    truth = [0] * UNIVERSE
    stream_rng = random.Random(2005)

    for _ in range(STREAM_LENGTH):
        item = min(int(UNIVERSE * stream_rng.random() ** 2), UNIVERSE - 1)
        truth[item] += 1
        sketch.add(item)

    estimates = [sketch.estimate(item) for item in range(UNIVERSE)]
    if any(estimate < exact for estimate, exact in zip(estimates, truth)):
        raise AssertionError("Count-Min estimate undercounted an item")

    max_error = max(estimate - exact for estimate, exact in zip(estimates, truth))
    error_limit = EPSILON * STREAM_LENGTH
    if max_error > error_limit:
        raise AssertionError("Count-Min additive error exceeded epsilon * stream length")

    return {
        "paper": "cormode_muthukrishnan2005",
        "value": max_error / STREAM_LENGTH,
        "epsilon": EPSILON,
        "delta": DELTA,
        "width": WIDTH,
        "depth": DEPTH,
        "max_additive_error": max_error,
        "error_limit": error_limit,
        "stream_length": STREAM_LENGTH,
        "no_undercount": True,
        "bound_holds": True,
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()
    print(json.dumps(run(args.seed)))


if __name__ == "__main__":
    main()
