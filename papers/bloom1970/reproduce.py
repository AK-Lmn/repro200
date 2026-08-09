"""Bloom (1970): a bit array + k hash functions answers set membership with a
predictable false-positive rate and no false negatives.

The paper's trade-off formula says that after inserting n items into m bits
with k hash functions, the probability a non-member looks like a member is
(1 - e^(-kn/m))^k. With n=10,000, m=100,000, k=7 that predicts ~0.819%.

This script builds exactly that filter (double hashing over SHA-256, the
standard Kirsch–Mitzenmacher construction), probes 100,000 strings that were
never inserted, and reports the empirical false-positive rate.
"""
import argparse
import hashlib
import json
import math

M_BITS = 100_000
N_ITEMS = 10_000
K_HASHES = 7
N_PROBES = 100_000


def indexes(key: str, salt: int) -> list[int]:
    digest = hashlib.sha256(f"{salt}:{key}".encode()).digest()
    h1 = int.from_bytes(digest[:8], "big")
    h2 = int.from_bytes(digest[8:16], "big") | 1  # odd => full period mod m
    return [(h1 + i * h2) % M_BITS for i in range(K_HASHES)]


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()

    bits = set()
    for i in range(N_ITEMS):
        bits.update(indexes(f"member-{i}", args.seed))

    false_positives = 0
    for i in range(N_PROBES):
        if all(b in bits for b in indexes(f"probe-{i}", args.seed)):
            false_positives += 1

    fpr = false_positives / N_PROBES
    theory = (1 - math.exp(-K_HASHES * N_ITEMS / M_BITS)) ** K_HASHES
    print(json.dumps({
        "paper": "bloom1970",
        "value": fpr,
        "theory": round(theory, 6),
        "false_positives": false_positives,
    }))


if __name__ == "__main__":
    main()
