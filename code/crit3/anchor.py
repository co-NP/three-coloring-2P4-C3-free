"""Anchor Lemma checks and the reduced counting problem for bounded tau_exp.

Anchor: a piece K0 with >= 2 vertices, adjacent x, y in K0, z in A_i adjacent to x.
Q = y x z c_i;  H = G - N[Q].
Checked (must always hold, it is proved):
  (a) H is P4-free;  (b) all of N2 \\ K0 lies in H;
  (c) no N2-vertex lies in the H-component of c_{i+2} c_{i+3};
  (d) every N1-vertex adjacent to N2 \\ K0 is adjacent to {z,x,y} or has type A_{i-1}, A_{i+1}, B_i.
Measured: min over anchors of the number of H-components containing exposed vertices
(exposed vertices of K0 are excluded; they are covered by z and y), and how often no
anchor exists.

Usage: python3 -m crit3.anchor FILE [JOBS]

Author: Shahid Hussain
"""

import sys
from collections import Counter
from multiprocessing import Pool

import networkx as nx

from crit3.core import from_g6
from crit3.fstruct import vtype
from crit3.solver import find_induced_cycle


def is_p4_free(H):
    for comp in nx.connected_components(H):
        if len(comp) < 4:
            continue
        S = H.subgraph(comp)
        if nx.is_connected(nx.complement(S)):
            return False  # connected cograph has disconnected complement
    return True


def work(line):
    G = from_g6(line)
    out = Counter()
    for C0 in find_induced_cycle(G, 5):
        for r in range(5):
            C = tuple(C0[(k + r) % 5] for k in range(5))
            ty = {v: vtype(G, v, C) for v in G}
            N2 = [v for v in G if ty[v] == "N2"]
            X = {x for x in N2 if not any(ty[u] in ("B0", "B3", "B4") for u in G[x])}
            pieces = [set(K) for K in nx.connected_components(G.subgraph(N2))]
            best = None
            anchors = 0
            for K0 in pieces:
                if len(K0) < 2:
                    continue
                for x in K0:
                    for z in G[x]:
                        if not ty[z].startswith("A"):
                            continue
                        i = int(ty[z][1])
                        for y in G[x]:
                            if y not in K0:
                                continue
                            anchors += 1
                            Q = {y, x, z, C[i]}
                            NQ = set(Q) | {u for q in Q for u in G[q]}
                            H = G.subgraph(set(G) - NQ)
                            if not is_p4_free(H):
                                out["VIOLATION (a) H not P4-free"] += 1
                            rest = set(N2) - K0
                            if not rest <= set(H):
                                out["VIOLATION (b)"] += 1
                            cstar = nx.node_connected_component(H, C[(i + 2) % 5])
                            if cstar & set(N2):
                                out["VIOLATION (c)"] += 1
                            for w in G:
                                if ty[w] in ("N2",) or w in C:
                                    continue
                                if any(v in rest for v in G[w]):
                                    ok = (w in NQ) or ty[w] in (
                                        f"A{(i - 1) % 5}",
                                        f"A{(i + 1) % 5}",
                                        f"B{i}",
                                    )
                                    if not ok:
                                        out["VIOLATION (d)"] += 1
                            comps = [c for c in nx.connected_components(H) if c & (X - K0)]
                            if best is None or len(comps) < best:
                                best = len(comps)
            if not X:
                out["no exposed vertices"] += 1
            elif anchors == 0:
                out["exposed vertices but NO anchor"] += 1
            else:
                out[f"best anchor: #H-components with exposed = {best}"] += 1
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
