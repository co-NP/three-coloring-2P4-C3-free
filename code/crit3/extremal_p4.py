"""Structure of R = V - N[P] for an induced P4 P minimising |R| (clean graphs with C5).

Usage: python3 -m crit3.extremal_p4 FILE [JOBS]

Author: Shahid Hussain
"""

import sys
from collections import Counter
from functools import reduce
from multiprocessing import Pool

import networkx as nx

from crit3.analyze import bits, cograph_shape, induced_cycles, masks
from crit3.clean import has_edge_cutset
from crit3.core import from_g6
from crit3.domstruct import induced_p4s


def work(line):
    G = from_g6(line)
    if has_edge_cutset(G):
        return None
    n = G.number_of_nodes()
    adj = masks(G)
    if not any(len(c) == 5 for c in induced_cycles(adj, n)):
        return None
    full = (1 << n) - 1
    cn = [adj[v] | (1 << v) for v in range(n)]
    best = None
    for p in induced_p4s(adj, n):
        m = reduce(lambda a, v: a | cn[v], p, 0)
        r = full & ~m
        k = bin(r).count("1")
        if best is None or k < best[0]:
            best = (k, p, r)
    k, p, r = best
    if k == 0:
        return ("R empty", None, None, None)
    Rv = list(bits(r))
    shape = cograph_shape(G, Rv)
    # is R dominated by a single vertex? where does such a vertex lie?
    pm = reduce(lambda a, v: a | (1 << v), p, 0)
    nP = reduce(lambda a, v: a | adj[v], p, 0) & ~pm
    doms = [v for v in range(n) if (cn[v] & r) == r]
    where = sorted({("P" if pm >> v & 1 else "N(P)" if nP >> v & 1 else "R") for v in doms})
    return ("R nonempty", shape, bool(doms), tuple(where))


if __name__ == "__main__":
    path = sys.argv[1]
    lines = [l.strip() for l in open(path) if l.strip()]
    c = Counter()
    shapes = Counter()
    where = Counter()
    with Pool(int(sys.argv[2]) if len(sys.argv) > 2 else 12) as pool:
        for r in pool.imap_unordered(work, lines, chunksize=300):
            if r is None:
                continue
            c[r[0]] += 1
            if r[0] == "R nonempty":
                shapes[r[1]] += 1
                c["single dominator of R exists" if r[2] else "NO single dominator"] += 1
                where[r[3]] += 1
    print(f"{path}: {dict(c)}")
    print(f"   shapes of G[R] for the extremal P: {dict(shapes.most_common(8))}")
    print(f"   location of single dominators of R: {dict(where)}")
