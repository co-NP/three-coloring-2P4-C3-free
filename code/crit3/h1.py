"""Hypothesis H1: a non-bipartite (2P4,C3,C5)-free graph G has a vertex v such
that G - N(v) is bipartite (=> 3-colourable: N(v) gets colour 3).

Usage: python3 -m crit3.h1 FILE...
For each file reports: #non-bipartite graphs, #violating H1, and statistics on
which vertices work (on an induced C7? max degree?).

Author: Shahid Hussain
"""

import sys
from collections import Counter

import networkx as nx

from crit3.analyze import induced_cycles, masks
from crit3.core import from_g6


def good_vertices(G):
    return [v for v in G if nx.is_bipartite(G.subgraph(set(G) - set(G[v])))]


def main(paths):
    for p in paths:
        nonbip = viol = 0
        stats = Counter()
        bad = []
        for line in open(p):
            line = line.strip()
            if not line:
                continue
            G = from_g6(line)
            if nx.is_bipartite(G):
                continue
            nonbip += 1
            good = good_vertices(G)
            if not good:
                viol += 1
                if len(bad) < 5:
                    bad.append(line)
                continue
            n = G.number_of_nodes()
            c7 = [c for c in induced_cycles(masks(G), n) if len(c) == 7]
            on_c7 = set().union(*map(set, c7)) if c7 else set()
            maxdeg = max(d for _, d in G.degree())
            stats["some good v on a C7"] += any(v in on_c7 for v in good)
            stats["every C7 has a good vertex"] += all(any(v in c for v in good) for c in c7)
            stats["some good v of max degree"] += any(G.degree(v) == maxdeg for v in good)
            stats["all vertices good"] += len(good) == n
        print(f"{p}: non-bipartite {nonbip}, H1 violations {viol} {bad if bad else ''}")
        for k, v in stats.items():
            print(f"    {k}: {v}/{nonbip - viol}")


if __name__ == "__main__":
    main(sys.argv[1:])
