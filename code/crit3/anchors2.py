"""Generalised anchors for the no-anchor case.

An anchor is an induced P4  Q = u x n c  with x in N2, n in N1 adjacent to x, c a cycle
neighbour of n, u a neighbour of x (u not adjacent to n or c).  Kinds:
  A  : x in a piece with >= 2 vertices, u = partner of x in the piece, n in A_i   (old anchor)
  T  : x a single-vertex piece, n in A_i, u another neighbour of x
  B  : n in B_j (any x, any suitable u)
'good' = the edge of C opposite c (c_{k+2} c_{k+3} for c = c_k) survives in G - N[Q],
so that the argument of part (b) of the Anchor Lemma applies.

Per (graph, C5, rotation) with exposed vertices: which kinds exist (good), and the best
m(Q) = #components of G - N[Q] containing exposed vertices, over good anchors.

Usage: python3 -m crit3.anchors2 FILE [JOBS]

Author: Shahid Hussain
"""

import sys
from collections import Counter
from multiprocessing import Pool

import networkx as nx

from crit3.core import from_g6
from crit3.fstruct import vtype
from crit3.solver import find_induced_cycle


def work(line):
    G = from_g6(line)
    out = Counter()
    for C0 in find_induced_cycle(G, 5):
        for r in range(5):
            C = tuple(C0[(k + r) % 5] for k in range(5))
            pos = {v: k for k, v in enumerate(C)}
            ty = {v: vtype(G, v, C) for v in G}
            N2 = [v for v in G if ty[v] == "N2"]
            X = {x for x in N2 if not any(ty[u] in ("B0", "B3", "B4") for u in G[x])}
            if not X:
                continue
            piece = {}
            for K in nx.connected_components(G.subgraph(N2)):
                for v in K:
                    piece[v] = K
            kinds = set()
            best = None
            for x in N2:
                for n in G[x]:
                    if ty[n] == "N2":
                        continue
                    for c in G[n]:
                        if c not in pos:
                            continue
                        k = pos[c]
                        for u in G[x]:
                            if u == n or G.has_edge(u, n) or G.has_edge(u, c):
                                continue
                            Q = (u, x, n, c)
                            NQ = set(Q) | {w for q in Q for w in G[q]}
                            a, b = C[(k + 2) % 5], C[(k + 3) % 5]
                            if a in NQ or b in NQ:
                                continue
                            if ty[n].startswith("A"):
                                kind = (
                                    "A"
                                    if len(piece[x]) >= 2 and u in piece[x]
                                    else ("T" if len(piece[x]) == 1 else "A'")
                                )
                            else:
                                kind = "B"
                            kinds.add(kind)
                            rest = X - NQ
                            H = G.subgraph(set(G) - NQ)
                            m = sum(1 for comp in nx.connected_components(H) if comp & rest)
                            if best is None or m < best:
                                best = m
            has_old = "A" in kinds
            out[
                (
                    "old anchor" if has_old else "no old anchor",
                    "kinds=" + ",".join(sorted(kinds)) if kinds else "NO good anchor",
                    f"best m={best}",
                )
            ] += 1
    return out


if __name__ == "__main__":
    tot = Counter()
    with Pool(int(sys.argv[2]) if len(sys.argv) > 2 else 10) as pool:
        for c in pool.imap_unordered(
            work, [l.strip() for l in open(sys.argv[1]) if l.strip()], chunksize=50
        ):
            tot.update(c)
    print(sys.argv[1])
    for k, v in sorted(tot.items()):
        print("  ", k, v)
