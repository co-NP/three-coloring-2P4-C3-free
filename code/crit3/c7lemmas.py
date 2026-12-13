"""Exhaustive finite checks for the C7 case of Theorem 1.1.

Setting: G is (2P4, C3, C5)-free and C = c0 c1 ... c6 is an induced C7 (vertices
0..6).  A vertex x outside C is classified by S(x) = N(x) ∩ C.

Lemma 4.2  (check_all_A_nonempty):
    It is impossible that every class A_j = {x : S(x) = {c_j}} is non-empty.
    Finite form: for a_j with S(a_j) = {c_j} (j = 0..6) and ANY set of edges among
    a_0..a_6, the graph C ∪ {a_0..a_6} contains C3, C5 or 2P4.

Lemma 4.3   (check_rule_R):
    If A_2 = ∅ then G - N(c0) is bipartite.
    Finite form: there is no (2P4,C3,C5)-free graph H = C ∪ Z where Z is an induced
    cycle of length 7 or 9 with Z ∩ N[c0] = ∅, no vertex of H has S = {c2}, and the
    only edges are: edges of C, edges of Z, and edges between Z \\ C and C given
    by each vertex's S.  (Z is induced, so it has no chords.)
    We search over all cyclic sequences z_0..z_{L-1}; each z_k is either a cycle
    vertex c_j (j in 2..5; c0 is isolated in G - N(c0), and c1, c6 are deleted)
    or a new vertex with an arbitrary S ⊆ {c1..c6} \\ ... (any subset avoiding c0
    and not equal to {c2}).  Partial configurations are induced subgraphs of the
    final H, so we prune as soon as one contains C3, C5 or 2P4.

Both functions return the list of counterexamples found (expected: empty).

Author: Shahid Hussain
"""

from __future__ import annotations

import sys
from itertools import combinations

CYC = 7


def bit(i):
    return 1 << i


def base_cycle():
    adj = [0] * CYC
    for i in range(CYC):
        j = (i + 1) % CYC
        adj[i] |= bit(j)
        adj[j] |= bit(i)
    return adj


def has_c3_with(adj, v):
    nb = adj[v]
    s = nb
    while s:
        u = (s & -s).bit_length() - 1
        if adj[u] & nb:
            return True
        s &= s - 1
    return False


def has_c5_with(adj, v):
    """Any 5-cycle through v (graph assumed triangle-free => induced)."""
    nb = adj[v]
    ns = [u for u in range(len(adj)) if nb >> u & 1]
    for a, b in combinations(ns, 2):
        X = adj[a] & ~bit(v)
        while X:
            x = (X & -X).bit_length() - 1
            if adj[x] & adj[b] & ~bit(v) & ~bit(a):
                return True
            X &= X - 1
    return False


def induced_p4s(adj):
    """All induced P4 vertex sets with closed neighbourhoods (triangle-free graph)."""
    n = len(adj)
    out = []
    for b in range(n):
        for c in range(b + 1, n):
            if not adj[b] >> c & 1:
                continue
            A = adj[b] & ~bit(c)
            D = adj[c] & ~bit(b)
            a_s = A
            while a_s:
                a = (a_s & -a_s).bit_length() - 1
                DD = D & ~adj[a] & ~bit(a)
                while DD:
                    d = (DD & -DD).bit_length() - 1
                    s = bit(a) | bit(b) | bit(c) | bit(d)
                    out.append((s, s | adj[a] | adj[b] | adj[c] | adj[d]))
                    DD &= DD - 1
                a_s &= a_s - 1
    return out


def has_2p4(adj, v=None):
    p4 = induced_p4s(adj)
    for s1, n1 in p4:
        if v is not None and not s1 >> v & 1:
            continue
        for s2, _ in p4:
            if not s2 & n1:
                return True
    return False


def bad_with(adj, v):
    return has_c3_with(adj, v) or has_c5_with(adj, v) or has_2p4(adj, v)


def bad_any(adj):
    return any(has_c3_with(adj, v) or has_c5_with(adj, v) for v in range(len(adj))) or has_2p4(adj)


def check_all_A_nonempty():
    """Add a_0..a_6 one at a time (a_j ~ c_j), each with any edges to earlier a's."""
    found = []
    nodes = 0

    def rec(adj, j):
        nonlocal nodes
        nodes += 1
        if j == CYC:
            found.append(list(adj))
            return
        new = len(adj)
        prev = list(range(CYC, new))
        for r in range(len(prev) + 1):
            for T in combinations(prev, r):
                a = list(adj) + [bit(j) | sum(bit(t) for t in T)]
                a[j] |= bit(new)
                for t in T:
                    a[t] |= bit(new)
                if not bad_with(a, new):
                    rec(a, j + 1)

    rec(base_cycle(), 0)
    return found, nodes


def allowed_types(allow_A2=False):
    """S ⊆ C for a new Z-vertex: avoid c0, not exactly {c2}; plus (pruned later)
    must not create C3/C5/2P4 with C alone."""
    types = []
    for r in range(0, CYC):
        for S in combinations(range(1, CYC), r):
            if S == (2,) and not allow_A2:
                continue
            a = base_cycle() + [sum(bit(s) for s in S)]
            for s in S:
                a[s] |= bit(CYC)
            if not bad_with(a, CYC):
                types.append(S)
    return types


def check_rule_R(lengths=(7, 9), allow_A2=False):
    types = allowed_types(allow_A2)
    cyc_choices = [2, 3, 4, 5]
    found = []
    nodes = 0

    def adjacent(adj, u, v):
        return adj[u] >> v & 1

    def rec(adj, seq, L):
        """seq: list of vertex ids forming the Z-path so far (ids < 7 are cycle vertices)."""
        nonlocal nodes
        nodes += 1
        k = len(seq)
        if k == L:
            # close the cycle: seq[-1] ~ seq[0]
            u, v = seq[-1], seq[0]
            a = list(adj)
            if not adjacent(a, u, v):
                if u < CYC or v < CYC:
                    # adjacency to a cycle vertex is fixed by the type S;
                    # the closing edge cannot be added afterwards
                    return
                a[u] |= bit(v)
                a[v] |= bit(u)
            if bad_any(a):
                return
            found.append((a, list(seq)))
            return
        last = seq[-1] if seq else None
        # option 1: next Z-vertex is a cycle vertex c_j
        for j in cyc_choices:
            if j in seq:
                continue
            if last is not None and not adjacent(adj, last, j):
                continue
            # j must be non-adjacent to all earlier Z-vertices except last
            # (and except seq[0] if this is the final position)
            ok = True
            for t, z in enumerate(seq[:-1]):
                if adjacent(adj, z, j) and not (t == 0 and k == L - 1):
                    ok = False
                    break
            if not ok:
                continue
            if k == L - 1 and not adjacent(adj, seq[0], j):
                continue  # closing edge to a cycle vertex must come from C or from a type
            rec(adj, seq + [j], L)
        # option 2: next Z-vertex is a new vertex with type S
        new = len(adj)
        for S in types:
            Sm = sum(bit(s) for s in S)
            # inducedness w.r.t. cycle vertices already on Z:
            # new vertex may be adjacent to a Z cycle-vertex only if consecutive
            ok = True
            for t, z in enumerate(seq):
                if z < CYC and Sm >> z & 1:
                    if not (z == last or (t == 0 and k == L - 1)):
                        ok = False
                        break
            if not ok:
                continue
            if last is not None and last < CYC and not Sm >> last & 1:
                continue  # must be adjacent to the previous Z-vertex
            if k == L - 1 and seq[0] < CYC and not Sm >> seq[0] & 1:
                continue  # must close the cycle
            a = list(adj) + [Sm]
            for s in S:
                a[s] |= bit(new)
            if last is not None and last >= CYC:
                a[last] |= bit(new)
                a[new] |= bit(last)
            if bad_with(a, new):
                continue
            rec(a, seq + [new], L)

    for L in lengths:
        rec(base_cycle(), [], L)
    return found, nodes, types


if __name__ == "__main__":
    which = sys.argv[1] if len(sys.argv) > 1 else "both"
    if which in ("Rprime", "both"):
        f, nodes = check_all_A_nonempty()
        print(f"Lemma 4.2: search nodes {nodes}, configurations with all A_j nonempty: {len(f)}")
    if which in ("R", "both"):
        f, nodes, types = check_rule_R()
        print(f"Lemma 4.3: {len(types)} admissible types S for Z-vertices: {types}")
        print(f"Lemma 4.3: search nodes {nodes}, counterexamples: {len(f)}")
        for a, seq in f[:3]:
            print("   example Z sequence", seq, "adj", a)
        f2, nodes2, _ = check_rule_R(allow_A2=True)
        print(
            f"Positive control (A_2 allowed): search nodes {nodes2}, counterexamples: {len(f2)} (must be > 0)"
        )
