"""Parallel profile of clean graphs: edge cutset?, min |N2| over induced C5, gamma.

Usage: python3 -m crit3.clean_par FILE [JOBS]

Author: Shahid Hussain
"""

import sys
from collections import Counter
from multiprocessing import Pool

from crit3.analyze import masks
from crit3.clean import c5_profile, has_edge_cutset
from crit3.core import from_g6
from crit3.domination import gamma


def work(line):
    G = from_g6(line)
    if has_edge_cutset(G):
        return ("cut", None, None, line)
    prof = c5_profile(G)
    m = min(k for k, _ in prof) if prof else None
    g, _ = gamma(masks(G), G.number_of_nodes())
    return ("ok", m, g, line)


if __name__ == "__main__":
    path = sys.argv[1]
    jobs = int(sys.argv[2]) if len(sys.argv) > 2 else 12
    lines = [l.strip() for l in open(path) if l.strip()]
    minN2 = Counter()
    gam = Counter()
    ex = {}
    with Pool(jobs) as pool:
        for kind, m, g, line in pool.imap_unordered(work, lines, chunksize=500):
            if kind == "cut":
                continue
            minN2[m] += 1
            gam[g] += 1
            ex.setdefault(("N2", m), line)
            ex.setdefault(("g", g), line)
    print(
        f"{path}: min|N2| over C5 (None = no C5): {dict(sorted(minN2.items(), key=lambda t: (t[0] is None, t[0] or 0)))}"
    )
    print(f"   gamma: {dict(sorted(gam.items()))}")
    print(
        f"   examples: max min|N2|: {ex[('N2', max(k for k in minN2 if k is not None))]}  max gamma: {ex[('g', max(gam))]}"
    )
