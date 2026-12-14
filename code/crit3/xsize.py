"""Largest number of exposed vertices over all induced 5-cycles and colourings, for each graph of a file;
prints the distribution and one graph attaining the maximum.

Usage: python3 -m crit3.xsize FILE

Author: Shahid Hussain
"""
import sys
from collections import Counter
from multiprocessing import Pool
from crit3.core import from_g6
from crit3.fstruct import vtype
from crit3.solver import find_induced_cycle


def work(line):
    G = from_g6(line)
    best = 0
    for C0 in find_induced_cycle(G, 5):
        for r in range(5):
            C = tuple(C0[(k + r) % 5] for k in range(5))
            ty = {v: vtype(G, v, C) for v in G}
            X = [x for x in G if ty[x] == "N2" and not any(ty[u] in ("B0", "B3", "B4") for u in G[x])]
            best = max(best, len(X))
    return best, line


if __name__ == "__main__":
    c = Counter(); ex = {}
    with Pool(10) as p:
        for b, l in p.imap_unordered(work, [l.strip() for l in open(sys.argv[1]) if l.strip()], chunksize=50):
            c[b] += 1; ex[b] = l
    print(sys.argv[1].split('/')[-1], dict(sorted(c.items())), "example max:", ex[max(c)])
