"""tau(C, phi): least number of vertices whose neighbourhoods cover every vertex
that still has 3 colours after precolouring C with phi and unit propagation.
Branching on the colours of such a set leaves a 2-SAT instance.

Reports max over (C, phi) of tau  (worst C!)  and  min over C of max over phi.

Usage: python3 -m crit3.tau FILE [JOBS]

Author: Shahid Hussain
"""

import sys
from collections import Counter
from itertools import combinations
from multiprocessing import Pool

from crit3.analyze import induced_cycles, masks
from crit3.core import from_g6
from crit3.residual import COLS


def propagate(adj, n, C, col):
    pos = set(C)
    L = [7] * n
    colour = dict(zip(C, col))
    for v in range(n):
        if v not in pos:
            for u in C:
                if adj[v] >> u & 1:
                    L[v] &= ~(1 << colour[u])
    done = set(C)
    q = [v for v in range(n) if v not in pos and bin(L[v]).count("1") == 1]
    while q:
        v = q.pop()
        if L[v] == 0:
            return None
        if v in done or bin(L[v]).count("1") != 1:
            continue
        done.add(v)
        x = adj[v]
        while x:
            u = (x & -x).bit_length() - 1
            x &= x - 1
            if u in done:
                continue
            L[u] &= ~L[v]
            if L[u] == 0:
                return None
            if bin(L[u]).count("1") == 1:
                q.append(u)
    full_list = [v for v in range(n) if v not in done and L[v] == 7]
    return full_list


def tau_of(adj, n, F, cap=4):
    if not F:
        return 0
    Fm = sum(1 << v for v in F)
    for k in range(1, cap + 1):
        for T in combinations(range(n), k):
            cov = 0
            for t in T:
                cov |= adj[t]
            if cov & Fm == Fm:
                return k
    return cap + 1


def work(line):
    G = from_g6(line)
    n = G.number_of_nodes()
    adj = masks(G)
    c5s = [c for c in induced_cycles(adj, n) if len(c) == 5]
    if not c5s:
        return None
    per_C = []
    for C in c5s:
        w = 0
        for col in COLS:
            F = propagate(adj, n, C, col)
            if F is None:
                continue
            w = max(w, tau_of(adj, n, F))
        per_C.append(w)
    return max(per_C), min(per_C), line


if __name__ == "__main__":
    path = sys.argv[1]
    lines = [l.strip() for l in open(path) if l.strip()]
    worst = Counter()
    best = Counter()
    ex = {}
    with Pool(int(sys.argv[2]) if len(sys.argv) > 2 else 10) as pool:
        for r in pool.imap_unordered(work, lines, chunksize=200):
            if r is None:
                continue
            worst[r[0]] += 1
            best[r[1]] += 1
            ex.setdefault(r[0], r[2])
    print(
        f"{path}:\n   tau, worst C (max over C, phi): {dict(sorted(worst.items()))}\n   tau, best C: {dict(sorted(best.items()))}\n   example of max: {ex[max(worst)]}"
    )
