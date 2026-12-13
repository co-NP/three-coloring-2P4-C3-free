"""N2-structure of clean (2P4,C3)-free graphs.

Clean = biconnected, min degree >= 3, no dominated pair (from gen/geng_clean)
and, checked here, no cutset formed by two adjacent vertices.
For each clean graph containing an induced C5 we compute, over all induced C5s C,
the size of N2(C) = V - N[C] and the shape of G[N2(C)].

Usage: python3 -m crit3.clean FILE...

Author: Shahid Hussain
"""

import sys
from collections import Counter

import networkx as nx

from crit3.analyze import bits, closed_nbhd, cograph_shape, induced_cycles, masks
from crit3.core import from_g6, is_3colourable


def has_edge_cutset(G):
    for u, v in G.edges():
        H = G.copy()
        H.remove_nodes_from([u, v])
        if H.number_of_nodes() and not nx.is_connected(H):
            return True
    return False


def c5_profile(G):
    n = G.number_of_nodes()
    adj = masks(G)
    full = (1 << n) - 1
    out = []
    for c in induced_cycles(adj, n):
        if len(c) != 5:
            continue
        cm = sum(1 << v for v in c)
        n2 = full & ~closed_nbhd(adj, cm)
        out.append((bin(n2).count("1"), cograph_shape(G, list(bits(n2)))))
    return out


def main(paths):
    for p in paths:
        stats = Counter()
        minN2 = Counter()
        minN2_col = Counter()
        worst = []
        for line in open(p):
            line = line.strip()
            if not line:
                continue
            G = from_g6(line)
            if has_edge_cutset(G):
                stats["edge cutset"] += 1
                continue
            prof = c5_profile(G)
            if not prof:
                stats["no induced C5"] += 1
                continue
            stats["clean with C5"] += 1
            m = min(k for k, _ in prof)
            col = is_3colourable(G)
            minN2[m] += 1
            minN2_col[(m, col)] += 1
            if len(worst) < 3 or m > worst[0][0]:
                worst.append((m, line))
                worst.sort(reverse=True)
                worst = worst[:3]
        print(f"{p}: {dict(stats)}")
        print(f"   min over C5 of |N2|: {dict(sorted(minN2.items()))}")
        print(f"   (min|N2|, 3-colourable): {dict(sorted(minN2_col.items()))}")
        print(f"   largest min|N2| examples: {worst}")


if __name__ == "__main__":
    main(sys.argv[1:])
