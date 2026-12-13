"""Largest tau_exp(C, phi) over all induced 5-cycles C and colorings phi (Table 3).

Usage: python3 -m crit3.tau_exposed FILE

Author: Shahid Hussain
"""

import sys
from collections import Counter
from multiprocessing import Pool
from crit3.core import from_g6
from crit3.solver import find_induced_cycle, min_cover
from crit3.fstruct import vtype


def tau_exp_max(G):
    worst = 0
    for C0 in find_induced_cycle(G, 5):
        for r in range(5):
            C = tuple(C0[(i + r) % 5] for i in range(5))
            types = {v: vtype(G, v, C) for v in G}
            exposed = [
                x
                for x in G
                if types[x] == "N2" and not any(types[u] in ("B0", "B3", "B4") for u in G[x])
            ]
            if exposed:
                worst = max(worst, len(min_cover(G, exposed, None)))
    return worst


def work(line):
    G = from_g6(line)
    worst = 0
    worst_ex = None
    for C0 in find_induced_cycle(G, 5):
        for r in range(5):
            C = tuple(C0[(i + r) % 5] for i in range(5))
            types = {v: vtype(G, v, C) for v in G}
            exposed = [
                x
                for x in G
                if types[x] == "N2" and not any(types[u] in ("B0", "B3", "B4") for u in G[x])
            ]
            t = len(min_cover(G, exposed, None)) if exposed else 0
            if t > worst:
                worst = t
    return worst, line


if __name__ == "__main__":
    c = Counter()
    ex = {}
    with Pool(10) as p:
        for w, l in p.imap_unordered(
            work, [l.strip() for l in open(sys.argv[1]) if l.strip()], chunksize=200
        ):
            c[w] += 1
            ex.setdefault(w, l)
    print(
        sys.argv[1],
        "max over C, rotations of tau(exposed):",
        dict(sorted(c.items())),
        "ex max:",
        ex[max(c)],
    )
