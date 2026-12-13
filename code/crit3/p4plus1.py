"""Conjecture D': some induced P4 plus one vertex dominates G (clean graphs with C5).

Usage: python3 -m crit3.p4plus1 FILE [JOBS]

Author: Shahid Hussain
"""

import sys
from collections import Counter
from functools import reduce
from multiprocessing import Pool

from crit3.analyze import induced_cycles, masks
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
    p4m = {reduce(lambda a, v: a | cn[v], p, 0) for p in induced_p4s(adj, n)}
    if full in p4m:
        return ("P4", line)
    if any(m | cn[v] == full for m in p4m for v in range(n)):
        return ("P4+1", line)
    return ("FAIL", line)


if __name__ == "__main__":
    path = sys.argv[1]
    lines = [l.strip() for l in open(path) if l.strip()]
    c = Counter()
    fails = []
    with Pool(int(sys.argv[2]) if len(sys.argv) > 2 else 12) as pool:
        for r in pool.imap_unordered(work, lines, chunksize=500):
            if r is None:
                continue
            c[r[0]] += 1
            if r[0] == "FAIL":
                fails.append(r[1])
    print(f"{path}: {dict(c)}  failures: {fails[:5]}")
