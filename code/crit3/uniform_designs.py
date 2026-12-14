"""Index-uniform graphs (Section 7.3 of the paper).  Classes per index j: p (B1), q (B2), r (N2), plus extra
classes with given cycle type.  Edge rule between classes: 'none', 'same', 'diff', 'all'.

Author: Shahid Hussain
"""
import itertools, sys
import networkx as nx

CYC = {'A0': [0], 'A1': [1], 'A2': [2], 'A3': [3], 'A4': [4], 'N2': [],
       'B0': [4, 1], 'B1': [0, 2], 'B2': [1, 3], 'B3': [2, 4], 'B4': [3, 0]}


def build(k, classes, rules):
    """classes: dict name -> type; rules: dict (a,b) -> rule (a <= b in sorted order)."""
    G = nx.cycle_graph(5)
    for name, t in classes.items():
        for j in range(k):
            G.add_node((name, j))
            for c in CYC[t]:
                G.add_edge((name, j), c)
    for (a, b), rule in rules.items():
        for j in range(k):
            for l in range(k):
                if a == b and j >= l:
                    continue
                ok = {'none': False, 'same': j == l, 'diff': j != l, 'all': True}[rule]
                if ok and (a, j) != (b, l):
                    G.add_edge((a, j), (b, l))
    return G


def triangle(G):
    return any(set(G[u]) & set(G[v]) for u, v in G.edges())


def p4free_tf(H):
    # triangle-free graph is P4-free iff every component is complete bipartite (or single vertex)
    for comp in nx.connected_components(H):
        S = H.subgraph(comp)
        if len(comp) <= 2:
            continue
        if not nx.is_bipartite(S):
            return False
        X, Y = nx.bipartite.sets(S)
        if S.number_of_edges() != len(X) * len(Y):
            return False
    return True


def has_2p4(G):
    adj = {v: set(G[v]) for v in G}
    for b, c in G.edges():
        for bb, cc in ((b, c), (c, b)):
            for a in adj[bb] - adj[cc] - {cc}:
                for d in adj[cc] - adj[bb] - {bb}:
                    if d in adj[a] or a == d:
                        continue
                    N = {a, bb, cc, d} | adj[a] | adj[bb] | adj[cc] | adj[d]
                    if not p4free_tf(G.subgraph(set(G) - N)):
                        return (a, bb, cc, d)
    return None


def clean_report(G):
    adj = {v: set(G[v]) for v in G}
    if min(len(a) for a in adj.values()) < 3:
        return "deg"
    for u in G:
        for v in G:
            if u != v and v not in adj[u] and adj[u] <= adj[v]:
                return "dom"
    if not nx.is_biconnected(G):
        return "cutv"
    for u, v in G.edges():
        if not nx.is_connected(G.subgraph(set(G) - {u, v})):
            return "ecut"
    return "clean"


def exposed_far(G, k, classes):
    """r_j are in N2, exposed (no neighbour of type B0,B3,B4), pairwise at distance >= 3."""
    rs = [('r', j) for j in range(k)]
    bad_types = {n for n, t in classes.items() if t in ('B0', 'B3', 'B4')}
    for r in rs:
        if any(u in range(5) for u in G[r]):
            return False
        if any(isinstance(u, tuple) and u[0] in bad_types for u in G[r]):
            return False
    for a, b in itertools.combinations(rs, 2):
        if G.has_edge(a, b) or set(G[a]) & set(G[b]):
            return False
    return True
