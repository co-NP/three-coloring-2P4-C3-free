"""Which induced P4s Q dominate the exposed set X?  Look for a canonical recipe.

For every (graph, C5, rotation) with X nonempty, compute the set of TYPE PATTERNS of all
induced P4s Q with X ⊆ N[Q] (pattern = the path's vertex types relative to C in path order,
taken up to reversal).  Then greedily choose patterns covering all cases.

Usage: python3 -m crit3.qpatterns FILE [FILE ...]

Author: Shahid Hussain
"""

import sys
from collections import Counter
from multiprocessing import Pool

from crit3.analyze import masks
from crit3.core import from_g6
from crit3.domstruct import induced_p4s
from crit3.fstruct import vtype
from crit3.solver import find_induced_cycle


def canon(seq):
    seq = tuple(seq)
    return min(seq, seq[::-1])


def work(line):
    G = from_g6(line)
    n = G.number_of_nodes()
    adj = masks(G)
    P4s = induced_p4s(adj, n)
    cases = []
    for C0 in find_induced_cycle(G, 5):
        for r in range(5):
            C = tuple(C0[(k + r) % 5] for k in range(5))
            ty = {v: vtype(G, v, C) for v in G}
            X = {
                x for x in G if ty[x] == "N2" and not any(ty[u] in ("B0", "B3", "B4") for u in G[x])
            }
            if not X:
                continue
            pats = set()
            for p in P4s:
                nq = set(p) | {u for q in p for u in G[q]}
                if X <= nq:
                    pats.add(canon(ty[v] for v in p))
            cases.append(frozenset(pats))
    return cases


if __name__ == "__main__":
    allcases = []
    for path in sys.argv[1:]:
        lines = [l.strip() for l in open(path) if l.strip()]
        with Pool(10) as pool:
            for cs in pool.imap_unordered(work, lines, chunksize=50):
                allcases.extend(cs)
    print("cases (graph, C5, rotation) with exposed vertices:", len(allcases))
    print("cases with NO dominating induced P4:", sum(1 for c in allcases if not c))
    # greedy cover of cases by patterns
    uncovered = list(range(len(allcases)))
    chosen = []
    while uncovered:
        cnt = Counter()
        for i in uncovered:
            cnt.update(allcases[i])
        if not cnt:
            break
        pat, k = cnt.most_common(1)[0]
        chosen.append((pat, k))
        uncovered = [i for i in uncovered if pat not in allcases[i]]
    print("greedy pattern cover:")
    for pat, k in chosen[:15]:
        print("  ", "-".join(pat), k)
    print("patterns needed:", len(chosen))
