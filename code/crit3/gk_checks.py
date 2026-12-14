"""Finite checks for the family G_k (self-contained: networkx only).

G_k: cycle c0..c4; for j in [k]: p_j ~ c0,c2;  q_j ~ c1,c3;  t_j ~ c1;  u_j ~ c2,c4;  r_j ~ p_j,q_j,t_j;
     p_j ~ q_l, t_j ~ p_l, u_j ~ q_l for j != l;  t_j ~ u_l for all j, l.

  python3 -m crit3.gk_checks p4 8      : G_8 has no induced 2P4 (brute force: for every induced P4 Q,
                                         search an induced P4 in G - N[Q] by brute force)
  python3 -m crit3.gk_checks clean K   : G_K and G_{K+1} are clean (the paper uses K = 1)
  python3 -m crit3.gk_checks seed K    : for every induced C5 C' of G_K, some proper colouring of C' survives
                                         unit propagation and leaves every r_j whose index is not used by C'
                                         with three colours (the paper uses K = 1, ..., 7)
  python3 -m crit3.gk_checks sigma 7   : Theorem 6.8(d) as a check: for the colouring sigma (c = 1,2,1,2,3; P,U: 2;
                                         Q,T: 1; R: 3), propagation from sigma on 300 random sets of each size
                                         1, 3, 5, 8, 12 in G_4, G_6, G_8 (random seed 1) and on every induced C5
                                         of G_K gives no empty list and leaves every r_j with untouched index
                                         (none of p_j, q_j, t_j, r_j in the set) with three colours.

Author: Shahid Hussain
"""
import sys, itertools
import networkx as nx


def G_k(k):
    G = nx.cycle_graph(5)
    att = {'p': (0, 2), 'q': (1, 3), 't': (1,), 'u': (2, 4), 'r': ()}
    for j in range(k):
        for c, cs in att.items():
            for x in cs:
                G.add_edge((c, j), x)
        G.add_edges_from([(('r', j), ('p', j)), (('r', j), ('q', j)), (('r', j), ('t', j))])
    for j in range(k):
        for l in range(k):
            if j != l:
                G.add_edges_from([(('p', j), ('q', l)), (('t', j), ('p', l)), (('u', j), ('q', l))])
            G.add_edge(('t', j), ('u', l))
    return G


def induced_p4s(G, verts=None):
    S = set(G) if verts is None else set(verts)
    out = []
    for b in S:
        for c in G[b]:
            if c not in S:
                continue
            for a in G[b]:
                if a == c or a not in S or G.has_edge(a, c):
                    continue
                for d in G[c]:
                    if d == b or d not in S or G.has_edge(d, b) or G.has_edge(d, a) or d == a:
                        continue
                    out.append((a, b, c, d))
    return out


def check_p4(k):
    G = G_k(k)
    assert not any(set(G[u]) & set(G[v]) for u, v in G.edges()), "triangle"
    Ps = induced_p4s(G)
    print(f"G_{k}: n={G.number_of_nodes()}, ordered induced P4s: {len(Ps)}")
    for Q in Ps:
        N = set(Q).union(*(G[q] for q in Q))
        if induced_p4s(G, set(G) - N):
            print("2P4 found with", Q); return
    print(f"G_{k} has no induced 2P4")


def is_clean(G):
    if min(d for _, d in G.degree()) < 3:
        return False, "degree"
    for u in G:
        for v in G:
            if u != v and not G.has_edge(u, v) and set(G[u]) <= set(G[v]):
                return False, ("dominated", u, v)
    for S in itertools.chain(([v] for v in G), (list(e) for e in G.edges())):
        if not nx.is_connected(G.subgraph(set(G) - set(S))):
            return False, ("separator", S)
    return True, ""


def propagate(G, L):
    L = {v: set(s) for v, s in L.items()}
    queue = [v for v in G if len(L[v]) == 1]
    done = set()
    while queue:
        v = queue.pop()
        if v in done:
            continue
        done.add(v)
        (c,) = tuple(L[v])
        for w in G[v]:
            if c in L[w]:
                L[w].discard(c)
                if not L[w]:
                    return None
                if len(L[w]) == 1:
                    queue.append(w)
    return L


def check_seed(k):
    G = G_k(k)
    cycles = set()
    nodes = list(G)
    idx = {v: i for i, v in enumerate(nodes)}
    for a in nodes:
        for b in G[a]:
            for c in G[b]:
                if c == a or G.has_edge(a, c):
                    continue
                for d in G[c]:
                    if d in (a, b) or G.has_edge(d, a) or G.has_edge(d, b):
                        continue
                    for e in G[d]:
                        if e in (a, b, c) or not G.has_edge(e, a) or G.has_edge(e, b) or G.has_edge(e, c):
                            continue
                        cyc = (a, b, c, d, e)
                        m = min(range(5), key=lambda i: idx[cyc[i]])
                        rot = cyc[m:] + cyc[:m]
                        if idx[rot[1]] > idx[rot[4]]:
                            rot = (rot[0],) + tuple(reversed(rot[1:]))
                        cycles.add(rot)
    print(f"G_{k}: {len(cycles)} induced 5-cycles")
    cols = [c for c in itertools.product(range(3), repeat=5) if all(c[i] != c[(i + 1) % 5] for i in range(5))]
    bad = 0
    for cyc in cycles:
        used = {v[1] for v in cyc if isinstance(v, tuple)}
        survivors = 0; good = 0
        for col in cols:
            L = {v: {0, 1, 2} for v in G}
            for v, c in zip(cyc, col):
                L[v] = {c}
            L = propagate(G, L)
            if L is None:
                continue
            survivors += 1
            if all(len(L[('r', j)]) == 3 for j in range(k) if j not in used):
                good += 1
        if good == 0:
            print("no colouring of", cyc, "keeps all untouched r_j at three colours"); bad += 1
    print("violations:", bad)


def sigma(v):
    if not isinstance(v, tuple):
        return (0, 1, 0, 1, 2)[v]          # colours 1,2,1,2,3 written as 0,1,0,1,2
    return {'p': 1, 'q': 0, 't': 0, 'u': 1, 'r': 2}[v[0]]


def sigma_violations(G, k, S):
    L = {v: {0, 1, 2} for v in G}
    for v in S:
        L[v] = {sigma(v)}
    L = propagate(G, L)
    if L is None:
        return 1
    touched = {v[1] for v in S if isinstance(v, tuple) and v[0] in 'pqtr'}
    return sum(1 for j in range(k) if j not in touched and len(L[('r', j)]) != 3)


def check_sigma(kc):
    import random
    rng = random.Random(1)
    bad = tested = 0
    for k in (4, 6, 8):
        G = G_k(k)
        assert all(sigma(a) != sigma(b) for a, b in G.edges()), "sigma not proper"
        V = list(G)
        for size in (1, 3, 5, 8, 12):
            for _ in range(300):
                bad += sigma_violations(G, k, rng.sample(V, size)); tested += 1
    print(f"random sets: {tested}, violations: {bad}")
    G = G_k(kc)
    cycles = set()
    for a in G:
        for b in G[a]:
            for c in G[b]:
                if c == a or G.has_edge(a, c):
                    continue
                for d in G[c]:
                    if d in (a, b) or G.has_edge(d, a) or G.has_edge(d, b):
                        continue
                    for e in G[d]:
                        if e not in (a, b, c) and G.has_edge(e, a) and not G.has_edge(e, b) and not G.has_edge(e, c):
                            cycles.add(frozenset((a, b, c, d, e)))
    bad = sum(sigma_violations(G, kc, cyc) for cyc in cycles)
    print(f"G_{kc}: induced 5-cycles {len(cycles)}, violations: {bad}")


if __name__ == "__main__":
    what, k = sys.argv[1], int(sys.argv[2])
    if what == "p4":
        check_p4(k)
    elif what == "clean":
        for kk in range(k, k + 2):
            print(f"G_{kk} clean:", is_clean(G_k(kk)))
    elif what == "seed":
        check_seed(k)
    elif what == "sigma":
        check_sigma(k)
