"""Residual list-colouring instances after precolouring an induced C5.

For an induced C5 C and a proper 3-colouring phi of C: every vertex gets the list
{1,2,3} minus the colours of its neighbours on C; then unit propagation (a vertex
with one colour left is coloured and the colour is removed from its neighbours).
A piece (component of G[N2]) is RELEVANT if it still has a vertex with 3 colours.

Metric per graph:  min over C of  max over phi (not refuted by propagation) of
#relevant pieces.  An algorithm fixing the best C must branch on these pieces.

Usage: python3 -m crit3.residual FILE [JOBS] [LIMIT]

Author: Shahid Hussain
"""

import itertools
import sys
from collections import Counter
from multiprocessing import Pool

import networkx as nx

from crit3.analyze import induced_cycles, masks
from crit3.core import from_g6


def c5_colourings():
    out = []
    for col in itertools.product(range(3), repeat=5):
        if all(col[i] != col[(i + 1) % 5] for i in range(5)):
            out.append(col)
    return out


COLS = c5_colourings()


def residual(G, adj, C, col):
    n = len(adj)
    pos = {v: i for i, v in enumerate(C)}
    L = [7] * n
    colour = {}
    for v, c in zip(C, col):
        colour[v] = c
    for v in range(n):
        if v in pos:
            continue
        for u in C:
            if adj[v] >> u & 1:
                L[v] &= ~(1 << colour[u])
    queue = [v for v in range(n) if v not in pos and bin(L[v]).count("1") == 1]
    done = set(pos)
    while queue:
        v = queue.pop()
        if v in done:
            continue
        if L[v] == 0:
            return None
        if bin(L[v]).count("1") != 1:
            continue
        done.add(v)
        c = L[v]
        x = adj[v]
        while x:
            u = (x & -x).bit_length() - 1
            x &= x - 1
            if u in done:
                continue
            L[u] &= ~c
            if L[u] == 0:
                return None
            if bin(L[u]).count("1") == 1:
                queue.append(u)
    cm = sum(1 << v for v in C)
    nb = cm
    for v in C:
        nb |= adj[v]
    N2 = [v for v in range(n) if not nb >> v & 1]
    H = G.subgraph(N2)
    rel = 0
    for comp in nx.connected_components(H):
        if any(v not in done and L[v] == 7 for v in comp):
            rel += 1
    return rel


def work(line):
    G = from_g6(line)
    n = G.number_of_nodes()
    adj = masks(G)
    c5s = [c for c in induced_cycles(adj, n) if len(c) == 5]
    if not c5s:
        return None
    best = None
    for C in c5s:
        worst = 0
        for col in COLS:
            r = residual(G, adj, C, col)
            if r is not None:
                worst = max(worst, r)
        if best is None or worst < best:
            best = worst
    return best, line


if __name__ == "__main__":
    path = sys.argv[1]
    jobs = int(sys.argv[2]) if len(sys.argv) > 2 else 12
    limit = int(sys.argv[3]) if len(sys.argv) > 3 else None
    lines = [l.strip() for l in open(path) if l.strip()][:limit]
    c = Counter()
    ex = {}
    with Pool(jobs) as pool:
        for r in pool.imap_unordered(work, lines, chunksize=200):
            if r is None:
                continue
            c[r[0]] += 1
            ex.setdefault(r[0], r[1])
    print(
        f"{path}: min_C max_phi #relevant pieces: {dict(sorted(c.items()))}  example(max): {ex[max(c)] if c else None}"
    )
