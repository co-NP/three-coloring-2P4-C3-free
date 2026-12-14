"""networkx-only brute-force check of G_k: triangle-free, no induced 2P4, clean, and for C = (0,1,2,3,4)
with colouring (1,2,1,2,3): r_j in N2, exposed, pairwise at distance >= 3 (so tau_exp >= k).

Usage: python3 crit3/verify_family.py GRAPH6 R_POSITIONS   (as in data/counterexF/family_Gk.txt)

Author: Shahid Hussain
"""
import sys, itertools, networkx as nx
G = nx.from_graph6_bytes(sys.argv[1].encode()); rs = [int(x) for x in sys.argv[2].split(',')]
adj = {v: set(G[v]) for v in G}
assert not any(adj[u] & adj[v] for u, v in G.edges())
p4 = [(a,b,c,d) for a,b,c,d in itertools.permutations(G,4) if a<d and b in adj[a] and c in adj[b] and d in adj[c]
      and c not in adj[a] and d not in adj[a] and d not in adj[b]]
cl = lambda S: set(S) | set().union(*(adj[s] for s in S))
assert not any(not (set(Q) & cl(P)) for P in p4 for Q in p4), "2P4"
assert min(map(len, adj.values())) >= 3
assert not [(u,v) for u in G for v in G if u!=v and v not in adj[u] and adj[u] <= adj[v]]
assert nx.is_biconnected(G) and all(nx.is_connected(G.subgraph(set(G)-{u,v})) for u,v in G.edges())
C = [0,1,2,3,4]; col = [1,2,1,2,3]
assert all(C[(i+1)%5] in adj[C[i]] for i in range(5)) and not any(C[(i+2)%5] in adj[C[i]] for i in range(5))
cmap = dict(zip(C, col))
N1 = {v for v in G if v not in cmap and adj[v] & set(C)}
forced = {v for v in N1 if len({cmap[c] for c in adj[v] & set(C)}) == 2}
for r in rs:
    assert r not in N1 and r not in C and not adj[r] & forced
assert all(not G.has_edge(a,b) and not adj[a] & adj[b] for a,b in itertools.combinations(rs,2))
print("OK n=%d: clean, (2P4,C3)-free, %d exposed vertices pairwise at distance >= 3 => tau_exp >= %d; #P4=%d" % (len(G), len(rs), len(rs), len(p4)))
