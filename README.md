# Three-coloring (2P4,C3)-free graphs: code and data

Author: Shahid Hussain, IBA Karachi

This repository has the programs and graph data for the paper *Three-coloring (2P4,C3)-free graphs: the C5-free case and a branching-width conjecture*.

All graphs are stored in graph6 format, one graph per line.

## Software used

| Software | Version |
|---|---|
| nauty (`geng`) | 2.9.3, built with `WORDSIZE=32` |
| Python | 3.9.6 |
| NetworkX | 2.6.3 |
| PySAT | 1.9.dev27 (Minisat22) |
| pynauty | 2.8.8.1 |

The C programs need a nauty source tree. Put it at `gen/vendor/nauty2_9_3` relative to the root of the code, or edit `NAUTY` in `gen/Makefile`.

## Layout

- `code/crit3/`: Python modules. Run them from the directory that contains `crit3/`, as `python3 -m crit3.<module> ...`. Each module's docstring gives its usage.
- `code/gen/`
  - `critprune.c`: a `PRUNE` hook for `geng`. It keeps only triangle-free and 2P4-free graphs and, depending on compile-time flags, applies further filters (non-3-colorable, C5-free, clean, domination number at least 5).
  - `Makefile`: builds one `geng` variant per flag combination.
  - `run.sh N [JOBS]`: generates the 4-vertex-critical (2P4,C3)-free graphs on N vertices, splitting the work with `res/mod`.
- `code/expand/`: a patch to the generator of Goedgebeur and Jooken (see below), with its Makefile, run scripts and seed graphs.
- `data/`: the graphs behind the tables (see below).
- `lemma43_certificate.txt`: the output of `crit3/verify_lemma43.py` (see below).

## The expansion generator

`expand.patch` is a unified diff against `generateKVertexCriticalGraphs.c` in the directory `P5PlusP1FreeTriangleFreeStartFromC5` of the code by J. Goedgebeur and J. Jooken that accompanies Zhou, Jooken, Shan, Goedgebeur and Huang (Theoret. Comput. Sci. 1082 (2026) 116094). Their code is not redistributed here; apply the patch to their file.

The patch makes three changes:
- it adds the forbidden graph 2P4;
- it lets the option `-c L` choose the seed cycle C_L;
- it lets the options `-s`/`-m` split the search into independent parts.

## Claims and the programs that check them

| Claim in the paper | Program | Data or output |
|---|---|---|
| Lemma 4.1, claims (O1), (O2), (P1), Table 1 and the paragraph after it | `python3 -m crit3.verify_lemma43 lemma43_certificate.txt` | `lemma43_certificate.txt` |
| Table 1, first check (Remark 4.4) | `python3 -m crit3.lemmaR_rules` | |
| Lemma 4.3, exhaustive check (Remark 4.4): 28,920 configurations, and 824 with type A2 admitted | `crit3/c7lemmas.py` | |
| Run-time checks of the proof of Theorem 1.1 (24,032 graphs) | `crit3/solver.py` (`colour_C5_free`) | |
| Table 2: 4-vertex-critical graphs, n ≤ 16 | `bash gen/run.sh N`; criticality and edge-criticality are checked in `crit3/core.py` and `crit3/analyze.py` | `data/crit_n11.g6` … `data/crit_n16.g6` |
| Computational proof of Corollary 1.2 | `code/expand` with seeds C7 and C9 | |
| Table 3: clean graphs, n ≤ 14 | `gen/geng_clean` (see `gen/Makefile`) | `data/clean_n8.g6` … `data/clean_n14.g6` |
| Table 3: largest τ_exp | `python3 -m crit3.tau_exposed data/clean_nN.g6` | `data/tauexp_n14.log` for n = 14 |
| Adversarial search, 15 to 28 vertices | `python3 -m crit3.adversarial` with objective `tauexp` | `data/adv_tauexp.log` |
| Solver against SAT (Section 7.2) | `python3 -m crit3.solver_check FILE [JOBS] [EXPECT]` | |
| Domination number 5 at n = 16 (Section 7.3) | `gen/geng_gamma5` | `data/gamma5_n16.g6`, and `data/gamma5_adversarial.g6` for 19 to 21 vertices |
| No induced P4 leaving at most two vertices undominated, n = 18 | `crit3/adversarial.py`, `crit3/extremal_p4.py` | the graph6 code printed in the paper |
| Data for problems (A) and (B) of Section 6.3 | `crit3/anchors2.py`, `crit3/mq.py` | |
| Expansion search for case (B) (Section 8) | `python3 -m crit3.searchB MAXN --smart` | |
| Question 8.2 (homomorphism to C5) | `python3 -m crit3.hom 5 FILE...` | |
| Question 8.3 (strict balance) | `python3 -m crit3.balanced FILE...` | |

## τ_exp over all colorings

For a 5-cycle C, the set of exposed vertices depends only on which vertex of C receives the color used once. `tau_exposed.py` therefore takes every induced 5-cycle in all 5 rotations, with the unique color at the last vertex. This covers all 30 colorings.

## Known gaps

- The random seeds of the adversarial searches were not recorded. Their parameters are at the top of each log.
- The command lines for some one-off checks were not recorded. For those the table names the module, and its docstring gives the usage.

## License

The code and data in this repository are released under the MIT License (see `LICENSE`). The file `code/expand/expand.patch` modifies code by J. Goedgebeur and J. Jooken, which is not covered by this license.
