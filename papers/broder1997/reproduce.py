"""Broder (1997): under a random permutation pi of the universe, the probability
that two sets share their minimum element, Pr[min pi(A) = min pi(B)], equals
their Jaccard similarity |A ∩ B| / |A ∪ B|. That identity is what makes
MinHash sketches an unbiased similarity estimator.

We build 60 independent pairs of sets with exact Jaccard 1/3 (500 shared +
500 unique elements each, union 1500), sketch each pair with k=256 universal
hash "permutations" (a*h + b mod Mersenne prime 2^61-1 over a 64-bit base
hash), estimate J as the fraction of agreeing sketch coordinates, and report
the mean estimate. Unbiasedness says it should land on 1/3.
"""
import argparse
import hashlib
import json
import random

K = 256                      # sketch size (number of "permutations")
PAIRS = 60
SHARED, UNIQUE = 500, 500    # |A∩B| and per-set unique counts -> J = 500/1500
PRIME = (1 << 61) - 1


def base_hash(item: str) -> int:
    return int.from_bytes(hashlib.blake2b(item.encode(), digest_size=8).digest(), "big")


def sketch(hashes: list[int], coeffs: list[tuple[int, int]]) -> list[int]:
    return [min((a * h + b) % PRIME for h in hashes) for a, b in coeffs]


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()
    rng = random.Random(args.seed)
    coeffs = [(rng.randrange(1, PRIME), rng.randrange(PRIME)) for _ in range(K)]

    estimates = []
    for t in range(PAIRS):
        shared = [base_hash(f"p{t}-c{j}") for j in range(SHARED)]
        a_only = [base_hash(f"p{t}-a{j}") for j in range(UNIQUE)]
        b_only = [base_hash(f"p{t}-b{j}") for j in range(UNIQUE)]
        sig_a = sketch(shared + a_only, coeffs)
        sig_b = sketch(shared + b_only, coeffs)
        agree = sum(1 for x, y in zip(sig_a, sig_b) if x == y)
        estimates.append(agree / K)

    mean_estimate = sum(estimates) / PAIRS
    print(json.dumps({
        "paper": "broder1997",
        "value": mean_estimate,
        "true_jaccard": round(SHARED / (SHARED + 2 * UNIQUE), 6),
        "pairs": PAIRS,
        "k": K,
    }))


if __name__ == "__main__":
    main()
