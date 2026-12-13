"""Exact 3-colouring algorithm for (2P4, C3)-free graphs.

solve(G) returns a proper 3-colouring {v: 0/1/2} or None.  It is EXACT on every
input; its running time is polynomial whenever the branching width (see below)
is bounded, which is Conjecture 6.6.  Statistics are collected in STATS.

1. Cleaning (each step preserves 3-colourability, colours are reconstructed):
   components; vertex of degree <= 2; dominated vertex (N(u) ⊆ N(v), u !~ v,
   coloured like v); cut vertex; cutset {u,v} with uv an edge.
2. Clean piece:
   - bipartite: 2-colour;
   - no induced C5: constructive Theorem 1.1 (Lemma 3.1 homomorphism if no induced
     C7; otherwise N(c_i) gets colour 2 where A_{i+2} is empty, rest 2-coloured);
     the bipartiteness required by the theorem is ASSERTED, not assumed;
   - otherwise: seed an induced C5 C; for each of its 30 proper colourings phi:
     unit propagation; F = vertices with 3 colours; T = minimum set with
     F ⊆ N(T) ∪ T; branch over colourings of T; propagate; 2-SAT (own SCC solver).
     Branching width = max over phi of |T|.

Author: Shahid Hussain
"""

from __future__ import annotations

import itertools
import sys
from collections import Counter

import networkx as nx

sys.setrecursionlimit(100000)

STATS = Counter()
WIDTHS = []  # branching widths of C5-seeded pieces


def two_sat(nvars, clauses):
    """clauses: list of (a, b) with literals as signed ints 1..nvars.  Returns
    assignment dict var -> bool, or None."""
    N = 2 * nvars
    idx = lambda lit: 2 * (abs(lit) - 1) + (0 if lit > 0 else 1)
    g = [[] for _ in range(N)]
    for a, b in clauses:
        g[idx(-a)].append(idx(b))
        g[idx(-b)].append(idx(a))
    index = [-1] * N
    low = [0] * N
    onst = [False] * N
    comp = [-1] * N
    st = []
    counter = 0
    cc = 0
    for s in range(N):
        if index[s] != -1:
            continue
        work = [(s, 0)]
        while work:
            v, i = work.pop()
            if i == 0:
                index[v] = low[v] = counter
                counter += 1
                st.append(v)
                onst[v] = True
            recurse = False
            while i < len(g[v]):
                w = g[v][i]
                i += 1
                if index[w] == -1:
                    work.append((v, i))
                    work.append((w, 0))
                    recurse = True
                    break
                elif onst[w]:
                    low[v] = min(low[v], index[w])
            if recurse:
                continue
            if low[v] == index[v]:
                while True:
                    w = st.pop()
                    onst[w] = False
                    comp[w] = cc
                    if w == v:
                        break
                cc += 1
            if work:
                u = work[-1][0]
                low[u] = min(low[u], low[v])
    res = {}
    for x in range(1, nvars + 1):
        if comp[idx(x)] == comp[idx(-x)]:
            return None
        res[x] = comp[idx(x)] < comp[idx(-x)]  # Tarjan gives reverse topological order
    return res


def list_colour_2sat(G, L):
    """L: v -> frozenset of colours with 1 <= |L(v)| <= 2.  Exact."""
    var = {}
    lits = {}
    for v, s in L.items():
        if len(s) == 2:
            var[v] = len(var) + 1
            a, b = sorted(s)
            lits[(v, a)] = var[v]
            lits[(v, b)] = -var[v]
    TRUE = "T"

    def lit(v, c):
        s = L[v]
        if c not in s:
            return False
        if len(s) == 1:
            return TRUE
        return lits[(v, c)]

    clauses = []
    for u, v in G.edges():
        for c in L[u] & L[v]:
            a, b = lit(u, c), lit(v, c)
            if a is TRUE and b is TRUE:
                return None
            if a is TRUE:
                clauses.append((-b, -b))
            elif b is TRUE:
                clauses.append((-a, -a))
            else:
                clauses.append((-a, -b))
    sol = two_sat(len(var), clauses)
    if sol is None:
        return None
    col = {}
    for v, s in L.items():
        if len(s) == 1:
            col[v] = next(iter(s))
        else:
            a, b = sorted(s)
            col[v] = a if sol[var[v]] else b
    return col


def propagate(G, L):
    """Unit propagation in place on a dict of sets.  Returns False on a wipe-out."""
    q = [v for v, s in L.items() if len(s) == 1]
    seen = set()
    while q:
        v = q.pop()
        if v in seen:
            continue
        if len(L[v]) == 0:
            return False
        if len(L[v]) != 1:
            continue
        seen.add(v)
        c = next(iter(L[v]))
        for u in G[v]:
            if c in L[u]:
                L[u] = L[u] - {c}
                if not L[u]:
                    return False
                if len(L[u]) == 1:
                    q.append(u)
    return True


def find_induced_cycle(G, length, limit=None):
    """Yield induced cycles of the given length (as tuples), smallest vertex first."""
    nodes = sorted(G)
    adj = {v: set(G[v]) for v in nodes}
    found = 0
    for s in nodes:
        stack = [(s, [s])]
        while stack:
            v, path = stack.pop()
            if len(path) == length:
                if s in adj[v] and path[1] < path[-1]:
                    yield tuple(path)
                    found += 1
                    if limit and found >= limit:
                        return
                continue
            for w in adj[v]:
                if w <= s or w in path:
                    continue
                # w adjacent only to v among path (and to s only if closing)
                bad = False
                for p in path[:-1]:
                    if p in adj[w] and not (p == s and len(path) == length - 1):
                        bad = True
                        break
                if bad:
                    continue
                stack.append((w, path + [w]))


def colour_C5_free(G):
    """G connected, (2P4,C3,C5)-free, non-bipartite.  Constructive Theorem 1.1."""
    C7 = next(find_induced_cycle(G, 7, limit=1), None)
    if C7 is None:
        C9 = next(find_induced_cycle(G, 9, limit=1), None)
        assert C9 is not None, "Theorem 1.1: non-bipartite (2P4,C3,C5)-free graph without C7 or C9"
        STATS["thmA C9 homomorphism"] += 1
        pos = {v: i for i, v in enumerate(C9)}
        res = {}
        for v in G:
            if v in pos:
                res[v] = pos[v]
            else:
                nb = sorted(pos[u] for u in G[v] if u in pos)
                assert len(nb) == 2, "Lemma 3.1 violated (attachment)"
                a, b = nb
                res[v] = (a + 1) % 9 if (b - a) % 9 == 2 else (b + 1) % 9
        col = {v: res[v] % 3 for v in G}
        return col
    STATS["thmA C7 case"] += 1
    pos = {v: i for i, v in enumerate(C7)}
    A = [set() for _ in range(7)]
    for v in G:
        if v in pos:
            continue
        nb = [pos[u] for u in G[v] if u in pos]
        if len(nb) == 1:
            A[nb[0]].add(v)
    j = next(j for j in range(7) if not A[j])  # Lemma 4.2
    i = (j - 2) % 7
    c = C7[i]
    S = set(G[c])
    H = G.subgraph(set(G) - S)
    assert nx.is_bipartite(H), "Lemma 4.3 violated"
    col = {v: 2 for v in S}
    for comp in nx.connected_components(H):
        part = nx.bipartite.color(H.subgraph(comp))
        col.update(part)
    return col


def min_cover(G, F, L, kmax=None):
    """Least T with every f in F in T or adjacent to T.  Exact, via SAT with a
    cardinality constraint (minimum dominating set of F within N[F])."""
    from pysat.card import CardEnc, EncType
    from pysat.solvers import Minisat22

    F = sorted(set(F))
    if not F:
        return []
    cand = sorted({u for f in F for u in G[f]} | set(F))
    idx = {v: i + 1 for i, v in enumerate(cand)}
    for k in range(1, len(cand) + 1):
        with Minisat22() as s:
            for f in F:
                s.add_clause([idx[f]] + [idx[u] for u in G[f]])
            if k < len(cand):
                card = CardEnc.atmost(
                    lits=list(idx.values()), bound=k, top_id=len(cand), encoding=EncType.seqcounter
                )
                for cl in card.clauses:
                    s.add_clause(cl)
            if s.solve():
                model = set(x for x in s.get_model() if x > 0)
                return [v for v in cand if idx[v] in model]
    return cand


C5COLS = [
    c
    for c in itertools.product(range(3), repeat=5)
    if all(c[i] != c[(i + 1) % 5] for i in range(5))
]


def phi_runs(G, C):
    """For each colouring of C: propagated lists and the cover T (None if refuted)."""
    out = []
    for col in C5COLS:
        L = {v: frozenset(range(3)) for v in G}
        for v, c in zip(C, col):
            L[v] = frozenset([c])
        L = {v: set(s) for v, s in L.items()}
        if not propagate(G, L):
            out.append((col, None, None))
            continue
        F = [v for v, s in L.items() if len(s) == 3]
        out.append((col, L, min_cover(G, F, L)))
    return out


def seeded(G, max_seeds=10):
    best = None
    for C in find_induced_cycle(G, 5, limit=max_seeds):
        runs = phi_runs(G, C)
        width = max((len(T) for _, L, T in runs if L is not None), default=0)
        if best is None or width < best[0]:
            best = (width, C, runs)
        if width == 0:
            break
    width, C, runs = best
    WIDTHS.append(width)
    STATS["C5-seeded pieces"] += 1
    for col, L, T in runs:
        if L is None:
            continue
        for tc in itertools.product(*[sorted(L[t]) for t in T]):
            L2 = {v: set(s) for v, s in L.items()}
            ok = True
            for t, c in zip(T, tc):
                if c not in L2[t]:
                    ok = False
                    break
                L2[t] = {c}
            if not ok or not propagate(G, L2):
                continue
            assert all(len(s) <= 2 for s in L2.values()), "cover did not reduce all lists"
            sol = list_colour_2sat(G, {v: frozenset(s) for v, s in L2.items()})
            if sol is not None:
                return sol
    return None


def permute_to_match(col, targets):
    """Permute colours of col so that col[v] == targets[v] for v in targets."""
    perm = {}
    for v, t in targets.items():
        c = col[v]
        if c in perm and perm[c] != t:
            return None
        perm[c] = t
    free_src = [c for c in range(3) if c not in perm]
    free_dst = [c for c in range(3) if c not in perm.values()]
    for a, b in zip(free_src, free_dst):
        perm[a] = b
    return {v: perm[c] for v, c in col.items()}


def solve(G):
    G = nx.Graph(G)
    if G.number_of_nodes() == 0:
        return {}
    if not nx.is_connected(G):
        col = {}
        for comp in nx.connected_components(G):
            c = solve(G.subgraph(comp))
            if c is None:
                return None
            col.update(c)
        return col
    # degree <= 2
    for v in G:
        if G.degree(v) <= 2:
            STATS["reduce: low degree"] += 1
            c = solve(G.subgraph(set(G) - {v}))
            if c is None:
                return None
            used = {c[u] for u in G[v]}
            c[v] = min(set(range(3)) - used)
            return c
    # dominated vertex
    for u in G:
        Nu = set(G[u])
        for v in G:
            if v != u and v not in Nu and Nu <= set(G[v]):
                STATS["reduce: dominated"] += 1
                c = solve(G.subgraph(set(G) - {u}))
                if c is None:
                    return None
                c[u] = c[v]
                return c
    # cut vertex
    if G.number_of_nodes() > 2:
        arts = list(nx.articulation_points(G))
        if arts:
            STATS["reduce: cut vertex"] += 1
            a = arts[0]
            H = G.subgraph(set(G) - {a})
            col = None
            for comp in nx.connected_components(H):
                c = solve(G.subgraph(comp | {a}))
                if c is None:
                    return None
                if col is None:
                    col = c
                else:
                    c = permute_to_match(c, {a: col[a]})
                    col.update(c)
            return col
    # edge cutset
    for x, y in G.edges():
        H = G.subgraph(set(G) - {x, y})
        if H.number_of_nodes() and not nx.is_connected(H):
            STATS["reduce: edge cutset"] += 1
            col = None
            for comp in nx.connected_components(H):
                c = solve(G.subgraph(comp | {x, y}))
                if c is None:
                    return None
                if col is None:
                    col = c
                else:
                    c = permute_to_match(c, {x: col[x], y: col[y]})
                    col.update(c)
            return col
    # clean piece
    if nx.is_bipartite(G):
        STATS["clean: bipartite"] += 1
        return dict(nx.bipartite.color(G))
    if next(find_induced_cycle(G, 5, limit=1), None) is None:
        return colour_C5_free(G)
    return seeded(G)


def is_proper(G, col):
    return (
        col is not None
        and all(v in col for v in G)
        and all(col[u] != col[v] for u, v in G.edges())
        and all(c in (0, 1, 2) for c in col.values())
    )
