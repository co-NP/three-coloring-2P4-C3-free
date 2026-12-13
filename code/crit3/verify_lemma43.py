"""Independent verification of Lemma 4.1 and claim (P6) of Lemma 4.3.

Written separately from crit3/lemmaR_rules.py; shares no code with it.  Uses networkx graphs
and VF2/explicit edge checks only.

Part 1 (Lemma 4.1): for every ordered pair of types among A0..A6, B0..B6 and every choice of
  adjacency between two vertices x, y outside a 7-cycle C, the graph C + x + y has an odd cycle
  of length 3 or 5 exactly when the lemma forbids the pair (for adjacent x, y).
Part 2 (P6): enumerate every combination of types (u, w, v, e, o) allowed by the text:
  u, w in {A1, A6, B0, D}; v in {A1, D}; e an E-type neighbour allowed for u; o an O-type
  neighbour allowed for v; edges uw, wv must be allowed by Lemma 4.1; at least one of u, w and
  one of w, v is of type D (O2).  For each combination, apply the decision procedure of the
  paragraph "The rows cover all cases" literally, take the row it selects, build the graph
  C + {u, w, v, e, o} with exactly the edges determined by the types plus uw, wv, ue, vo, and
  check the row's contradiction: a triangle / a closed walk of length 5 / two induced P4s on
  disjoint vertex sets with NO edge between them (every one of the 16 cross pairs checked).
Part 3: the lists in claims (O1), (O2) and (P1), recomputed from Lemma 4.1.
Writes a certificate listing every combination, the selected row and the checked witness.

Usage: python3 -m crit3.verify_lemma43 CERTIFICATE_PATH

Author: Shahid Hussain
"""

import itertools
import sys

import networkx as nx

C7 = [f"c{i}" for i in range(7)]
NB = {}
for i in range(7):
    NB[f"A{i}"] = [i]
    NB[f"B{i}"] = [(i - 1) % 7, (i + 1) % 7]
NB["D"] = []


def base():
    G = nx.cycle_graph(7)
    return nx.relabel_nodes(G, {i: f"c{i}" for i in range(7)})


def add(G, name, t):
    G.add_node(name)
    for i in NB[t]:
        G.add_edge(name, f"c{i}")


def has_short_odd_cycle(G):
    """Odd cycle of length 3 or 5 (as closed walks through distinct vertices)."""
    for cyc in nx.simple_cycles(G.to_directed()):
        if len(cyc) in (3, 5):
            return True
    return False


def lemma41_allows(t1, t2):
    k1, i = t1[0], int(t1[1])
    k2, j = t2[0], int(t2[1])
    d = (j - i) % 7
    if k1 == "A" and k2 == "A":
        return d in (1, 3, 4, 6)
    if k1 == "A" and k2 == "B":
        return d in (0, 2, 5)
    if k1 == "B" and k2 == "A":
        return ((i - j) % 7) in (0, 2, 5)
    return d in (1, 6)


def part1():
    types = [f"A{i}" for i in range(7)] + [f"B{i}" for i in range(7)]
    bad = []
    for t1, t2 in itertools.product(types, repeat=2):
        G = base()
        add(G, "x", t1)
        add(G, "y", t2)
        G.add_edge("x", "y")
        short = has_short_odd_cycle(G)
        if short == lemma41_allows(t1, t2):
            bad.append((t1, t2, short))
    return len(types) ** 2, bad


def allowed(t1, t2):
    if "D" in (t1, t2):
        return True
    return lemma41_allows(t1, t2)


E_OF = {"A1": ["A5"], "A6": ["A3", "A5", "B4"], "B0": ["A5"], "D": ["A3", "A5", "B2", "B4"]}
O_OF = {"A1": ["A4", "B3"], "D": ["A4", "B3", "B5"]}


def combos():
    for tu, tw in itertools.product(["A1", "A6", "B0", "D"], repeat=2):
        for tv in ("A1", "D"):
            if "D" not in (tu, tw) or "D" not in (tw, tv):
                continue
            if not (allowed(tu, tw) and allowed(tw, tv)):
                continue
            for te in E_OF[tu]:
                for to in O_OF[tv]:
                    yield dict(u=tu, w=tw, v=tv, e=te, o=to)


def choose_row(t):
    """The decision procedure of the paragraph 'The rows cover all cases', verbatim."""
    e, o, u, w, v = t["e"], t["o"], t["u"], t["w"], t["v"]
    if e == "A3":
        assert u in ("A6", "D")
        if w in ("A1", "B0") or v == "A1":
            return 1
        assert v == "D" and w in ("A6", "D")
        if o in ("A4", "B5"):
            return 4
        if u == "D" and w == "D":
            return 5
        if u == "A6":
            return 7
        if w == "A6":
            return 8
        raise AssertionError("e=A3 uncovered")
    if e == "A5":
        if w in ("A6", "B0"):
            return 3
        if w == "A1" or v == "A1":
            return 2
        assert w == "D" and v == "D"
        if u in ("A1", "B0"):
            return 9
        return 4 if o in ("A4", "B5") else 6
    if e == "B4":
        assert u in ("A6", "D")
        if w in ("A6", "B0"):
            return 3
        if o == "B3":
            return 6
        assert o in ("A4", "B5")
        if w == "A1":
            return 10 if o == "A4" else 11
        if v == "A1":
            assert o == "A4" and w == "D"
            return 12 if u == "A6" else 13
        assert w == "D" and v == "D"
        return 4
    if e == "B2":
        assert u == "D"
        if w == "D":
            return 14
        assert v == "D"
        return 15
    raise AssertionError("unknown e")


def witness(row, t):
    """The contradiction listed in Table 2 of the paper (the table of (P6) cases) for this row ('x' = the vertex of {w,v} adjacent
    to c1, 'y' = the other)."""
    x = "w" if t["w"] in ("A1", "B0") else "v"
    y = "v" if x == "w" else "w"
    W = {
        1: ("P", ["c0", "c1", x, y], ["c5", "c4", "c3", "e"]),
        2: ("P", ["c0", "c1", x, y], ["c3", "c4", "c5", "e"]),
        3: ("W", ["u", "w", "c6", "c5", "e"]),
        4: ("P", ["o", "v", "w", "u"], ["c0", "c1", "c2", "c3"]),
        5: ("P", ["o", "v", "w", "u"], ["c5", "c6", "c0", "c1"]),
        6: ("P", ["c0", "c6", "c5", "e"], ["c2", "o", "v", "w"]),
        7: ("P", ["c1", "c2", "o", "v"], ["c5", "c6", "u", "e"]),
        8: ("P", ["c1", "c0", "c6", "w"], ["e", "c3", "c4", "o"]),
        9: ("P", ["c0", "c1", "u", "e"], ["c3", "c4", "o", "v"]),
        10: ("P", ["c2", "c1", "w", "u"], ["c6", "c5", "c4", "o"]),
        11: ("P", ["c2", "c3", "e", "u"], ["c0", "c6", "o", "v"]),
        12: ("P", ["c0", "c6", "u", "w"], ["c2", "c3", "c4", "o"]),
        13: ("P", ["c4", "c3", "e", "u"], ["c6", "c0", "c1", "v"]),
        14: ("P", ["e", "u", "w", "v"], ["c4", "c5", "c6", "c0"]),
        15: ("P", ["c0", "c1", "e", "u"], ["c5", "c4", "o", "v"]),
    }
    return W[row]


def build(t):
    G = base()
    for name in ("u", "w", "v", "e", "o"):
        add(G, name, t[name])
    G.add_edges_from([("u", "w"), ("w", "v"), ("u", "e"), ("v", "o")])
    return G


def check(G, wit):
    if wit[0] == "W":
        cyc = wit[1]
        ok = len(set(cyc)) == 5 and all(G.has_edge(cyc[k], cyc[(k + 1) % 5]) for k in range(5))
        return ok, "closed walk of length 5 " + " ".join(cyc)
    _, p, q = wit
    if len(set(p) | set(q)) != 8:
        return False, "paths not disjoint"
    for path in (p, q):
        need = {frozenset((path[k], path[k + 1])) for k in range(3)}
        for a, b in itertools.combinations(path, 2):
            if (frozenset((a, b)) in need) != G.has_edge(a, b):
                return False, f"path {path} not induced at {a}{b}"
    cross = [(a, b) for a in p for b in q if G.has_edge(a, b)]
    if cross:
        return False, f"cross edges {cross}"
    return True, "2P4 " + "-".join(p) + " | " + "-".join(q) + " (16 cross pairs non-adjacent)"


def part3():
    """(O1), (O2), (P1) of Lemma 4.3 against Lemma 4.1 (A2 empty)."""
    E_types, O_types, R_types = ["A3", "A5", "B2", "B4"], ["A4", "B3", "B5"], ["A1", "A6", "B0"]
    lines, ok = [], True
    for r in R_types:
        eN = [t for t in E_types if lemma41_allows(r, t)]
        oN = [t for t in O_types if lemma41_allows(r, t)]
        cyc = [i for i in NB[r] if i in (2, 3, 4, 5)]
        good = eN == E_OF[r] and oN == O_OF.get(r, []) and not cyc
        ok &= good
        lines.append(
            f"(O1) {r}: E-neighbour types {eN}, O-neighbour types {oN}, neighbours among c2..c5 {cyc}: "
            + ("as stated" if good else "MISMATCH")
        )
    pairs = [
        (a, b)
        for a, b in itertools.combinations_with_replacement(R_types, 2)
        if lemma41_allows(a, b)
    ]
    ok &= not pairs
    lines.append(f"(O2) adjacent type pairs within A1, A6, B0: {pairs or 'none'}")
    for name, S, cyc in (("E", E_types, [2, 4]), ("O", O_types, [3, 5])):
        adj = [
            (a, b) for a, b in itertools.combinations_with_replacement(S, 2) if lemma41_allows(a, b)
        ]
        nbr = [t for t in S if any(i in NB[t] for i in cyc)]
        ok &= not adj and not nbr
        lines.append(
            f"(P1) {name}: adjacent type pairs {adj or 'none'}; types adjacent to its cycle vertices {nbr or 'none'}"
        )
    lines.append("Part 3 ((O1), (O2), (P1)): " + ("PASS" if ok else "FAIL"))
    return ok, lines


def main(cert_path):
    n1, bad1 = part1()
    lines = [f"Part 1 (Lemma 4.1): {n1} ordered type pairs checked; mismatches: {len(bad1)}"]
    allc = list(combos())
    fails = 0
    rows_used = {}
    for t in allc:
        row = choose_row(t)
        rows_used[row] = rows_used.get(row, 0) + 1
        ok, msg = check(build(t), witness(row, t))
        fails += not ok
        lines.append(
            f"u={t['u']:3s} w={t['w']:3s} v={t['v']:3s} e={t['e']:3s} o={t['o']:3s} -> row {row:2d}: "
            + ("OK  " if ok else "FAIL")
            + " "
            + msg
        )
    lines.insert(
        1,
        f"Part 2 (claim P6): {len(allc)} type combinations; witness failures: {fails}; "
        f"rows used: {dict(sorted(rows_used.items()))}",
    )
    ok3, lines3 = part3()
    lines += lines3
    open(cert_path, "w").write("\n".join(lines) + "\n")
    print("\n".join(lines[:2] + lines3[-1:]))
    return not bad1 and fails == 0 and len(rows_used) == 15 and ok3


if __name__ == "__main__":
    sys.exit(0 if main(sys.argv[1]) else 1)
