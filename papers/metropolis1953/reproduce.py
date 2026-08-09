"""Metropolis, Rosenbluth, Rosenbluth, Teller & Teller (1953): proposing a
random move and accepting it with probability min(1, p(x')/p(x)) produces
samples from p — the original Markov chain Monte Carlo result. The paper
used it to average observables over the Boltzmann distribution of hard
disks; the identical mechanism computes expectations under any density
known up to a constant.

We run the paper's random-walk scheme (uniform displacement proposal,
min(1, ratio) acceptance) targeting a standard normal, and check that the
chain average of x^2 recovers the exact second moment E[x^2] = 1.
"""
import argparse
import json
import math
import random

STEPS = 200_000
BURN_IN = 10_000
DELTA = 1.0  # proposal half-width, as in the paper's alpha*delta moves


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()
    rng = random.Random(args.seed)

    def log_p(x: float) -> float:
        return -0.5 * x * x  # standard normal, up to a constant

    x = 0.0
    accepted = 0
    total = 0.0
    for step in range(BURN_IN + STEPS):
        proposal = x + rng.uniform(-DELTA, DELTA)
        if math.log(rng.random()) < log_p(proposal) - log_p(x):
            x = proposal
            accepted += 1
        if step >= BURN_IN:
            total += x * x

    second_moment = total / STEPS
    print(json.dumps({
        "paper": "metropolis1953",
        "value": second_moment,
        "acceptance_rate": round(accepted / (BURN_IN + STEPS), 4),
        "steps": STEPS,
    }))


if __name__ == "__main__":
    main()
