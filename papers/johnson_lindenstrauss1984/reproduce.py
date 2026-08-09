"""Johnson & Lindenstrauss (1984): any n points in Euclidean space can be
mapped into k = O(log n / eps^2) dimensions while distorting every pairwise
distance by at most a factor 1 +/- eps.

We use the standard Gaussian random projection with the explicit constant
from Dasgupta & Gupta's proof of the lemma: with
k = ceil(4 ln n / (eps^2/2 - eps^3/3)), each pair's squared distance is
distorted by more than eps with probability at most
2 exp(-k (eps^2/2 - eps^3/3) / 2). For n=40 points and eps=0.5 that gives
k=178 and a per-pair failure bound of 0.0012 — i.e. at least 99.88% of
pairs preserved in expectation. The claim is a bound, so the check is
value >= 0.9988 (in practice the bound is loose and every pair survives).

We project 40 random 100-dimensional points through 5 independent Gaussian
matrices and report the fraction of the 5 x C(40,2) = 3900 pair events whose
squared distance stays within (1-eps, 1+eps) times the original.
"""
import argparse
import json
import math
import random

N_POINTS = 40
DIM = 100
EPS = 0.5
REPS = 5

C = EPS ** 2 / 2 - EPS ** 3 / 3
K = math.ceil(4 * math.log(N_POINTS) / C)          # 178
PAIR_FAIL_BOUND = 2 * math.exp(-K * C / 2)          # ~0.0012


def sq_dist(u: list[float], v: list[float]) -> float:
    return sum((a - b) ** 2 for a, b in zip(u, v))


def project(points: list[list[float]], rng: random.Random) -> list[list[float]]:
    scale = 1 / math.sqrt(K)
    matrix = [[rng.gauss(0, 1) * scale for _ in range(DIM)] for _ in range(K)]
    return [[sum(r * x for r, x in zip(row, p)) for row in matrix] for p in points]


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()
    rng = random.Random(args.seed)

    points = [[rng.gauss(0, 1) for _ in range(DIM)] for _ in range(N_POINTS)]
    pairs = [(i, j) for i in range(N_POINTS) for j in range(i + 1, N_POINTS)]
    originals = {(i, j): sq_dist(points[i], points[j]) for i, j in pairs}

    preserved = total = 0
    for _ in range(REPS):
        low = project(points, rng)
        for i, j in pairs:
            ratio = sq_dist(low[i], low[j]) / originals[(i, j)]
            preserved += 1 - EPS <= ratio <= 1 + EPS
            total += 1

    print(json.dumps({
        "paper": "johnson_lindenstrauss1984",
        "value": preserved / total,
        "k": K,
        "guaranteed_fraction": round(1 - PAIR_FAIL_BOUND, 6),
        "pair_events": total,
    }))


if __name__ == "__main__":
    main()
