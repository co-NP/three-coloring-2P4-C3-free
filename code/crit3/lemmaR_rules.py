"""Checks the hand case analysis for claim (P6) in the proof of Lemma 4.3.

Setting of (F-f): u - w - v is an induced path in R (u, v non-adjacent), u has a
neighbour e in E and no neighbour in O, v has a neighbour o in O and no
neighbour in E, w has no neighbour in E ∪ O, and e, o are non-adjacent.
Types: u, w in {A1, A6, B0, D}; v in {A1, D}; e in {A3, A5, B2, B4};
o in {A4, B3, B5}.  Cases violating the type-adjacency rules (Lemma 4.1 and
its A-B, B-B analogues) are excluded, and every edge inside R has an endpoint
in D.

RULES is an ordered list (name, condition, witness).  A witness is either
("C5", [5 vertices in cyclic order]) or ("2P4", [path1, path2]).  The script
verifies that every case satisfies some rule, and that for every case and
EVERY rule whose condition holds, the witness is valid in that case's graph.

Usage: python3 -m crit3.lemmaR_rules

Author: Shahid Hussain
"""

import itertools
import sys

import networkx as nx

from crit3.lemmaR_cases import TYPES, build

R_TYPES = ["A1", "A6", "B0", "D"]


def off(a, b):
    return (b - a) % 7


def allowed(t1, t2):
    """Type-adjacency rules (proved by the arc-parity argument)."""
    if "D" in (t1, t2):
        return True
    k1, i = t1[0], int(t1[1])
    k2, j = t2[0], int(t2[1])
    if k1 == "B" and k2 == "A":
        k1, k2, i, j = k2, k1, j, i
    d = off(i, j)
    if k1 == "A" and k2 == "A":
        return d in (1, 3, 4, 6)
    if k1 == "A" and k2 == "B":
        return d in (0, 2, 5)
    return d in (1, 6)


E_OF = {"A1": ["A5"], "A6": ["A3", "A5", "B4"], "B0": ["A5"], "D": ["A3", "A5", "B2", "B4"]}
O_OF = {"A1": ["A4", "B3"], "D": ["A4", "B3", "B5"]}


def cases():
    for tu, tw in itertools.product(R_TYPES, repeat=2):
        for tv in ("A1", "D"):
            if "D" not in (tu, tw) or "D" not in (tw, tv):
                continue  # every edge of G[R] has an endpoint in D
            if not (allowed(tu, tw) and allowed(tw, tv)):
                continue
            for te in E_OF[tu]:
                for to in O_OF[tv]:
                    yield {"u": tu, "w": tw, "v": tv, "e": te, "o": to}


def in_set(t, *names):
    return t in names


def _x(t):
    """The vertex of {w, v} adjacent to c1 (type A1 or B0), if any."""
    return "w" if t["w"] in ("A1", "B0") else ("v" if t["v"] == "A1" else None)


def _y(t):
    return "v" if _x(t) == "w" else "w"


def _xy_rule(run):
    """Witness {c0 c1 x y, run}; x, y resolved per case in valid()."""
    return ("2P4X", [["c0", "c1", "X", "Y"], run])


# Decision tree of the paper, by the type of e.  Every rule's witness is checked
# in every case whose condition holds (not only the first matching rule).
RULES = [
    # e in A3 ∪ A5 and one of w, v is adjacent to c1
    (
        "(1) e=A3, x in {w,v} adjacent to c1",
        lambda t: t["e"] == "A3" and _x(t) is not None,
        _xy_rule(["c5", "c4", "c3", "e"]),
    ),
    (
        "(2) e=A5, x in {w,v} adjacent to c1",
        lambda t: t["e"] == "A5" and _x(t) is not None,
        _xy_rule(["c3", "c4", "c5", "e"]),
    ),
    # w adjacent to c6 and e adjacent to c5
    (
        "(3) e in A5∪B4, w in A6∪B0",
        lambda t: t["e"] in ("A5", "B4") and t["w"] in ("A6", "B0"),
        ("C5", ["u", "w", "c6", "c5", "e"]),
    ),
    # the path o v w u avoids c0..c3
    (
        "(4) u,w,v in D∪A6, o in A4∪B5",
        lambda t: all(t[x] in ("D", "A6") for x in "uwv") and t["o"] in ("A4", "B5"),
        ("2P4", [["o", "v", "w", "u"], ["c0", "c1", "c2", "c3"]]),
    ),
    # o = B3
    (
        "(5) u,w,v in D, o=B3",
        lambda t: all(t[x] == "D" for x in "uwv") and t["o"] == "B3",
        ("2P4", [["o", "v", "w", "u"], ["c5", "c6", "c0", "c1"]]),
    ),
    (
        "(6) e in A5∪B4, o=B3, w,v in D∪A1",
        lambda t: t["e"] in ("A5", "B4")
        and t["o"] == "B3"
        and t["w"] in ("D", "A1")
        and t["v"] in ("D", "A1"),
        ("2P4", [["c0", "c6", "c5", "e"], ["c2", "o", "v", "w"]]),
    ),
    (
        "(7) e=A3, o=B3, u=A6, w,v in D",
        lambda t: t["e"] == "A3"
        and t["o"] == "B3"
        and t["u"] == "A6"
        and t["w"] == "D"
        and t["v"] == "D",
        ("2P4", [["c1", "c2", "o", "v"], ["c5", "c6", "u", "e"]]),
    ),
    (
        "(8) e=A3, o=B3, w=A6",
        lambda t: t["e"] == "A3" and t["o"] == "B3" and t["w"] == "A6",
        ("2P4", [["c1", "c0", "c6", "w"], ["e", "c3", "c4", "o"]]),
    ),
    # u adjacent to c1
    (
        "(9) e=A5, u in A1∪B0, v in D",
        lambda t: t["e"] == "A5" and t["u"] in ("A1", "B0") and t["v"] == "D",
        ("2P4", [["c0", "c1", "u", "e"], ["c3", "c4", "o", "v"]]),
    ),
    # e = B4, remaining
    (
        "(10) e=B4, w=A1, o=A4",
        lambda t: t["e"] == "B4" and t["w"] == "A1" and t["o"] == "A4",
        ("2P4", [["c2", "c1", "w", "u"], ["c6", "c5", "c4", "o"]]),
    ),
    (
        "(11) e=B4, w=A1, o=B5",
        lambda t: t["e"] == "B4" and t["w"] == "A1" and t["o"] == "B5",
        ("2P4", [["c2", "c3", "e", "u"], ["c0", "c6", "o", "v"]]),
    ),
    (
        "(12) e=B4, v=A1, o=A4, u=A6",
        lambda t: t["e"] == "B4"
        and t["v"] == "A1"
        and t["o"] == "A4"
        and t["u"] == "A6"
        and t["w"] == "D",
        ("2P4", [["c0", "c6", "u", "w"], ["c2", "c3", "c4", "o"]]),
    ),
    (
        "(13) e=B4, v=A1, o=A4, u=D",
        lambda t: t["e"] == "B4"
        and t["v"] == "A1"
        and t["o"] == "A4"
        and t["u"] == "D"
        and t["w"] == "D",
        ("2P4", [["c4", "c3", "e", "u"], ["c6", "c0", "c1", "v"]]),
    ),
    # e = B2 (then u in D)
    (
        "(14) e=B2, w in D",
        lambda t: t["e"] == "B2" and t["w"] == "D",
        ("2P4", [["e", "u", "w", "v"], ["c4", "c5", "c6", "c0"]]),
    ),
    (
        "(15) e=B2, w not in D",
        lambda t: t["e"] == "B2" and t["w"] != "D",
        ("2P4", [["c0", "c1", "e", "u"], ["c5", "c4", "o", "v"]]),
    ),
]


def is_induced_path(G, p):
    H = G.subgraph(p)
    return H.number_of_edges() == 3 and all(G.has_edge(p[i], p[i + 1]) for i in range(3))


def valid(G, wit, t=None):
    kind, data = wit
    if kind == "2P4X":
        x, y = _x(t), _y(t)
        data = [[{"X": x, "Y": y}.get(z, z) for z in path] for path in data]
        kind = "2P4"
    if kind == "C5":
        return all(G.has_edge(data[i], data[(i + 1) % 5]) for i in range(5)) and len(set(data)) == 5
    p, q = data
    if len(set(p) | set(q)) != 8:
        return False
    if not (is_induced_path(G, p) and is_induced_path(G, q)):
        return False
    return not any(G.has_edge(a, b) for a in p for b in q)


def main():
    allc = list(cases())
    ok = True
    used = {name: 0 for name, _, _ in RULES}
    for t in allc:
        G = build(t, [("u", "w"), ("w", "v"), ("u", "e"), ("v", "o")])
        first = None
        for name, cond, wit in RULES:
            if cond(t):
                if not valid(G, wit, t):
                    ok = False
                    print("INVALID witness", name, "for", t)
                if first is None:
                    first = name
        if first is None:
            ok = False
            print("UNCOVERED", t)
        else:
            used[first] += 1
    print(f"type-consistent cases: {len(allc)}")
    for name, k in used.items():
        print(f"  {name}: first rule for {k} cases")
    print("ALL CASES COVERED, ALL WITNESSES VALID" if ok else "FAILURE")
    return ok


if __name__ == "__main__":
    sys.exit(0 if main() else 1)
