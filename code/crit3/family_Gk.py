"""Second construction of G_k (via crit3.uniform_designs) and checks for k = 2..9: triangle-free,
r_j exposed and pairwise at distance >= 3, no induced 2P4 (test: components of G - N[Q] are complete
bipartite), clean.  Usage: python3 -m crit3.family_Gk

Author: Shahid Hussain
"""
import sys, networkx as nx
from crit3.uniform_designs import build, triangle, has_2p4, clean_report, exposed_far
classes = {'p': 'B1', 'q': 'B2', 'r': 'N2', 't': 'A1', 'u': 'B3'}
rules = {('p','q'): 'diff', ('p','r'): 'same', ('q','r'): 'same', ('p','t'): 'diff', ('r','t'): 'same',
         ('q','u'): 'diff', ('t','u'): 'all'}
def G_k(k):
    G = build(k, classes, rules)
    order = list(range(5)) + sorted((v for v in G if isinstance(v, tuple)), key=lambda v: (v[1], v[0]))
    return nx.relabel_nodes(G, {v: i for i, v in enumerate(order)}), order
if __name__ == '__main__':
    for k in range(2, 10):
        G, _ = G_k(k)
        H = build(k, classes, rules)
        print(k, 'n', G.number_of_nodes(), 'tri', triangle(H), 'far+exposed', exposed_far(H, k, classes),
              '2P4', has_2p4(H), clean_report(H), flush=True)
    for k in (3, 4, 5):
        G, order = G_k(k)
        H = nx.Graph(); H.add_nodes_from(range(G.number_of_nodes())); H.add_edges_from(G.edges())
        rs = [i for i, v in enumerate(order) if isinstance(v, tuple) and v[0] == 'r']
        print(k, nx.to_graph6_bytes(H, header=False).decode().strip(), ','.join(map(str, rs)))
