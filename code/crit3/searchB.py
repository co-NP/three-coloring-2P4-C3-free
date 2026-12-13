"""Expansion search for case (B) of Conjecture 6.6: no good anchor => tau_exp <= 2.

A configuration H is meant to be an induced subgraph of a hypothetical counterexample G:
G clean, (2P4,C3)-free, C = vertices 0..4 an induced C5, colouring with the unique colour
at c4 (forced classes B0, B3, B4), no good anchor in G, and tau_exp(G) >= 3.

Prune H if it contains a triangle, an induced 2P4, or a good anchor (all are inherited by G).
Witness rules (each is forced in G):
  R1  a marked exposed vertex with < 3 neighbours in H gets a new neighbour;
  R3  two non-adjacent marked exposed vertices u, v with N_H(u) ⊆ N_H(v) get a new vertex
      adjacent to u and not to v (no dominated pairs in G);
  R2  if some set T of at most 2 vertices of H dominates all marked exposed vertices, G has an
      exposed vertex missed by T: either an unmarked N2-vertex of H (branch: mark it) or a new
      exposed vertex (branch: add it).
A configuration where no rule applies is a CANDIDATE (reported).  The search proves case (B)
if it terminates with no candidates.  A size bound guards against non-termination.

Usage: python3 -m crit3.searchB MAXN [--no-clean]     (--no-clean disables R1, R3: control)

Author: Shahid Hussain
"""

import sys
from itertools import combinations

from pynauty import Graph as NGraph, certificate

from crit3.c7lemmas import has_2p4, has_c3_with

TYPES = ["A0", "A1", "A2", "A3", "A4", "B1", "B2", "N2"]
CNBR = {"A0": [0], "A1": [1], "A2": [2], "A3": [3], "A4": [4], "B1": [0, 2], "B2": [1, 3], "N2": []}


class Conf:
    __slots__ = ("adj", "kind", "marked")

    def __init__(self, adj, kind, marked):
        self.adj = adj  # list of bitmasks
        self.kind = kind  # list: 'C' for 0..4, else type string
        self.marked = marked  # bitmask of marked exposed vertices

    def n(self):
        return len(self.adj)


def base():
    adj = [0] * 5
    for i in range(5):
        j = (i + 1) % 5
        adj[i] |= 1 << j
        adj[j] |= 1 << i
    return Conf(adj, ["C"] * 5, 0)


def bits(m):
    while m:
        b = m & -m
        yield b.bit_length() - 1
        m ^= b


def add_vertex(H, t, nbrs, mark):
    """Return a new configuration with a vertex of type t adjacent to cycle vertices by type
    and to the non-cycle vertices in nbrs (a bitmask); None if pruned."""
    v = H.n()
    adj = list(H.adj) + [0]
    m = nbrs
    for c in CNBR[t]:
        m |= 1 << c
    adj[v] = m
    for u in bits(m):
        adj[u] |= 1 << v
    if has_c3_with(adj, v) or has_2p4(adj, v):
        return None
    G = Conf(adj, H.kind + [t], H.marked | ((1 << v) if mark else 0))
    if good_anchor(G):
        return None
    return G


def good_anchor(H):
    n = H.n()
    for x in range(5, n):
        if H.kind[x] != "N2":
            continue
        for z in bits(H.adj[x]):
            t = H.kind[z]
            if not t.startswith("A"):
                continue
            i = int(t[1])
            ci = i
            for u in bits(H.adj[x]):
                if u == z or (H.adj[u] >> z & 1) or (H.adj[u] >> ci & 1):
                    continue
                Q = (1 << u) | (1 << x) | (1 << z) | (1 << ci)
                NQ = Q
                for q in bits(Q):
                    NQ |= H.adj[q]
                if not (NQ >> ((i + 2) % 5) & 1) and not (NQ >> ((i + 3) % 5) & 1):
                    return True
    return False


def independent_subsets(H, candidates, required, forbidden):
    """All independent sets S of non-cycle vertices with required ⊆ S, S ∩ forbidden = ∅."""
    cand = [u for u in candidates if not (forbidden >> u & 1) and not (required >> u & 1)]
    req = required
    # required set must itself be independent
    for u in bits(req):
        if H.adj[u] & req:
            return
    out = []

    def rec(idx, S):
        if idx == len(cand):
            out.append(S)
            return
        rec(idx + 1, S)
        u = cand[idx]
        if not (H.adj[u] & S):
            rec(idx + 1, S | (1 << u))

    rec(0, req)
    yield from out


def allowed_type_for(H, t, S):
    """Type t is compatible with neighbourhood S: marked exposed vertices may not be adjacent
    to N1 vertices of forced type (none exist here), N2 vertices may be adjacent to anything
    non-cycle; an N1 vertex adjacent to a marked exposed vertex must not be forced (ok)."""
    return True


def extend(H, required, forbidden, mark_new, types):
    n = H.n()
    noncyc = list(range(5, n))
    for t in types:
        for S in independent_subsets(H, noncyc, required, forbidden):
            G = add_vertex(H, t, S, mark_new and t == "N2")
            if G is not None:
                yield G


def dominating_small(H):
    """A set T (|T| <= 2) of vertices dominating all marked exposed vertices, or None."""
    X = H.marked
    if not X:
        return ()
    n = H.n()
    cn = [H.adj[v] | (1 << v) for v in range(n)]
    for a in range(n):
        if cn[a] & X == X:
            return (a,)
    for a, b in combinations(range(n), 2):
        if (cn[a] | cn[b]) & X == X:
            return (a, b)
    return None


def step(H, clean=True):
    """Return list of children configurations, or 'CANDIDATE'."""
    n = H.n()
    if clean:
        # R1
        for x in bits(H.marked):
            if bin(H.adj[x]).count("1") < 3:
                return list(extend(H, 1 << x, 0, False, TYPES))
        # R3
        for u in bits(H.marked):
            for v in bits(H.marked):
                if u != v and not (H.adj[u] >> v & 1) and (H.adj[u] & ~H.adj[v]) == 0:
                    return list(extend(H, 1 << u, 1 << v, False, TYPES))
    # R2
    T = dominating_small(H)
    if T is None:
        return "CANDIDATE"
    Tm = 0
    for t in T:
        Tm |= 1 << t
    forb = Tm
    for t in T:
        forb |= H.adj[t]
    children = []
    # branch 1: mark an existing unmarked N2 vertex missed by T
    for y in range(5, n):
        if H.kind[y] == "N2" and not (H.marked >> y & 1) and not (forb >> y & 1):
            children.append(Conf(H.adj, H.kind, H.marked | (1 << y)))
    # branch 2: new exposed vertex, not adjacent to T
    children.extend(extend(H, 0, forb, True, ["N2"]))
    return children


def rule_instances(H, clean=True):
    """All applicable witness-rule instances, as zero-argument functions producing children."""
    inst = []
    n = H.n()
    if clean:
        for x in bits(H.marked):
            if bin(H.adj[x]).count("1") < 3:
                inst.append(("R1", lambda x=x: list(extend(H, 1 << x, 0, False, TYPES))))
        for u in bits(H.marked):
            for v in bits(H.marked):
                if u != v and not (H.adj[u] >> v & 1) and (H.adj[u] & ~H.adj[v]) == 0:
                    inst.append(
                        ("R3", lambda u=u, v=v: list(extend(H, 1 << u, 1 << v, False, TYPES)))
                    )
    X = H.marked
    if X:
        cn = [H.adj[v] | (1 << v) for v in range(n)]
        Ts = [(a,) for a in range(n) if cn[a] & X == X]
        Ts += [(a, b) for a, b in combinations(range(n), 2) if (cn[a] | cn[b]) & X == X]
        for T in Ts:

            def kids(T=T):
                forb = 0
                for t in T:
                    forb |= (1 << t) | H.adj[t]
                ch = [
                    Conf(H.adj, H.kind, H.marked | (1 << y))
                    for y in range(5, n)
                    if H.kind[y] == "N2" and not (H.marked >> y & 1) and not (forb >> y & 1)
                ]
                ch.extend(extend(H, 0, forb, True, ["N2"]))
                return ch

            inst.append(("R2", kids))
    return inst


def step_min(H, clean=True, stats=None):
    """Branch on the applicable rule instance with the fewest children ('CANDIDATE' if none)."""
    inst = rule_instances(H, clean)
    if not inst:
        return "CANDIDATE"
    best = None
    for name, f in inst:
        ch = f()
        if best is None or len(ch) < len(best[1]):
            best = (name, ch)
            if not ch:
                break
    if stats is not None:
        stats[best[0] + (":dead" if not best[1] else "")] += 1
    return best[1]


def cert(H):
    n = H.n()
    adj = {v: [u for u in bits(H.adj[v])] for v in range(n)}
    parts = [{0}, {1}, {2}, {3}, {4}]
    n1 = {v for v in range(5, n) if H.kind[v] != "N2"}
    mk = {v for v in range(5, n) if H.kind[v] == "N2" and (H.marked >> v & 1)}
    um = {v for v in range(5, n) if H.kind[v] == "N2" and not (H.marked >> v & 1)}
    vc = [p for p in parts + [n1, mk, um] if p]
    g = NGraph(n, directed=False, adjacency_dict=adj, vertex_coloring=vc)
    return (n, len(n1), len(mk), certificate(g))


def search(maxn, clean=True, start_exposed=1, smart=False):
    H = base()
    for _ in range(start_exposed):
        H = add_vertex(H, "N2", 0, True)
    frontier = [H]
    seen = {cert(H)}
    candidates = []
    hit_bound = 0
    level = 0
    while frontier:
        level += 1
        nxt = []
        for H in frontier:
            res = step_min(H, clean, STATS) if smart else step(H, clean)
            if res == "CANDIDATE":
                candidates.append(H)
                continue
            for G in res:
                if G.n() > maxn:
                    hit_bound += 1
                    continue
                c = cert(G)
                if c in seen:
                    continue
                seen.add(c)
                nxt.append(G)
        sizes = {}
        for G in nxt:
            sizes[G.n()] = sizes.get(G.n(), 0) + 1
        print(
            f"round {level}: frontier {len(nxt)} configs, sizes {dict(sorted(sizes.items()))}, candidates so far {len(candidates)}, bound hits {hit_bound}",
            flush=True,
        )
        frontier = nxt
        if candidates and not clean:
            break
    return candidates, hit_bound


from collections import Counter

STATS = Counter()

if __name__ == "__main__":
    maxn = int(sys.argv[1])
    clean = "--no-clean" not in sys.argv
    smart = "--smart" in sys.argv
    cands, hits = search(maxn, clean, smart=smart)
    print("rule usage:", dict(STATS))
    print(f"DONE: candidates {len(cands)}, bound hits {hits}")
    for H in cands[:3]:
        print("  candidate n=", H.n(), "kinds", H.kind, "marked", [v for v in bits(H.marked)])
        print("  adjacency", [sorted(bits(a)) for a in H.adj])
