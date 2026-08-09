"""Karger (1993): contracting uniformly random edges until two super-vertices
remain finds a global minimum cut with probability at least 2/(n(n-1)) —
the analysis that makes the contraction algorithm work at all.

Test graph: two 10-cliques joined by 3 bridge edges, so n=20 and the unique
min cut is the 3 bridges. We run 3,000 independent contractions and report
the empirical success rate. The claim is a lower bound, so the check is
value >= 2/(20*19) ~= 0.00526. (On this graph the true success probability
is far higher — cliques usually collapse internally first — which is exactly
what a lower bound permits.)
"""
import argparse
import json
import random

TRIALS = 3_000
MIN_CUT = 3


def build_graph() -> list[tuple[int, int]]:
    edges = []
    for base in (0, 10):  # two 10-cliques
        for i in range(10):
            for j in range(i + 1, 10):
                edges.append((base + i, base + j))
    edges += [(0, 10), (1, 11), (2, 12)]  # the 3-edge min cut
    return edges


def contract_once(edges: list[tuple[int, int]], rng: random.Random) -> int:
    """Run one full contraction; return the size of the resulting cut."""
    parent = list(range(20))

    def find(x: int) -> int:
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    groups = 20
    pool = edges[:]
    rng.shuffle(pool)  # uniform edge choice == process a uniform shuffle in order
    for u, v in pool:
        if groups == 2:
            break
        ru, rv = find(u), find(v)
        if ru != rv:
            parent[ru] = rv
            groups -= 1
    return sum(1 for u, v in edges if find(u) != find(v))


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()
    rng = random.Random(args.seed)

    edges = build_graph()
    successes = sum(1 for _ in range(TRIALS) if contract_once(edges, rng) == MIN_CUT)

    print(json.dumps({
        "paper": "karger1993",
        "value": successes / TRIALS,
        "bound": round(2 / (20 * 19), 7),
        "trials": TRIALS,
    }))


if __name__ == "__main__":
    main()
