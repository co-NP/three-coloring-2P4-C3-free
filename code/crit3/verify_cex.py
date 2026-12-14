"""Independent check (networkx only, no project code) of a graph with tau_exp >= 3: triangle-free, no induced
2P4, clean, and the largest tau_exp over all induced 5-cycles and colourings, all by brute force.

Usage: python3 crit3/verify_cex.py GRAPH6

Author: Shahid Hussain
"""
import sys, itertools
import networkx as nx

g6 = sys.argv[1]
G = nx.from_graph6_bytes(g6.encode())
n = G.number_of_nodes()
adj = {v: set(G[v]) for v in G}
print("n =", n, "m =", G.number_of_edges(), "connected:", nx.is_connected(G))
# C3-free
assert not any(adj[u] & adj[v] for u, v in G.edges()), "triangle"
# induced P4s by brute force
p4s = []
for a, b, c, d in itertools.permutations(G, 4):
    if a < d and b in adj[a] and c in adj[b] and d in adj[c] and c not in adj[a] and d not in adj[a] and d not in adj[b]:
        p4s.append((a, b, c, d))
cl = lambda S: set(S) | set().union(*(adj[s] for s in S))
two = any(not (set(Q) & cl(P)) for P in p4s for Q in p4s)
print("induced P4s:", len(p4s), "contains 2P4:", two)
# clean
mindeg = min(len(adj[v]) for v in G)
dom = [(u, v) for u in G for v in G if u != v and v not in adj[u] and adj[u] <= adj[v]]
cutv = list(nx.articulation_points(G))
ecut = [(u, v) for u, v in G.edges() if not nx.is_connected(G.subgraph(set(G) - {u, v}))]
print("min degree", mindeg, "dominated pairs", dom, "cut vertices", cutv, "edge cutsets", ecut)
# tau_exp over every induced C5 and every proper colouring of it (exposed = no neighbour with a forced colour)
worst = (0, None)
for cyc in itertools.permutations(G, 5):
    if cyc[0] != min(cyc) or cyc[1] > cyc[4]:
        continue
    if not all(cyc[(i + 1) % 5] in adj[cyc[i]] for i in range(5)):
        continue
    if any(cyc[(i + 2) % 5] in adj[cyc[i]] for i in range(5)):
        continue
    for col in itertools.product(range(3), repeat=5):
        if any(col[i] == col[(i + 1) % 5] for i in range(5)):
            continue
        cmap = dict(zip(cyc, col))
        N1 = {v for v in G if v not in cmap and adj[v] & set(cyc)}
        N2 = set(G) - set(cyc) - N1
        forced = {v for v in N1 if len({cmap[c] for c in adj[v] & set(cyc)}) == 2}
        X = [x for x in N2 if not adj[x] & forced]
        if not X:
            continue
        t = next(k for k in range(0, len(X) + 1)
                 if any(all(x in T or adj[x] & set(T) for x in X) for T in itertools.combinations(G, k)))
        if t > worst[0]:
            worst = (t, (cyc, col, sorted(X)))
print("max tau_exp:", worst[0], worst[1])
