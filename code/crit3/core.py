"""Core predicates, implemented independently of gen/critprune.c.

Everything here is deliberately written differently from the C hook
(SAT solver instead of backtracking, VF2 induced-subgraph matching instead
of P4 enumeration) so that the two can be used to cross-validate each other.

Author: Shahid Hussain
"""

from __future__ import annotations

from functools import lru_cache
from itertools import combinations

import networkx as nx
from networkx.algorithms.isomorphism import GraphMatcher
from pysat.solvers import Minisat22


def from_g6(s: str) -> nx.Graph:
    return nx.from_graph6_bytes(s.strip().encode())


def to_g6(G: nx.Graph) -> str:
    return nx.to_graph6_bytes(G, header=False).decode().strip()


def read_g6_file(path):
    with open(path) as f:
        return [from_g6(line) for line in f if line.strip() and not line.startswith(">")]


def k_colouring(G: nx.Graph, k: int = 3):
    """Return a proper k-colouring dict, or None.  Uses SAT."""
    nodes = list(G.nodes())
    if not nodes:
        return {}
    idx = {v: i for i, v in enumerate(nodes)}
    var = lambda v, c: idx[v] * k + c + 1
    with Minisat22() as s:
        for v in nodes:
            s.add_clause([var(v, c) for c in range(k)])
        for u, v in G.edges():
            for c in range(k):
                s.add_clause([-var(u, c), -var(v, c)])
        # symmetry breaking: first vertex gets colour 0
        s.add_clause([var(nodes[0], 0)])
        if not s.solve():
            return None
        model = set(x for x in s.get_model() if x > 0)
    return {v: next(c for c in range(k) if var(v, c) in model) for v in nodes}


def is_3colourable(G: nx.Graph) -> bool:
    return k_colouring(G, 3) is not None


def chromatic_number(G: nx.Graph, upper: int = 8) -> int:
    for k in range(1, upper + 1):
        if k_colouring(G, k) is not None:
            return k
    raise ValueError("chromatic number exceeds bound")


@lru_cache(maxsize=None)
def named(name: str) -> nx.Graph:
    if name == "2P4":
        return nx.disjoint_union(nx.path_graph(4), nx.path_graph(4))
    if name.startswith("P"):
        return nx.path_graph(int(name[1:]))
    if name.startswith("C"):
        return nx.cycle_graph(int(name[1:]))
    if name.startswith("K"):
        return nx.complete_graph(int(name[1:]))
    raise ValueError(name)


def contains_induced(G: nx.Graph, H: nx.Graph) -> bool:
    return GraphMatcher(G, H).subgraph_is_isomorphic()


def induced_copies(G: nx.Graph, H: nx.Graph):
    """Distinct vertex sets inducing a copy of H."""
    seen = set()
    for m in GraphMatcher(G, H).subgraph_isomorphisms_iter():
        key = frozenset(m)
        if key not in seen:
            seen.add(key)
            yield key


def in_class(G: nx.Graph) -> bool:
    """(2P4, C3)-free."""
    return not contains_induced(G, named("C3")) and not contains_induced(G, named("2P4"))


def is_4_vertex_critical(G: nx.Graph) -> bool:
    """chi = 4 and every proper induced subgraph is 3-colourable.
    (Enough to test G - v for every v, by heredity.)"""
    if is_3colourable(G):
        return False
    if not all(is_3colourable(G.subgraph(set(G) - {v})) for v in G):
        return False
    return chromatic_number(G) == 4


def is_4_edge_critical(G: nx.Graph) -> bool:
    """Classical 4-critical: chi = 4 and G - e is 3-colourable for every edge e."""
    if is_3colourable(G):
        return False
    for e in G.edges():
        H = G.copy()
        H.remove_edge(*e)
        if not is_3colourable(H):
            return False
    return True
