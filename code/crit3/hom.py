"""Homomorphism tests G -> C_k via SAT.

Usage: python3 -m crit3.hom K FILE...   (reports graphs with no hom to C_K)

Author: Shahid Hussain
"""

import sys

import networkx as nx
from pysat.solvers import Minisat22

from crit3.core import from_g6


def hom_to_cycle(G: nx.Graph, k: int):
    """Return a homomorphism dict v -> Z_k (edges to adjacent residues), or None."""
    nodes = list(G)
    idx = {v: i for i, v in enumerate(nodes)}
    var = lambda v, a: idx[v] * k + a + 1
    with Minisat22() as s:
        for v in nodes:
            s.add_clause([var(v, a) for a in range(k)])
            for a in range(k):
                for b in range(a + 1, k):
                    s.add_clause([-var(v, a), -var(v, b)])
        for u, v in G.edges():
            for a in range(k):
                for b in range(k):
                    if (a - b) % k not in (1, k - 1):
                        s.add_clause([-var(u, a), -var(v, b)])
        if nodes:
            s.add_clause([var(nodes[0], 0)])  # symmetry
        if not s.solve():
            return None
        m = {x for x in s.get_model() if x > 0}
    return {v: next(a for a in range(k) if var(v, a) in m) for v in nodes}


def main(k, paths):
    for p in paths:
        total = nonbip = fails = 0
        bad = []
        with open(p) as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                total += 1
                G = from_g6(line)
                if nx.is_bipartite(G):
                    continue
                nonbip += 1
                if hom_to_cycle(G, k) is None:
                    fails += 1
                    if len(bad) < 5:
                        bad.append(line)
        print(
            f"{p}: {total} graphs, {nonbip} non-bipartite, {fails} with NO hom to C{k}"
            + (f"  e.g. {bad}" if bad else ""),
            flush=True,
        )


if __name__ == "__main__":
    main(int(sys.argv[1]), sys.argv[2:])
