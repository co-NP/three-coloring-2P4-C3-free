"""Which structured dominating sets exist in clean (2P4,C3)-free graphs?

For each clean graph (no edge cutset) containing an induced C5, test:
  P4    : some induced P4 dominates G
  P4+1  : some induced P4 plus one vertex dominates G
  C5+1  : some induced C5 plus one vertex dominates G
  P4+2  : some induced P4 plus two vertices dominate G
Also records the structure of minimum dominating sets (number of edges they induce).

Usage: python3 -m crit3.domstruct FILE [JOBS]

Author: Shahid Hussain
"""

import sys
from collections import Counter
from itertools import combinations
from multiprocessing import Pool

from crit3.analyze import induced_cycles, masks
from crit3.clean import has_edge_cutset
from crit3.core import from_g6


def induced_p4s(adj, n):
    out = []
    for b in range(n):
        for c in range(b + 1, n):
            if not adj[b] >> c & 1:
                continue
            A = adj[b] & ~(1 << c)
            D = adj[c] & ~(1 << b)
            a_ = A
            while a_:
                a = (a_ & -a_).bit_length() - 1
                DD = D & ~adj[a] & ~(1 << a)
                while DD:
                    d = (DD & -DD).bit_length() - 1
                    out.append((a, b, c, d))
                    DD &= DD - 1
                a_ &= a_ - 1
    return out


def work(line):
    from crit3.core import from_g6 as f

    G = f(line)
    if has_edge_cutset(G):
        return None
    n = G.number_of_nodes()
    adj = masks(G)
    full = (1 << n) - 1
    cn = [adj[v] | (1 << v) for v in range(n)]
    c5 = [c for c in induced_cycles(adj, n) if len(c) == 5]
    if not c5:
        return None
    p4 = induced_p4s(adj, n)
    cov = lambda S: (lambda m: m)(
        sum(0 for _ in ()) or __import__("functools").reduce(lambda a, v: a | cn[v], S, 0)
    )
    res = {}
    p4m = [cov(p) for p in p4]
    res["P4"] = any(m == full for m in p4m)
    res["P4+1"] = res["P4"] or any(m | cn[v] == full for m in p4m for v in range(n))
    c5m = [cov(c) for c in c5]
    res["C5+1"] = any(m | cn[v] == full for m in c5m for v in range(n)) or any(
        m == full for m in c5m
    )
    res["P4+2"] = res["P4+1"] or any(
        m | cn[v] | cn[w] == full for m in p4m for v in range(n) for w in range(v + 1, n)
    )
    # minimum dominating sets: gamma and max number of induced edges among min dom sets
    for k in range(1, 6):
        sets = [S for S in combinations(range(n), k) if cov(S) == full]
        if sets:
            res["gamma"] = k
            res["min-dom induces edges"] = max(
                sum(1 for a, b in combinations(S, 2) if adj[a] >> b & 1) for S in sets
            )
            res["some min-dom set is connected-ish(has edge)"] = res["min-dom induces edges"] > 0
            break
    return res


if __name__ == "__main__":
    path = sys.argv[1]
    jobs = int(sys.argv[2]) if len(sys.argv) > 2 else 12
    lines = [l.strip() for l in open(path) if l.strip()]
    tot = 0
    c = Counter()
    gam = Counter()
    with Pool(jobs) as pool:
        for r in pool.imap_unordered(work, lines, chunksize=200):
            if r is None:
                continue
            tot += 1
            for k in ("P4", "P4+1", "C5+1", "P4+2", "some min-dom set is connected-ish(has edge)"):
                c[k] += r[k]
            gam[(r["gamma"], r["min-dom induces edges"])] += 1
    print(f"{path}: clean graphs with C5: {tot}")
    for k, v in c.items():
        print(f"   {k}: {v}/{tot}")
    print(
        f"   (gamma, max #edges induced by a minimum dominating set): {dict(sorted(gam.items()))}"
    )
