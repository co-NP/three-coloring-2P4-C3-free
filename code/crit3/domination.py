"""Domination number of clean (2P4,C3)-free graphs (C code would be faster; n <= 13 is fine).

Usage: python3 -m crit3.domination FILE...

Author: Shahid Hussain
"""

import sys
from collections import Counter
from itertools import combinations

import networkx as nx

from crit3.analyze import closed_nbhd, masks
from crit3.clean import has_edge_cutset
from crit3.core import from_g6


def gamma(adj, n, cap=8):
    full = (1 << n) - 1
    cn = [adj[v] | (1 << v) for v in range(n)]
    for k in range(1, cap + 1):
        for S in combinations(range(n), k):
            m = 0
            for v in S:
                m |= cn[v]
            if m == full:
                return k, S
    return None, None


def main(paths):
    for p in paths:
        dist = Counter()
        ex = {}
        for line in open(p):
            line = line.strip()
            if not line:
                continue
            G = from_g6(line)
            if has_edge_cutset(G):
                continue
            g, S = gamma(masks(G), G.number_of_nodes())
            dist[g] += 1
            ex.setdefault(g, line)
        print(f"{p}: gamma distribution {dict(sorted(dist.items()))}  max example {ex[max(dist)]}")


if __name__ == "__main__":
    main(sys.argv[1:])
