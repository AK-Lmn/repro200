"""Bergstra & Bengio (2012): when an objective has low effective
dimensionality — only some hyper-parameters matter — random search finds
better configurations than grid search at the same budget, because grid
search wastes its budget re-testing the same few values of the parameters
that matter (the paper's Figure 1 argument).

Canonical instance: f(x, y) = -|x - 0.7| on [0,1]^2 depends on x only.
A 16-point 4x4 grid sees just 4 distinct x values (best: |0.625-0.7| =
0.075), while 16 random points see 16. Random wins iff any draw lands in
(0.625, 0.775), so P(win) = 1 - 0.85^16 = 0.92568 exactly. We simulate
5,000 head-to-head budgets of 16 and report the empirical win rate.
"""
import argparse
import json
import random

TRIALS = 5_000
BUDGET = 16
TARGET = 0.7
GRID_X = [1 / 8, 3 / 8, 5 / 8, 7 / 8]  # each repeated 4x across the y grid


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()
    rng = random.Random(args.seed)

    grid_best = max(-abs(x - TARGET) for x in GRID_X)
    wins = 0
    for _ in range(TRIALS):
        random_best = max(-abs(rng.random() - TARGET) for _ in range(BUDGET))
        if random_best > grid_best:
            wins += 1

    exact = 1 - (1 - 2 * abs(grid_best)) ** BUDGET  # 1 - 0.85^16
    print(json.dumps({
        "paper": "bergstra2012",
        "value": wins / TRIALS,
        "exact": round(exact, 6),
        "trials": TRIALS,
    }))


if __name__ == "__main__":
    main()
