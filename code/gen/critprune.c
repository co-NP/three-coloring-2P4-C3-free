/*
 * critprune.c: PRUNE hook for nauty's geng.
 *
 * Author: Shahid Hussain
 *
 * Purpose: exhaustively generate all 4-VERTEX-CRITICAL (2P4, C3)-free graphs
 * on exactly maxn vertices, i.e. graphs G with chi(G) = 4 such that every
 * proper induced subgraph is 3-colourable.
 *
 * Run geng with -t (triangle-free), -c (connected) and -d3 (min degree >= 3);
 * all three are necessary conditions for 4-vertex-criticality.
 *
 * Correctness of the pruning: geng builds G by adding vertices 0,1,...,n-1,
 * and every intermediate graph is an induced subgraph of the final one.
 * If the final graph is 4-vertex-critical and (2P4,C3)-free, then every
 * proper intermediate graph is (2P4,C3)-free and 3-colourable.  So we may
 * reject any intermediate graph that contains an induced 2P4 or is not
 * 3-colourable.  At n == maxn we keep G iff G is not 3-colourable but G - v
 * is 3-colourable for every v.
 *
 * Variants (compile-time):
 *   -DNO2P4FILTER : drop the 2P4 test (used only for validation runs).
 *   -DCOLOURABLE  : instead output every 3-colourable (2P4,C3)-free graph
 *                   (used for validation / counting the class itself).
 */
#include "gtools.h"

typedef unsigned int mask_t; /* MAXN <= 32 */

static mask_t adj[MAXN];

static void load(graph *g, int n) {
    int i, j;
    for (i = 0; i < n; ++i) {
        mask_t a = 0;
        set *gi = GRAPHROW(g, i, 1);
        for (j = 0; j < n; ++j)
            if (ISELEMENT(gi, j)) a |= (mask_t)1 << j;
        adj[i] = a;
    }
}

/* 3-colourability of G[rem] by DSATUR-style backtracking */
static int col_rec(mask_t rem, mask_t C0, mask_t C1, mask_t C2) {
    mask_t r, opts = 0;
    int best = -1, bk = 4;
    if (!rem) return 1;
    for (r = rem; r; r &= r - 1) {
        int v = __builtin_ctz(r);
        mask_t o = 0;
        int k;
        if (!(adj[v] & C0)) o |= 1;
        if (!(adj[v] & C1)) o |= 2;
        if (!(adj[v] & C2)) o |= 4;
        k = __builtin_popcount(o);
        if (k < bk) {
            bk = k;
            best = v;
            opts = o;
            if (k == 0) return 0;
        }
    }
    /* colour symmetry: empty classes are interchangeable */
    if (!C0)
        opts &= 1;
    else if (!C1)
        opts &= 3;
    rem &= ~((mask_t)1 << best);
    if ((opts & 1) && col_rec(rem, C0 | ((mask_t)1 << best), C1, C2)) return 1;
    if ((opts & 2) && col_rec(rem, C0, C1 | ((mask_t)1 << best), C2)) return 1;
    if ((opts & 4) && col_rec(rem, C0, C1, C2 | ((mask_t)1 << best))) return 1;
    return 0;
}

static int col3(mask_t S) { return col_rec(S, 0, 0, 0); }

/* induced 2P4 containing vertex v */
#define MAXP4 20000
static mask_t p4set[MAXP4], p4nb[MAXP4];

/* Assumes G is triangle-free (geng -t).  Returns 1 iff G has an induced
 * 2P4 that uses vertex v.  Only called on the newest vertex, since smaller
 * graphs already passed. */
static int has_2p4_with(int n, int v) {
    int b, c, k = 0, i, j;
    for (b = 0; b < n; ++b) {
        mask_t nb = adj[b] & ~(((mask_t)2 << b) - 1); /* c > b */
        for (; nb; nb &= nb - 1) {
            mask_t A, D;
            c = __builtin_ctz(nb);
            /* triangle-free: N(b) and N(c) are disjoint */
            A = adj[b] & ~((mask_t)1 << c);
            D = adj[c] & ~((mask_t)1 << b);
            for (; A; A &= A - 1) {
                int a = __builtin_ctz(A);
                mask_t DD = D & ~adj[a];
                for (; DD; DD &= DD - 1) {
                    int d = __builtin_ctz(DD);
                    mask_t s =
                        ((mask_t)1 << a) | ((mask_t)1 << b) | ((mask_t)1 << c) | ((mask_t)1 << d);
                    if (k >= MAXP4) {
                        fprintf(stderr, "MAXP4 exceeded\n");
                        exit(1);
                    }
                    p4set[k] = s;
                    p4nb[k] = s | adj[a] | adj[b] | adj[c] | adj[d];
                    ++k;
                }
            }
        }
    }
    for (i = 0; i < k; ++i) {
        if (!(p4set[i] >> v & 1)) continue;
        for (j = 0; j < k; ++j)
            if (!(p4set[j] & p4nb[i])) return 1;
    }
    return 0;
}

/* triangle-free: any 5-cycle is induced.  Is there a C5 through v? */
static int has_c5_with(int v) {
    mask_t N = adj[v], A, B;
    int a, b;
    for (A = N; A; A &= A - 1) {
        a = __builtin_ctz(A);
        for (B = N & (A - 1); B; B &= B - 1) { /* b < a, both neighbours of v */
            b = __builtin_ctz(B);
            /* need x ~ a, y ~ b, x ~ y, x,y != v */
            mask_t X = adj[a] & ~((mask_t)1 << v), Y;
            for (; X; X &= X - 1) {
                int x = __builtin_ctz(X);
                Y = adj[x] & adj[b] & ~((mask_t)1 << v);
                if (Y) return 1;
            }
        }
    }
    return 0;
}

int critprune(graph *g, int n, int maxn) {
    mask_t all = (n == 32) ? ~(mask_t)0 : (((mask_t)1 << n) - 1);
    int v;
    load(g, n);
#ifndef NO2P4FILTER
    if (n >= 8 && has_2p4_with(n, n - 1)) return 1;
#endif
#ifdef NOC5
    if (n >= 5 && has_c5_with(n - 1)) return 1;
#endif
#ifdef CLASSALL
    return 0; /* every (2P4,C3)-free graph, no colourability pruning */
#endif
#ifdef CLEAN
    /* No colourability pruning.  Final level: keep graphs with no dominated
       pair (u,w non-adjacent, N(u) ⊆ N(w)).  Biconnectivity and min degree are
       imposed by geng -C -d3; edge cutsets are filtered later in Python. */
    if (n < maxn) return 0;
    {
        int u2, w2;
        for (u2 = 0; u2 < n; ++u2)
            for (w2 = 0; w2 < n; ++w2)
                if (u2 != w2 && !(adj[u2] >> w2 & 1) && (adj[u2] & ~adj[w2]) == 0) return 1;
#ifdef GAMMA5
        /* also reject graphs with a cutset formed by two adjacent vertices,
           and keep only graphs with domination number >= 5 */
        {
            mask_t all2 = (n == 32) ? ~(mask_t)0 : (((mask_t)1 << n) - 1);
            int a1, a2, a3, a4;
            for (a1 = 0; a1 < n; ++a1) {
                mask_t nb = adj[a1] & ~(((mask_t)2 << a1) - 1);
                for (; nb; nb &= nb - 1) {
                    int b1 = __builtin_ctz(nb);
                    mask_t rest = all2 & ~((mask_t)1 << a1) & ~((mask_t)1 << b1);
                    mask_t seen = (mask_t)1 << __builtin_ctz(rest), fr = seen;
                    while (fr) {
                        mask_t nx = 0, f;
                        for (f = fr; f; f &= f - 1) nx |= adj[__builtin_ctz(f)];
                        nx &= rest & ~seen;
                        seen |= nx;
                        fr = nx;
                    }
                    if (seen != rest) return 1; /* edge cutset */
                }
            }
            mask_t cn[32];
            for (a1 = 0; a1 < n; ++a1) cn[a1] = adj[a1] | ((mask_t)1 << a1);
            for (a1 = 0; a1 < n; ++a1)
                for (a2 = a1; a2 < n; ++a2)
                    for (a3 = a2; a3 < n; ++a3)
                        for (a4 = a3; a4 < n; ++a4)
                            if ((cn[a1] | cn[a2] | cn[a3] | cn[a4]) == all2)
                                return 1; /* gamma <= 4 */
        }
#endif
        return 0;
    }
#endif
#ifdef CANDIDATE
    /* final level only: keep non-bipartite graphs with no dominated pair
       (u,v non-adjacent, N(u) subset of N(v)) -- necessary for criticality */
    if (!col3(all)) return 1;
    if (n < maxn) return 0;
    {
        int u, w;
        mask_t col = 1, frontier = 1, side = 1; /* BFS 2-colouring from 0 */
        while (frontier) {
            mask_t nxt = 0, f;
            for (f = frontier; f; f &= f - 1) nxt |= adj[__builtin_ctz(f)];
            nxt &= ~col;
            /* parity layers */
            col |= nxt;
            frontier = nxt;
            (void)side;
        }
        /* proper bipartiteness test by 2-colouring */
        {
            int c[32], q[32], h = 0, t = 0, bip = 1;
            for (u = 0; u < n; ++u) c[u] = -1;
            c[0] = 0;
            q[t++] = 0;
            while (h < t && bip) {
                int x = q[h++];
                mask_t N = adj[x];
                for (; N; N &= N - 1) {
                    int y = __builtin_ctz(N);
                    if (c[y] < 0) {
                        c[y] = 1 - c[x];
                        q[t++] = y;
                    } else if (c[y] == c[x]) {
                        bip = 0;
                        break;
                    }
                }
            }
            if (bip) return 1;
        }
        for (u = 0; u < n; ++u)
            for (w = 0; w < n; ++w)
                if (u != w && !(adj[u] >> w & 1) && (adj[u] & ~adj[w]) == 0) return 1;
        return 0;
    }
#endif
#ifdef COLOURABLE
    return !col3(all);
#else
    if (n < maxn) return !col3(all);
    if (col3(all)) return 1;
    for (v = 0; v < n; ++v)
        if (!col3(all & ~((mask_t)1 << v))) return 1;
    return 0;
#endif
}
