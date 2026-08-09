"""Flajolet, Fusy, Gandouet & Meunier (2007): HyperLogLog estimates the number
of distinct elements in a stream using m tiny registers, with a relative
standard error of 1.04/sqrt(m).

This is the paper's headline accuracy number (Theorem 1 / abstract). With
m = 2^10 = 1024 registers it predicts ~3.25% typical error. We run the full
estimator (stochastic averaging over register buckets, harmonic mean, small-
and large-range corrections as in Figure 3) on 80 independent streams of
15,000 distinct items each and report the empirical relative standard error
sqrt(mean((estimate/true - 1)^2)).
"""
import argparse
import hashlib
import json
import math

P = 10                 # register index bits
M = 1 << P             # 1024 registers
TRIALS = 80
N_DISTINCT = 15_000
HASH_BITS = 64
ALPHA = 0.7213 / (1 + 1.079 / M)


def rank(w: int, max_bits: int) -> int:
    """Position of the leftmost 1-bit of w within max_bits (1-based); max_bits+1 if w==0."""
    if w == 0:
        return max_bits + 1
    return max_bits - w.bit_length() + 1


def estimate(items) -> float:
    registers = [0] * M
    for item in items:
        h = int.from_bytes(hashlib.blake2b(item.encode(), digest_size=8).digest(), "big")
        j = h >> (HASH_BITS - P)                # first P bits pick the register
        w = h & ((1 << (HASH_BITS - P)) - 1)    # remaining bits feed the rank
        r = rank(w, HASH_BITS - P)
        if r > registers[j]:
            registers[j] = r

    raw = ALPHA * M * M / sum(2.0 ** -r for r in registers)
    if raw <= 2.5 * M:                          # small-range correction (linear counting)
        zeros = registers.count(0)
        if zeros:
            return M * math.log(M / zeros)
    if raw > (1 / 30) * 2.0 ** HASH_BITS:       # large-range correction
        return -(2.0 ** HASH_BITS) * math.log(1 - raw / 2.0 ** HASH_BITS)
    return raw


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()

    sq_errors = []
    for t in range(TRIALS):
        items = (f"s{args.seed}-t{t}-i{i}" for i in range(N_DISTINCT))
        est = estimate(items)
        sq_errors.append((est / N_DISTINCT - 1) ** 2)

    rse = math.sqrt(sum(sq_errors) / TRIALS)
    print(json.dumps({
        "paper": "flajolet2007",
        "value": rse,
        "theory": round(1.04 / math.sqrt(M), 6),
        "trials": TRIALS,
    }))


if __name__ == "__main__":
    main()
