"""Validate crit3.solver against SAT and collect branching widths.

Usage: python3 -m crit3.solver_check FILE [JOBS] [EXPECT]   (EXPECT: col / noncol / any)

Author: Shahid Hussain
"""

import sys
from collections import Counter
from multiprocessing import Pool

from crit3 import solver
from crit3.core import from_g6, is_3colourable


def work(line):
    solver.STATS.clear()
    solver.WIDTHS.clear()
    G = from_g6(line)
    col = solver.solve(G)
    truth = is_3colourable(G)
    ok = (col is not None) == truth and (col is None or solver.is_proper(G, col))
    return ok, truth, dict(solver.STATS), list(solver.WIDTHS), line


if __name__ == "__main__":
    path = sys.argv[1]
    jobs = int(sys.argv[2]) if len(sys.argv) > 2 else 10
    lines = [l.strip() for l in open(path) if l.strip()]
    stats = Counter()
    widths = Counter()
    res = Counter()
    bad = []
    with Pool(jobs) as pool:
        for ok, truth, st, ws, line in pool.imap_unordered(work, lines, chunksize=100):
            res["agree" if ok else "DISAGREE"] += 1
            res["3-colourable" if truth else "not 3-colourable"] += 1
            stats.update(st)
            widths.update(ws)
            if not ok and len(bad) < 5:
                bad.append(line)
    print(f"{path}: {dict(res)}")
    print(f"   steps: {dict(stats)}")
    print(f"   branching widths of C5-seeded clean pieces: {dict(sorted(widths.items()))}")
    if bad:
        print("   DISAGREEMENTS:", bad)
