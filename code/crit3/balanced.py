"""Balancedness (Erdos-Renyi) of graphs: no subgraph has larger average degree.

The densest subgraph is induced on its vertex set, so for small n we compute
e(S) for every vertex subset S with a vectorized subset recurrence and compare
e(S)/|S| with e(G)/n (exact rational comparison).  Also reports strict
balancedness (every proper subgraph strictly sparser).

Usage: python3 -m crit3.balanced FILE...

Author: Shahid Hussain
"""

import sys
from collections import Counter

import numpy as np

from crit3.analyze import masks
from crit3.core import from_g6


def subset_edges(adj, n):
    N = 1 << n
    e = np.zeros(N, dtype=np.int32)
    size = np.zeros(N, dtype=np.int32)
    for v in range(n):
        lo = 1 << v
        idx = np.arange(lo, 2 * lo)  # masks whose highest bit is v
        rest = idx - lo
        # edges from v into rest = popcount(adj[v] & rest)
        inter = np.bitwise_and(rest, adj[v])
        pc = np.zeros_like(inter)
        x = inter.copy()
        while x.any():
            pc += x & 1
            x >>= 1
        e[idx] = e[rest] + pc
        size[idx] = size[rest] + 1
    return e, size


def balance(G):
    n = G.number_of_nodes()
    adj = masks(G)
    e, size = subset_edges(adj, n)
    m = int(e[-1])
    # compare e(S)/|S| with m/n  <=>  n*e(S) vs m*|S|
    lhs = n * e[1:].astype(np.int64)
    rhs = m * size[1:].astype(np.int64)
    diff = lhs - rhs
    balanced = bool((diff <= 0).all())
    proper = np.ones(len(diff), dtype=bool)
    proper[-1] = False  # exclude S = V
    strictly = balanced and bool((diff[proper] < 0).all())
    dens = (e[1:] / size[1:]).max()
    return balanced, strictly, 2 * m / n, 2 * float(dens)


def main(paths):
    for p in paths:
        cnt = Counter()
        worst = None
        for line in open(p):
            line = line.strip()
            if not line:
                continue
            b, s, avg, mad = balance(from_g6(line))
            cnt["balanced" if b else "NOT balanced"] += 1
            if s:
                cnt["strictly balanced"] += 1
            if not b and (worst is None or mad - avg > worst[0]):
                worst = (mad - avg, avg, mad, line)
        print(
            f"{p}: {dict(cnt)}"
            + (
                f"  most unbalanced: avg={worst[1]:.3f} mad={worst[2]:.3f} {worst[3]}"
                if worst
                else ""
            )
        )


if __name__ == "__main__":
    main(sys.argv[1:])
