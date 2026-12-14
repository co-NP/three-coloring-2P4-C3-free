"""Adversarial search for counterexamples to Conjectures D/E.

Start from clean (2P4,C3)-free graphs; repeatedly add one vertex so that the graph
stays (2P4,C3)-free and clean (min degree >= 3, no dominated pair, biconnected,
no edge cutset), choosing among sampled valid extensions one that maximises
(minR, gamma), where minR = min over induced P4 P of |V - N[P]|.  Beam search.

Usage: python3 -m crit3.adversarial SEEDFILE BEAM STEPS SAMPLES RNGSEED [OBJ [DUMPFILE]]

OBJ is minR (default), gamma, residual, tauexp or xsize.  With OBJ = xsize the score is
(max |X|, tau_exp), where |X| is the number of exposed vertices, maximised over all induced
5-cycles and colourings.  With OBJ = tauexp the score is
(tau_exp, minR), where tau_exp is the largest value over all induced 5-cycles and
colourings.  If DUMPFILE is given, every clean extension evaluated is appended to
it in graph6 format (one line per evaluation, not reduced up to isomorphism).

Author: Shahid Hussain
"""

import random
import sys
from functools import reduce

import networkx as nx

from crit3.analyze import induced_cycles, masks
from crit3.c7lemmas import has_2p4, has_c3_with
from crit3.core import from_g6, to_g6
from crit3.domstruct import induced_p4s
from crit3.randomclean import gamma


def adj_to_graph(adj):
    G = nx.Graph()
    G.add_nodes_from(range(len(adj)))
    for v in range(len(adj)):
        for u in range(v):
            if adj[v] >> u & 1:
                G.add_edge(u, v)
    return G


def is_clean(adj):
    n = len(adj)
    if min(bin(a).count("1") for a in adj) < 3:
        return False
    for u in range(n):
        for v in range(n):
            if u != v and not adj[u] >> v & 1 and adj[u] & ~adj[v] == 0:
                return False
    G = adj_to_graph(adj)
    if not nx.is_biconnected(G):
        return False
    for u, v in G.edges():
        H = G.copy()
        H.remove_nodes_from([u, v])
        if not nx.is_connected(H):
            return False
    return True


def min_R(adj):
    n = len(adj)
    full = (1 << n) - 1
    cn = [adj[v] | (1 << v) for v in range(n)]
    return min(
        bin(full & ~reduce(lambda a, v: a | cn[v], p, 0)).count("1") for p in induced_p4s(adj, n)
    )


def extensions(adj, samples, rng):
    n = len(adj)
    seen = set()
    for _ in range(samples):
        order = list(range(n))
        rng.shuffle(order)
        S = []
        for u in order:
            if all(not adj[u] >> w & 1 for w in S) and rng.random() < 0.75:
                S.append(u)
        if len(S) < 3:
            continue
        key = frozenset(S)
        if key in seen:
            continue
        seen.add(key)
        a = list(adj) + [0]
        for u in S:
            a[u] |= 1 << n
            a[n] |= 1 << u
        if has_c3_with(a, n) or has_2p4(a, n):
            continue
        if not is_clean(a):
            continue
        yield a


OBJ = "minR"


def score(adj):
    if OBJ == "xsize":
        from crit3.xsize import work as xwork
        from crit3.tau_exposed import tau_exp_max

        G = adj_to_graph(adj)
        return (xwork(to_g6(G))[0], tau_exp_max(G))
    if OBJ == "tauexp":
        from crit3.tau_exposed import tau_exp_max

        return (tau_exp_max(adj_to_graph(adj)), min_R(adj))
    if OBJ == "residual":
        from crit3.residual import work as rwork

        res = rwork(to_g6(adj_to_graph(adj)))
        return (res[0] if res else -1, min_R(adj))
    r, g = min_R(adj), gamma(adj_to_graph(adj))
    return (g, r) if OBJ == "gamma" else (r, g)


FOUND = set()


LABEL = {
    "minR": "(minR,gamma)",
    "gamma": "(gamma,minR)",
    "residual": "(residual,minR)",
    "tauexp": "(tau_exp,minR)",
    "xsize": "(max_X,tau_exp)",
}


def main(seedfile, beam, steps, samples, rseed, dump=None):
    rng = random.Random(rseed)
    lab = LABEL[OBJ]
    print(
        f"params: seedfile={seedfile} beam={beam} steps={steps} samples={samples} "
        f"rngseed={rseed} obj={OBJ} python={sys.version.split()[0]}",
        flush=True,
    )
    out = open(dump, "a") if dump else None
    seeds = [masks(from_g6(l)) for l in open(seedfile) if l.strip()]
    rng.shuffle(seeds)
    pool = [(score(a), a) for a in seeds[:beam]]
    record = max(s for s, _ in pool)
    print(f"start: n={len(pool[0][1])} beam={len(pool)} best {lab}={record}", flush=True)
    for step in range(steps):
        cand = []
        for _, a in pool:
            for b in extensions(a, samples, rng):
                cand.append((score(b), b))
        if not cand:
            print("no valid clean extensions; stop")
            break
        cand.sort(key=lambda t: t[0], reverse=True)
        # keep diversity: best few plus random others
        pool = cand[: beam // 2] + rng.sample(cand, min(len(cand), beam - beam // 2))
        top = cand[0]
        n = len(top[1])
        dist = {}
        for s, _ in cand:
            dist[s] = dist.get(s, 0) + 1
        print(
            f"n={n}: {len(cand)} clean extensions, {lab} distribution {dict(sorted(dist.items()))}",
            flush=True,
        )
        for sc, b in cand:
            g6 = to_g6(adj_to_graph(b))
            if out:
                out.write(g6 + "\n")
            hit = (
                (sc[0] >= 6)
                if OBJ == "xsize"
                else (sc[0] >= 3)
                if OBJ in ("residual", "tauexp")
                else (
                    max(sc) >= 5
                    or (OBJ == "minR" and sc[0] >= 3)
                    or (OBJ == "gamma" and sc[1] >= 3)
                )
            )
            if hit:
                if g6 not in FOUND:
                    FOUND.add(g6)
                    print("   FOUND", lab, sc, g6, flush=True)
        if out:
            out.flush()
    if out:
        out.close()


if __name__ == "__main__":
    if len(sys.argv) > 6:
        OBJ = sys.argv[6]
    main(
        sys.argv[1],
        int(sys.argv[2]),
        int(sys.argv[3]),
        int(sys.argv[4]),
        int(sys.argv[5]),
        sys.argv[7] if len(sys.argv) > 7 else None,
    )
