"""Structural profile of 4-vertex-critical (2P4,C3)-free graphs.

Usage: python3 -m crit3.analyze data/crit_n13.g6 [more files...]
Writes data/props_nN.jsonl (one JSON record per graph) and prints a summary.

Author: Shahid Hussain
"""

from __future__ import annotations

import json
import sys
from collections import Counter
from itertools import combinations
from pathlib import Path

import networkx as nx

from crit3.core import from_g6, is_4_edge_critical


def masks(G):
    nodes = sorted(G)
    assert nodes == list(range(len(nodes)))
    return [sum(1 << u for u in G[v]) for v in nodes]


def closed_nbhd(adj, S):
    """N[S] as a bitmask, S a bitmask."""
    out = S
    s = S
    while s:
        v = (s & -s).bit_length() - 1
        out |= adj[v]
        s &= s - 1
    return out


def bits(S):
    while S:
        v = (S & -S).bit_length() - 1
        yield v
        S &= S - 1


def induced_cycles(adj, n):
    """All chordless cycles of length >= 4, each once, as tuples.  Assumes triangle-free."""
    out = []

    def extend(path, pmask, interior_nb):
        last = path[-1]
        s = path[0]
        for w in bits(adj[last] & ~pmask):
            if w < s:
                continue
            # w must have no neighbours on path other than last (and s, to close)
            other = adj[w] & pmask & ~(1 << last)
            if other == 0:
                extend(path + [w], pmask | (1 << w), None)
            elif other == (1 << s) and len(path) >= 3 and path[1] < w:
                out.append(tuple(path + [w]))

    for s in range(n):
        for v1 in bits(adj[s]):
            if v1 > s:
                extend([s, v1], (1 << s) | (1 << v1), None)
    return out


def longest_induced_path(adj, n, cap=12):
    best = 1

    def ext(path, pmask):
        nonlocal best
        best = max(best, len(path))
        if best >= cap:
            return
        last = path[-1]
        for w in bits(adj[last] & ~pmask):
            if adj[w] & pmask & ~(1 << last) == 0:
                ext(path + [w], pmask | (1 << w))

    for s in range(n):
        ext([s], 1 << s)
    return best


def domination_number(adj, n):
    full = (1 << n) - 1
    for k in range(1, n + 1):
        for S in combinations(range(n), k):
            m = sum(1 << v for v in S)
            if closed_nbhd(adj, m) == full:
                return k
    return n


def connected_domination_number(G, adj, n):
    full = (1 << n) - 1
    for k in range(1, n + 1):
        for S in combinations(range(n), k):
            m = sum(1 << v for v in S)
            if closed_nbhd(adj, m) == full and nx.is_connected(G.subgraph(S)):
                return k
    return n


def cograph_shape(G, S):
    """Describe G[S] (triangle-free, typically P4-free => disjoint union of
    complete bipartite graphs and isolated vertices) as a sorted tuple."""
    H = G.subgraph(S)
    shape = []
    for comp in nx.connected_components(H):
        C = H.subgraph(comp)
        if len(comp) == 1:
            shape.append("K1")
        elif nx.is_bipartite(C):
            a, b = nx.bipartite.sets(C)
            kind = "K" if C.number_of_edges() == len(a) * len(b) else "B"
            shape.append(f"{kind}{min(len(a),len(b))},{max(len(a),len(b))}")
        else:
            shape.append(f"nb{len(comp)}")
    return tuple(sorted(shape))


def profile(g6):
    G = from_g6(g6)
    n, m = G.number_of_nodes(), G.number_of_edges()
    adj = masks(G)
    full = (1 << n) - 1
    degs = sorted((d for _, d in G.degree()), reverse=True)
    cyc = induced_cycles(adj, n)
    cyc_len = Counter(len(c) for c in cyc)
    c5s = [c for c in cyc if len(c) == 5]
    c5_n2 = []
    c5_shapes = Counter()
    for c in c5s:
        cm = sum(1 << v for v in c)
        n2 = full & ~closed_nbhd(adj, cm)
        c5_n2.append(bin(n2).count("1"))
        c5_shapes[cograph_shape(G, list(bits(n2)))] += 1
    in_c5 = 0
    for c in c5s:
        in_c5 |= sum(1 << v for v in c)
    return {
        "g6": g6,
        "n": n,
        "m": m,
        "degrees": degs,
        "mindeg": degs[-1],
        "maxdeg": degs[0],
        "regular": degs[0] == degs[-1],
        "edge_critical": is_4_edge_critical(G),
        "alpha": len(max(nx.find_cliques(nx.complement(G)), key=len)),
        "diameter": nx.diameter(G),
        "radius": nx.radius(G),
        "vertex_conn": nx.node_connectivity(G),
        "induced_cycles": {str(k): v for k, v in sorted(cyc_len.items())},
        "has_C5": cyc_len[5] > 0,
        "has_C7": cyc_len[7] > 0,
        "has_C9": cyc_len[9] > 0,
        "has_C4": cyc_len[4] > 0,
        "every_vertex_on_C5": in_c5 == full,
        "longest_induced_path": longest_induced_path(adj, n),
        "gamma": domination_number(adj, n),
        "gamma_c": connected_domination_number(G, adj, n),
        "num_C5": len(c5s),
        "num_dominating_C5": sum(1 for x in c5_n2 if x == 0),
        "C5_N2_sizes": sorted(c5_n2),
        "C5_N2_shapes": {"|".join(k) or "empty": v for k, v in c5_shapes.items()},
    }


def summarise(recs):
    n = recs[0]["n"]
    N = len(recs)
    c = lambda key: sum(1 for r in recs if r[key])
    print(f"\n=== n={n}: {N} graphs ===")
    print(f"  edges: {dict(sorted(Counter(r['m'] for r in recs).items()))}")
    print(f"  edge-critical (classical 4-critical): {c('edge_critical')}/{N}")
    print(
        f"  mindeg: {dict(Counter(r['mindeg'] for r in recs))}   maxdeg: {dict(sorted(Counter(r['maxdeg'] for r in recs).items()))}   regular: {c('regular')}"
    )
    print(
        f"  contains induced C5: {c('has_C5')}/{N}   C7: {c('has_C7')}   C9: {c('has_C9')}   C4: {c('has_C4')}"
    )
    print(f"  every vertex on an induced C5: {c('every_vertex_on_C5')}/{N}")
    print(
        f"  longest induced path: {dict(sorted(Counter(r['longest_induced_path'] for r in recs).items()))}"
    )
    print(
        f"  alpha: {dict(sorted(Counter(r['alpha'] for r in recs).items()))}   diameter: {dict(sorted(Counter(r['diameter'] for r in recs).items()))}   kappa: {dict(sorted(Counter(r['vertex_conn'] for r in recs).items()))}"
    )
    print(
        f"  gamma: {dict(sorted(Counter(r['gamma'] for r in recs).items()))}   gamma_c: {dict(sorted(Counter(r['gamma_c'] for r in recs).items()))}"
    )
    print(
        f"  has a dominating induced C5: {sum(1 for r in recs if r['num_dominating_C5'] > 0)}/{N}"
    )
    print(
        f"  min over C5s of |N2(C5)|: {dict(sorted(Counter(min(r['C5_N2_sizes']) if r['C5_N2_sizes'] else -1 for r in recs).items()))}"
    )
    print(
        f"  max over C5s of |N2(C5)|: {dict(sorted(Counter(max(r['C5_N2_sizes']) if r['C5_N2_sizes'] else -1 for r in recs).items()))}"
    )
    shapes = Counter()
    for r in recs:
        shapes.update(r["C5_N2_shapes"])
    print(f"  G[N2(C5)] shapes (over all induced C5s): {dict(shapes.most_common(12))}")


def main(paths):
    for p in paths:
        p = Path(p)
        lines = [l.strip() for l in p.read_text().splitlines() if l.strip()]
        if not lines:
            print(f"{p}: empty")
            continue
        recs = [profile(l) for l in lines]
        out = p.with_name(p.name.replace("crit_", "props_").replace(".g6", ".jsonl"))
        with open(out, "w") as f:
            for r in recs:
                f.write(json.dumps(r) + "\n")
        summarise(recs)


if __name__ == "__main__":
    main(sys.argv[1:])
