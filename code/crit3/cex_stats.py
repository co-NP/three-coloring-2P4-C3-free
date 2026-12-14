"""Branching widths for the graphs of a graph6 file.

For each graph: 3-colourability, the largest tau_exp over all induced 5-cycles and colourings, the least
over cycles C of the largest tau_exp over colourings of C ("best C"), and the same two values for tau(F),
where F is the set of vertices with three colours after propagation and tau(F) its domination number.

Usage: python3 -m crit3.cex_stats FILE

Author: Shahid Hussain
"""
import sys
from collections import Counter
from crit3.core import from_g6, is_3colourable
from crit3.solver import find_induced_cycle, min_cover, propagate, C5COLS
from crit3.fstruct import vtype
from crit3.tau_exposed import tau_exp_max
for l in open(sys.argv[1]):
    l = l.strip(); G = from_g6(l)
    perC = []
    for C in find_induced_cycle(G, 5):
        wexp = 0; wF = 0
        for col in C5COLS:
            L = {v: set(range(3)) for v in G}
            for v, c in zip(C, col): L[v] = {c}
            if not propagate(G, L): continue
            F = [v for v in G if len(L[v]) == 3]
            if F: wF = max(wF, len(min_cover(G, F, L)))
        for r in range(5):
            Cr = tuple(C[(k + r) % 5] for k in range(5))
            ty = {v: vtype(G, v, Cr) for v in G}
            X = [x for x in G if ty[x] == "N2" and not any(ty[u] in ("B0", "B3", "B4") for u in G[x])]
            if X: wexp = max(wexp, len(min_cover(G, X, None)))
        perC.append((wexp, wF))
    print(G.number_of_nodes(), "3col" if is_3colourable(G) else "NOT3col",
          "max tau_exp", max(a for a, _ in perC), "best-C tau_exp", min(a for a, _ in perC),
          "max tau(F)", max(b for _, b in perC), "best-C tau(F)", min(b for _, b in perC), "#C5", len(perC), l)
