# Three-coloring (2P4,C3)-free graphs: code and data

Author: Shahid Hussain, IBA Karachi

This repository has the programs and graph data for the paper *Three-coloring (2P4,C3)-free graphs: the C5-free case and a family with unbounded branching width*.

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
  - `run_tau.sh BINARY N OUTDIR [JOBS]`: runs `geng_tau3` or `geng_tau2` (targets in `Makefile`, flags `-DCLEAN -DTAUEXP -DTAUMIN=t`) in parallel parts, from `code/gen/`, and prints the number of clean graphs and of graphs with tau_exp >= t.
  - `tau_harness.c`: reads graph6 lines and reports whether tau_exp >= TAUMIN; a positive control for the test in `critprune.c`.
- `code/expand/`: a patch to the generator of Goedgebeur and Jooken (see below), with its Makefile, run scripts and seed graphs.
- `data/`: the graphs behind the tables (see below).
- `lemma43_certificate.txt`: the output of `crit3/verify_lemma43.py` (see below).

## The expansion generator

`expand.patch` is a unified diff against `generateKVertexCriticalGraphs.c` in the directory `P5PlusP1FreeTriangleFreeStartFromC5` of the code by J. Goedgebeur and J. Jooken that accompanies Zhou, Jooken, Shan, Goedgebeur and Huang (Theoret. Comput. Sci. 1082 (2026) 116094). Their code is not redistributed here; apply the patch to their file.

The patch makes three changes:
- it lets the option `-c L` choose the seed cycle C_L;
- it lets the options `-s`/`-m`/`-r` split the search into independent parts;
- it prints progress messages.

The forbidden graphs are not part of the patch. They are read from the input files `F_seedC7.g6` (C3, C5, 2P4) and `F_seedC9.g6` (C3, C5, C7, 2P4), and `run_parallel.sh` also passes `-l9` (no induced P9, which holds in every 2P4-free graph). The program's own tests for forbidden induced subgraphs and for colorability are used; no code is shared with `gen/critprune.c`.

## Claims and the programs that check them

| Claim in the paper | Program | Data or output |
|---|---|---|
| Lemma 4.1, claims (O1), (O2), (P1), Tables 1 and 2 and the case list after Table 2 | `python3 -m crit3.verify_lemma43 lemma43_certificate.txt` | `lemma43_certificate.txt` |
| Table 2, first check (Remark 4.4) | `python3 -m crit3.lemmaR_rules` | |
| Lemma 4.3, exhaustive check (Remark 4.4): 28,920 configurations, and 824 with type A2 admitted | `crit3/c7lemmas.py` | |
| Run-time checks of the proof of Theorem 1.1 (24,032 graphs) | `crit3/solver.py` (`colour_C5_free`) | |
| Table 3: 4-vertex-critical graphs, n ≤ 16 | `bash gen/run.sh N`; criticality and edge-criticality are checked in `crit3/core.py` and `crit3/analyze.py` | `data/crit_n11.g6` … `data/crit_n16.g6` |
| Computational proof of Corollary 1.2 | `code/expand` with seeds C7 and C9 | |
| Table 4: clean graphs, n ≤ 14 | `gen/geng_clean -tCd3 N`, then remove graphs with a cutset of two adjacent vertices (`has_edge_cutset` in `crit3/clean.py`) | `data/clean_n8.g6` … `data/clean_n14.g6` |
| Table 4: largest τ_exp | `python3 -m crit3.tau_exposed data/clean_nN.g6` | `data/tauexp_n14.log` for n = 14 |
| Table 4, n = 15 and 16, and the two graphs with 16 vertices and τ_exp = 3 | `make geng_tau3 geng_tau2`, then `bash run_tau.sh geng_tau3 N OUT` in `code/gen/`; controls: N = 13 and 14 give 26,843 and 303,807 clean graphs and nothing kept, and `bash run_tau.sh geng_tau2 14 OUT` keeps 45,401 graphs; `bash run_tau.sh geng_tau2 15 OUT` keeps 537,414 of the 2,495,469 clean graphs, so the largest τ_exp for n = 15 is exactly 2. Positive control: `make tau_harness`, then `./tau_harness < ../../data/counterexF/tauexp3_n17_18.g6` reports tau_exp >= 3 for every graph. | `data/counterexF/tau_exhaustive_runs.log` (counts per part), `data/counterexF/tauexp3_n16_all.g6` |
| Adversarial search with score max τ_exp (Section 7.3 and Appendix A) | `python3 -m crit3.adversarial ../data/seeds_n14_minR2.g6 BEAM 40 200 SEED tauexp DUMP` (from `code/`), with BEAM = 30 and SEED = 1, …, 5, and BEAM = 229 and SEED = 1 | `data/adv_tauexp.log` (original run, seed not recorded); `data/adversarial/` (reruns: logs and every evaluated graph; the run with BEAM = 229 was stopped after 13 steps, at 27 vertices) |
| Solver against SAT (Section 7.2) | `python3 -m crit3.solver_check FILE [JOBS] [EXPECT]` | |
| Domination number 5 at n = 16 (Section 7.4) | `gen/geng_gamma5` | `data/gamma5_n16.g6`, and `data/gamma5_adversarial.g6` for 19 to 21 vertices |
| No induced P4 leaving at most two vertices undominated, n = 18 | `crit3/adversarial.py`, `crit3/extremal_p4.py` | the graph6 code printed in the paper |
| Adversarial search with score max number of exposed vertices; graphs with τ_exp = 3 (Section 7.3 and Appendix A) | `python3 -m crit3.adversarial ../data/counterexF/xsize_seeds.g6 30 14 150 1 xsize` (from `code/`); the seed file holds the 22 graphs of `data/gamma5_n16.g6` followed by the 29 graphs of `data/crit_n16.g6` that have four exposed vertices for some cycle and colouring. Append a file name to write every evaluated graph. | `data/counterexF/adv_xsize.log` (log of the original run, made before the program printed its parameters; its scores are labelled (minR,gamma) but are (max \|X\|, max τ_exp)); `data/counterexF/tauexp3.g6` (the 65 graphs it printed); `data/counterexF/tauexp3_n17_18.g6` (the graphs with τ_exp = 3 and 17 or 18 vertices, from a rerun of the first two steps with a dump file) |
| Search with score max τ_exp started from the 65 graphs (Appendix A) | `python3 -m crit3.adversarial ../data/counterexF/tauexp3.g6 30 8 120 2 tauexp` | `data/counterexF/adv_tauexp_from65.log` (original run, same label caveat: scores are (max τ_exp, minR); that run printed only graphs with τ_exp ≥ 4, while the published program also prints those with τ_exp = 3) |
| Widths of the graphs with τ_exp = 3, worst and best cycle (Section 7.3) | `python3 -m crit3.cex_stats FILE` | |
| Independent check of the graphs with 16, 17 and 21 vertices (networkx only) | `python3 crit3/verify_cex.py GRAPH6` | |
| Search for index-uniform rules (Section 7.3 and Appendix A) | `python3 -m crit3.grow_designs` (K = 5 indices, two extra classes) | `data/counterexF/grow_designs_K5.log` |
| Theorem 6.9(b): G_8 has no induced 2P4 (the programs also confirm 6.9(a), proved by hand, for small k) | `python3 -m crit3.gk_checks clean 1`, `python3 -m crit3.gk_checks p4 8`; second program: `python3 -m crit3.family_Gk` (construction and tests in `crit3/uniform_designs.py`), for k = 2, …, 9 | |
| Theorem 6.9(d) and Corollaries 6.10, 6.11 (proved by hand; computer check) | `python3 -m crit3.gk_checks sigma 7` (propagation from the colouring σ on 4,500 random sets in G_4, G_6, G_8 and on all 3,102 induced 5-cycles of G_7); the earlier check of every induced 5-cycle: `python3 -m crit3.gk_checks seed K`, K = 1, …, 8 | |
| Independent brute-force check of G_3, G_4, G_5 (networkx only) | `python3 crit3/verify_family.py GRAPH6 R_POSITIONS` | `data/counterexF/family_Gk.txt` (graph6 codes of G_3, …, G_6 and the positions of r_1, …, r_k) |
| Widths of G_3, …, G_6, worst and best cycle (Section 7.3) | `python3 -m crit3.cex_stats FILE` | |
| Question 2 (homomorphism to C5) | `python3 -m crit3.hom 5 FILE...` | |
| Question 3 (strict balance) | `python3 -m crit3.balanced FILE...` | |

## τ_exp over all colorings

For a 5-cycle C, the set of exposed vertices depends only on which vertex of C receives the color used once. `tau_exposed.py` therefore takes every induced 5-cycle in all 5 rotations, with the unique color at the last vertex. This covers all 30 colorings.

## Known gaps

- The random seed and the sample size of the original adversarial search (`data/adv_tauexp.log`, beam 30) were not recorded. Its score tuples are (tau_exp, minR), although the log labels them (minR,gamma). The reruns in `data/adversarial/` record all parameters in their first line and replace it.
- The run with BEAM = 229 was stopped by hand after its 13th step (27 vertices). The last 25 of its 658 graphs on 27 vertices are missing from `cand_b229_r1.g6`, because the output buffer was not flushed; their scores are in the log. The files `*_repeat.*` are a second run with the same parameters, stopped at 26 vertices; its log and graphs agree exactly with the first run up to that point. `adversarial.py` now flushes the file after every step.
- The command lines for some one-off checks were not recorded. For those the table names the module, and its docstring gives the usage.

## License

The code and data in this repository are released under the MIT License (see `LICENSE`). The file `code/expand/expand.patch` modifies code by J. Goedgebeur and J. Jooken, which is not covered by this license.
