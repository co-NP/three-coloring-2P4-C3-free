"""Cross-validate the pruned C generator against a brute-force Python filter.

Brute force: stock `geng -tcd3 n` (all connected triangle-free graphs with
min degree >= 3, no pruning by colourability or 2P4), filtered by crit3.core.
Pruned:      gen/geng_crit -tcd3 n.
Both lists are canonically labelled with networkx's WL hash + isomorphism
check, and compared as multisets.

Usage: python3 -m crit3.validate NMAX

Author: Shahid Hussain
"""

import subprocess
import sys
from pathlib import Path

import networkx as nx

from crit3.core import from_g6, in_class, is_4_vertex_critical, is_3colourable

ROOT = Path(__file__).resolve().parent.parent
GENG_CRIT = ROOT / "gen" / "geng_crit"
GENG_COL = ROOT / "gen" / "geng_col"


def run(cmd):
    out = subprocess.run(cmd, capture_output=True, text=True, check=True).stdout
    return [from_g6(l) for l in out.splitlines() if l.strip()]


def same_iso_classes(A, B):
    if len(A) != len(B):
        return False
    rem = list(B)
    for G in A:
        for i, H in enumerate(rem):
            if nx.is_isomorphic(G, H):
                del rem[i]
                break
        else:
            return False
    return not rem


def main(nmax):
    ok = True
    for n in range(4, nmax + 1):
        brute_all = run(["geng", "-tcd3q", str(n)])
        brute = [G for G in brute_all if in_class(G) and is_4_vertex_critical(G)]
        pruned = run([str(GENG_CRIT), "-tcd3q", str(n)])
        good = same_iso_classes(brute, pruned)
        ok &= good
        print(
            f"crit n={n:2d}: candidates={len(brute_all):7d} brute={len(brute):3d} "
            f"pruned={len(pruned):3d} {'OK' if good else 'MISMATCH'}",
            flush=True,
        )
    # the class itself (3-colourable, connected) on small n
    for n in range(1, min(nmax, 10) + 1):
        brute = [G for G in run(["geng", "-tcq", str(n)]) if in_class(G) and is_3colourable(G)]
        pruned = run([str(GENG_COL), "-tcq", str(n)])
        good = len(brute) == len(pruned)
        ok &= good
        print(
            f"class n={n:2d}: brute={len(brute):6d} pruned={len(pruned):6d} {'OK' if good else 'MISMATCH'}",
            flush=True,
        )
    print("ALL OK" if ok else "FAILURES PRESENT")
    return ok


if __name__ == "__main__":
    sys.exit(0 if main(int(sys.argv[1])) else 1)
