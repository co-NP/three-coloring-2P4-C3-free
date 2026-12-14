"""Search for index-uniform rules (Section 7.3 and Appendix A of the paper).

Starts from the classes p (B1), q (B2), r (N2) with p_j ~ q_l (j != l) and r_j ~ p_j, q_j, adds one class at
a time with every type and every relation ('none', 'same', 'diff', 'all'; only 'none'/'same' towards r),
and keeps a rule if the graph with K = 5 indices is triangle-free and 2P4-free and the r_j stay exposed and
pairwise at distance >= 3.  Prints the clean rules and the number of survivors after one and two extra
classes; writes the survivors to level5_1.pkl and level5_2.pkl in the current directory.

Usage: python3 -m crit3.grow_designs

Author: Shahid Hussain
"""
import itertools, sys, pickle
from crit3.uniform_designs import *
from collections import Counter
types = ['A0','A1','A2','A3','A4','B0','B1','B2','B3','B4','N2']
R = ['none','same','diff','all']
K = 5
base_classes = {'p':'B1','q':'B2','r':'N2'}
base_rules = {('p','q'): 'diff', ('p','r'): 'same', ('q','r'): 'same'}

def ok(classes, rules):
    G = build(K, classes, rules)
    if triangle(G) or not exposed_far(G, K, classes) or has_2p4(G):
        return None
    return clean_report(G)

def extend(classes, rules, name):
    prev = [c for c in classes]
    for T in types:
        for opts in itertools.product(*[(['none','same'] if c == 'r' else R) for c in prev], ['none','diff']):
            if T in ('B0','B3','B4') and opts[prev.index('r')] != 'none':
                continue
            cl = dict(classes); cl[name] = T
            ru = dict(rules)
            for c, o in zip(prev, opts[:-1]):
                if o != 'none': ru[(c, name)] = o
            if opts[-1] != 'none': ru[(name, name)] = opts[-1]
            res = ok(cl, ru)
            if res is not None:
                yield cl, ru, res

level = [(base_classes, base_rules)]
for depth, name in enumerate(['t', 'u']):
    nxt = []; st = Counter()
    for cl, ru in level:
        for cl2, ru2, res in extend(cl, ru, name):
            st[res] += 1
            if res == 'clean':
                print('CLEAN', cl2, ru2, flush=True)
            nxt.append((cl2, ru2))
    print('depth', depth + 1, 'survivors', len(nxt), dict(st), flush=True)
    pickle.dump(nxt, open(f'level5_{depth+1}.pkl', 'wb'))
    level = nxt
