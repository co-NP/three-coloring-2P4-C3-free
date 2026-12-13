"""Random search for large clean (2P4,C3)-free graphs, testing Conjectures D and E.

Growth: start from C5; repeatedly add a vertex whose neighbourhood is a random
independent set (random size, biased towards copying/perturbing an existing
neighbourhood so that graphs stay dense); reject additions that create C3 or an
induced 2P4.  Then clean: delete vertices of degree <= 2 and dominated vertices
(N(u) ⊆ N(v), u !~ v) until none remain, split off the largest biconnected
piece without edge cutset.  Report n, gamma (SAT), and min over induced P4 of
|V - N[P]|.

Usage: python3 -m crit3.randomclean TRIALS TARGET_N SEED

Author: Shahid Hussain
"""

import random
import sys
from functools import reduce
from itertools import combinations

import networkx as nx
from pysat.card import CardEnc, EncType
from pysat.solvers import Minisat22

from crit3.analyze import induced_cycles, masks
from crit3.c7lemmas import has_2p4, has_c3_with
from crit3.domstruct import induced_p4s


def try_add(adj, nbrs):
    v = len(adj)
    a = list(adj) + [0]
    for u in nbrs:
        a[u] |= 1 << v
        a[v] |= 1 << u
    if has_c3_with(a, v) or has_2p4(a, v):
        return None
    return a


def grow(target, rng):
    adj = [0] * 5
    for i in range(5):
        adj[i] |= 1 << ((i + 1) % 5)
        adj[(i + 1) % 5] |= 1 << i
    fails = 0
    while len(adj) < target and fails < 4000:
        n = len(adj)
        r = rng.random()
        if r < 0.5:
            # random maximal independent set, each vertex kept w.p. 0.8 (dense growth)
            order = list(range(n))
            rng.shuffle(order)
            mis = []
            for u in order:
                if all(not adj[u] >> w & 1 for w in mis):
                    mis.append(u)
            nb = [u for u in mis if rng.random() < 0.8]
        elif r < 0.8:
            # perturb an existing neighbourhood: keep each neighbour w.p. 0.7, add random extra
            base = [u for u in range(n) if adj[rng.randrange(n)] >> u & 1]
            nb = {u for u in base if rng.random() < 0.7}
            for _ in range(rng.randrange(3)):
                nb.add(rng.randrange(n))
            nb = sorted(nb)
        else:
            k = rng.randint(1, max(1, n // 3))
            nb = sorted(rng.sample(range(n), k))
        # independent-set repair: drop vertices adjacent to earlier chosen ones
        ind = []
        for u in nb:
            if all(not adj[u] >> w & 1 for w in ind):
                ind.append(u)
        if len(ind) < 1:
            fails += 1
            continue
        a = try_add(adj, ind)
        if a is None:
            fails += 1
            continue
        adj = a
    G = nx.Graph()
    G.add_nodes_from(range(len(adj)))
    for v in range(len(adj)):
        for u in range(v):
            if adj[v] >> u & 1:
                G.add_edge(u, v)
    return G


def clean(G):
    G = G.copy()
    changed = True
    while changed:
        changed = False
        low = [v for v in G if G.degree(v) <= 2]
        if low:
            G.remove_nodes_from(low)
            changed = True
            continue
        for u in list(G):
            Nu = set(G[u])
            for v in G:
                if v != u and v not in Nu and Nu <= set(G[v]):
                    G.remove_node(u)
                    changed = True
                    break
            if changed:
                break
        if changed:
            continue
        # split at cut vertices / edge cutsets: keep the largest piece (with separator)
        if G.number_of_nodes() and not nx.is_biconnected(G):
            comps = max(nx.biconnected_components(G), key=len)
            G = G.subgraph(comps).copy()
            changed = True
            continue
        for u, v in list(G.edges()):
            H = G.copy()
            H.remove_nodes_from([u, v])
            if H.number_of_nodes() and not nx.is_connected(H):
                piece = max(nx.connected_components(H), key=len) | {u, v}
                G = G.subgraph(piece).copy()
                changed = True
                break
    return nx.convert_node_labels_to_integers(G)


def gamma(G, kmax=12):
    nodes = list(G)
    idx = {v: i + 1 for i, v in enumerate(nodes)}
    for k in range(1, kmax + 1):
        with Minisat22() as s:
            for v in nodes:
                s.add_clause([idx[v]] + [idx[u] for u in G[v]])
            card = CardEnc.atmost(
                lits=list(idx.values()), bound=k, top_id=len(nodes), encoding=EncType.seqcounter
            )
            for cl in card.clauses:
                s.add_clause(cl)
            if s.solve():
                return k
    return None


def min_R(G):
    n = G.number_of_nodes()
    adj = masks(G)
    full = (1 << n) - 1
    cn = [adj[v] | (1 << v) for v in range(n)]
    return min(
        bin(full & ~reduce(lambda a, v: a | cn[v], p, 0)).count("1") for p in induced_p4s(adj, n)
    )


def main(trials, target, seed):
    rng = random.Random(seed)
    best = {}
    for t in range(trials):
        G = clean(grow(target, rng))
        n = G.number_of_nodes()
        if n < 10:
            continue
        adj = masks(G)
        if not any(len(c) == 5 for c in induced_cycles(adj, n)):
            continue
        g, r = gamma(G), min_R(G)
        key = (g, r)
        if key not in best or n > best[key][0]:
            best[key] = (n, nx.to_graph6_bytes(G, header=False).decode().strip())
        print(f"trial {t}: clean n={n} m={G.number_of_edges()} gamma={g} minR={r}", flush=True)
    print("summary (gamma, minR) -> largest n:", {k: v[0] for k, v in sorted(best.items())})
    for k, v in sorted(best.items()):
        if k[0] >= 5 or k[1] >= 3:
            print("   notable", k, v[1])


if __name__ == "__main__":
    main(int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]))
