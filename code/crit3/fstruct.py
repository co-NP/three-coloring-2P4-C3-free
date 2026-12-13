"""Structure of the set F (vertices with 3 colours after propagation) for Conjecture 6.6.

For every induced C5 C and colouring phi, compute F and a minimum cover T, and record:
  - number of N2-pieces meeting F,
  - whether every F-vertex has an A-type neighbour,
  - types of vertices in a minimum cover (relative to C, with phi rotated so that the
    uniquely coloured cycle vertex is c4, i.e. phi = (a,b,a,b,c)),
for (i) the best C (min over C of max over phi of tau) and (ii) all C.

Usage: python3 -m crit3.fstruct FILE [JOBS]

Author: Shahid Hussain
"""

import sys
from collections import Counter
from multiprocessing import Pool

import networkx as nx

from crit3.core import from_g6
from crit3.residual import COLS
from crit3.solver import find_induced_cycle, min_cover, propagate


def normalise(C, col):
    """Rotate C so that the uniquely coloured vertex is position 4 (pattern a b a b c)."""
    cnt = Counter(col)
    u = next(i for i in range(5) if cnt[col[i]] == 1)
    k = (u - 4) % 5
    C2 = tuple(C[(i + k) % 5] for i in range(5))
    col2 = tuple(col[(i + k) % 5] for i in range(5))
    return C2, col2


def vtype(G, v, C):
    if v in C:
        return f"c{C.index(v)}"
    S = sorted(i for i, c in enumerate(C) if G.has_edge(v, c))
    if not S:
        return "N2"
    if len(S) == 1:
        return f"A{S[0]}"
    a, b = S
    return f"B{(a + 1) % 5 if (b - a) % 5 == 2 else (b + 1) % 5}"


def analyse(G, C, col):
    L = {v: set(range(3)) for v in G}
    for v, c in zip(C, col):
        L[v] = {c}
    if not propagate(G, L):
        return None
    F = [v for v, s in L.items() if len(s) == 3]
    if not F:
        return (0, 0, True, ())
    T = min_cover(G, F, L)
    Cn, _ = normalise(C, col)
    N2 = [v for v in G if vtype(G, v, Cn) == "N2"]
    piece = {}
    for i, K in enumerate(nx.connected_components(G.subgraph(N2))):
        for v in K:
            piece[v] = i
    npieces = len({piece[f] for f in F})
    allA = all(any(vtype(G, u, Cn).startswith("A") for u in G[f]) for f in F)
    return (len(T), npieces, allA, tuple(sorted(vtype(G, t, Cn) for t in T)))


def work(line):
    G = from_g6(line)
    seeds = list(find_induced_cycle(G, 5))
    if not seeds:
        return None
    per_C = []
    for C in seeds:
        res = [analyse(G, C, col) for col in COLS]
        res = [r for r in res if r is not None]
        per_C.append((max((r[0] for r in res), default=0), res))
    best = min(per_C, key=lambda t: t[0])
    return best, per_C


if __name__ == "__main__":
    path = sys.argv[1]
    lines = [l.strip() for l in open(path) if l.strip()]
    tau_best = Counter()
    npieces_best = Counter()
    allA = Counter()
    Ttypes = Counter()
    npieces_all = Counter()
    with Pool(int(sys.argv[2]) if len(sys.argv) > 2 else 10) as pool:
        for r in pool.imap_unordered(work, lines, chunksize=50):
            if r is None:
                continue
            (tb, res), per_C = r
            tau_best[tb] += 1
            for t, npc, aA, types in res:
                if t:
                    npieces_best[npc] += 1
                    allA[aA] += 1
                    Ttypes[types] += 1
            for _, rs in per_C:
                for t, npc, aA, types in rs:
                    if t:
                        npieces_all[npc] += 1
    print(path)
    print("   tau for best C:", dict(sorted(tau_best.items())))
    print("   (best C, phi with tau >= 1) #pieces meeting F:", dict(sorted(npieces_best.items())))
    print("   (best C) every F-vertex has an A-neighbour:", dict(allA))
    print("   (best C) types in a minimum cover T:", dict(Ttypes.most_common(10)))
    print("   (all C) #pieces meeting F:", dict(sorted(npieces_all.items())))
