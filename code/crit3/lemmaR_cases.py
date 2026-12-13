"""Case analysis for a hand proof of Lemma 4.3 (A_2 empty => G - N(c0) bipartite).

Setting: C = c0..c6 induced C7, G (2P4,C3,C5)-free, A_2 empty.
G' = G - N(c0).  E = {c2,c4} ∪ A3 ∪ A5 ∪ B2 ∪ B4,  O = {c3,c5} ∪ A4 ∪ B3 ∪ B5,
R = A1 ∪ A6 ∪ B0 ∪ D.

Each case below is a fixed small graph: C plus named vertices whose edges are all
determined.  For each case we report a witness (triangle, 5-cycle or induced 2P4)
or report that the case SURVIVES (then more argument is needed).

Usage: python3 -m crit3.lemmaR_cases

Author: Shahid Hussain
"""

import itertools

import networkx as nx
from networkx.algorithms.isomorphism import GraphMatcher

TYPES = {  # neighbourhood on C
    "A1": [1],
    "A3": [3],
    "A4": [4],
    "A5": [5],
    "A6": [6],
    "B0": [6, 1],
    "B2": [1, 3],
    "B3": [2, 4],
    "B4": [3, 5],
    "B5": [4, 6],
    "D": [],
}
R_TYPES = ["A1", "A6", "B0", "D"]
E_FOR_R = ["A3", "A5", "B2", "B4"]  # E-vertices an R-vertex can see (no c's)
O_FOR_R = ["A4", "B3", "B5"]
N3 = {"A3", "B2", "B4"}  # E-types adjacent to c3
N5 = {"A5", "B4"}  # E-types adjacent to c5

P4 = nx.path_graph(4)
TWO_P4 = nx.disjoint_union(P4, P4)


def build(named, edges):
    """named: dict name -> type; edges: list of (name, name)."""
    G = nx.cycle_graph(7)
    G = nx.relabel_nodes(G, {i: f"c{i}" for i in range(7)})
    for v, t in named.items():
        G.add_node(v)
        for i in TYPES[t]:
            G.add_edge(v, f"c{i}")
    G.add_edges_from(edges)
    return G


def witness(G):
    for a, b, c in itertools.combinations(G, 3):
        if G.has_edge(a, b) and G.has_edge(b, c) and G.has_edge(a, c):
            return ("triangle", (a, b, c))
    for cyc in nx.simple_cycles(G.to_directed()):
        if len(cyc) == 5:
            return ("5-cycle", tuple(cyc))
    for m in GraphMatcher(G, TWO_P4).subgraph_isomorphisms_iter():
        inv = {v: k for k, v in m.items()}
        p = [inv[i] for i in range(4)]
        q = [inv[i] for i in range(4, 8)]
        return ("2P4", ("-".join(p), "-".join(q)))
    return None


def report(title, cases):
    print(f"\n=== {title}: {len(cases)} cases ===")
    surv = 0
    for desc, G in cases:
        w = witness(G)
        if w is None:
            surv += 1
            print(f"  SURVIVES: {desc}")
        else:
            print(f"  {desc:55s} -> {w[0]}: {w[1]}")
    print(f"  surviving cases: {surv}")


def case_Fe():
    """u ~ v in R, u ~ e1, v ~ e2, e1 in E3\\E5 = {A3,B2}, e2 in E5\\E3 = {A5};
    u not adjacent to e2, v not adjacent to e1 (all other combinations give a
    closed walk of length 5 through c3 or c5)."""
    cases = []
    for tu, tv in itertools.product(R_TYPES, repeat=2):
        for te1 in ("A3", "B2"):
            named = {"u": tu, "v": tv, "e1": te1, "e2": "A5"}
            G = build(named, [("u", "v"), ("u", "e1"), ("v", "e2")])
            cases.append((f"u:{tu} v:{tv} e1:{te1} e2:A5", G))
    return cases


def case_Ff():
    """u ~ w ~ v in R, u !~ v, w has no neighbour in E ∪ O, u ~ e in E, v ~ o in O,
    u has no O-neighbour, v no E-neighbour, e !~ o."""
    cases = []
    for tu, tw, tv in itertools.product(R_TYPES, repeat=3):
        for te in E_FOR_R:
            for to in O_FOR_R:
                named = {"u": tu, "w": tw, "v": tv, "e": te, "o": to}
                G = build(named, [("u", "w"), ("w", "v"), ("u", "e"), ("v", "o")])
                cases.append((f"u:{tu} w:{tw} v:{tv} e:{te} o:{to}", G))
    return cases


if __name__ == "__main__":
    report("(F-e) adjacent R-vertices both seeing E", case_Fe())
    report("(F-f) R-vertices at distance 2 in R seeing E and O", case_Ff())
