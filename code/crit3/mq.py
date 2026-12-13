"""min over induced P4 Q of m(Q) = #components of G - N[Q] containing exposed vertices.
tau_exp <= 4 + 2 m(Q) for every induced P4 Q (Q dominates N[Q]; G - N[Q] is a disjoint
union of complete bipartite graphs since G is 2P4-free).

Usage: python3 -m crit3.mq FILE [JOBS]

Author: Shahid Hussain
"""

import sys
from collections import Counter
from multiprocessing import Pool

import networkx as nx

from crit3.analyze import masks
from crit3.core import from_g6
from crit3.domstruct import induced_p4s
from crit3.fstruct import vtype
from crit3.solver import find_induced_cycle


def work(line):
    G = from_g6(line)
    n = G.number_of_nodes()
    adj = masks(G)
    P4s = [set(p) for p in induced_p4s(adj, n)]
    NQ = [p | {u for q in p for u in G[q]} for p in P4s]
    worst = 0
    for C0 in find_induced_cycle(G, 5):
        for r in range(5):
            C = tuple(C0[(k + r) % 5] for k in range(5))
            ty = {v: vtype(G, v, C) for v in G}
            X = {
                x for x in G if ty[x] == "N2" and not any(ty[u] in ("B0", "B3", "B4") for u in G[x])
            }
            if not X:
                continue
            best = None
            for nq in NQ:
                rest = X - nq
                if not rest:
                    best = 0
                    break
                H = G.subgraph(set(G) - nq)
                m = sum(1 for comp in nx.connected_components(H) if comp & rest)
                if best is None or m < best:
                    best = m
            worst = max(worst, best)
    return worst, line


if __name__ == "__main__":
    c = Counter()
    ex = {}
    with Pool(int(sys.argv[2]) if len(sys.argv) > 2 else 10) as pool:
        for w, l in pool.imap_unordered(
            work, [l.strip() for l in open(sys.argv[1]) if l.strip()], chunksize=50
        ):
            c[w] += 1
            ex.setdefault(w, l)
    print(
        sys.argv[1],
        "max over (C, rotation) of min over induced P4 Q of m(Q):",
        dict(sorted(c.items())),
        "ex max:",
        ex[max(c)],
    )
