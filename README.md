# CP2K AUTO_RI: reference RI basis benchmark

This repository holds the benchmark for the CP2K pull request [cp2k/cp2k#6775](https://github.com/cp2k/cp2k/pull/6775) "AUTO_RI: larger reference RI basis so that RI_AO_RATIO is reached". GW with the resolution of the identity in real space (RI-RS) needs an auxiliary RI basis; AUTO_RI builds it by contracting a reference RI basis of every atom to NINT(RI_AO_RATIO·N_AO) functions, where N_AO is the number of orbital basis functions. On the current CP2K master the reference RI basis is often too small, so that fewer RI functions are used than requested and a larger RI_AO_RATIO changes nothing; the pull request enlarges the reference RI basis. The benchmark counts in how many test cases the requested number of RI functions is reached, and it shows how the G₀W₀ band gap depends on RI_AO_RATIO, with the current CP2K master and with the pull request.

## Test set

The test set was fixed before the runs: it contains every crystal and every basis set of the GW benchmark repository [JWilhelm/CP2K_GW_RIRS_Bandstructures_3D_2D](https://github.com/JWilhelm/CP2K_GW_RIRS_Bandstructures_3D_2D), 21 test cases in total. The inputs are taken unchanged from that repository (RI_AO_RATIO 3); for RI_AO_RATIO 4 and 5 only the line `RI_AO_RATIO 4` or `RI_AO_RATIO 5` is added in the section `&AUTO_RI`.

- 3D crystals, 12×12×12 k-mesh: Si, Ge, AlP, BAs, LiCl, CdTe (GTH pseudopotentials q20 for Cd and q6 for Te), GaAs (GTH pseudopotentials q21 for Ga and q5 for As)
- 2D crystals, 16×16 k-mesh: monolayer MoS₂, MoSe₂, WS₂, WSe₂
- Basis sets: aug-SZV-MOLOPT-GTH tier 2 and aug-TZVP-MOLOPT-GTH tier 2 for every crystal, except GaAs, which the GW benchmark repository contains only with aug-SZV-MOLOPT-GTH tier 2

Every test case is computed with RI_AO_RATIO 3, 4 and 5 with both codes: 21 × 3 × 2 = 126 G₀W₀ calculations. All 126 calculations finished.

## Codes

- Current CP2K master: commit 5df860e2df
- Pull request: commit b87b411c96 on top of 5df860e2df

All calculations ran on Noctua 2 (Paderborn Center for Parallel Computing) with 16 MPI ranks × 8 OpenMP threads per node on 1 to 4 nodes (same number of nodes for both codes in a test case). The total cost is 2112 core-hours with the current CP2K master and 2527 core-hours with the pull request.

## Folders

- `cases/<system>_<basis>/`: one folder for each of the 21 test cases (`aug-SZ2` = aug-SZV-MOLOPT-GTH tier 2, `aug-TZ2` = aug-TZVP-MOLOPT-GTH tier 2, `k16` = 16×16 k-mesh). It contains the job script `run.sbatch` and six subfolders `m3`, `m4`, `m5`, `p3`, `p4`, `p5`, each with `input.inp` and `output.out`. The letter gives the code (`m` = current CP2K master, `p` = pull request), the number gives RI_AO_RATIO.
- `scripts/`: `setup_and_submit_case.sh` creates the six inputs and the job script of a test case, `collect.py` reads all outputs and writes the table, `plot.py` makes the figures.
- `figures/`: the two figures shown below.
- `table_of_all_test_cases.txt`: raw table of all 126 calculations (number of nodes, N_AO, requested and used number of RI functions, size of the reference RI basis of the pull request, indirect and direct G₀W₀ gap, wall time, core-hours).
- `table_of_all_test_cases.md`: the table shown below.

## Result

The requested number of RI functions, NINT(RI_AO_RATIO·N_AO), is reached with the current CP2K master in 18 of 21 test cases at RI_AO_RATIO 3, in 9 of 21 at RI_AO_RATIO 4 and in 6 of 21 at RI_AO_RATIO 5; with the pull request it is reached in 21 of 21 test cases at all three values. "Reached" means that the number of RI functions used is at least the requested number; AUTO_RI may use one or two functions more than requested. The test cases that do not reach the number with the current CP2K master are, at RI_AO_RATIO 3, Si, AlP and BAs with aug-TZVP-MOLOPT-GTH tier 2; at RI_AO_RATIO 4, all ten crystals with aug-TZVP-MOLOPT-GTH tier 2 and Si and AlP with aug-SZV-MOLOPT-GTH tier 2; at RI_AO_RATIO 5, in addition BAs, Ge and LiCl with aug-SZV-MOLOPT-GTH tier 2.

![Number of RI functions used relative to the number requested](figures/n_ri_used.png)

Number of RI functions used, in percent of the requested number, as a function of RI_AO_RATIO for every test case. With the current CP2K master the number of RI functions stops growing once the reference RI basis is exhausted (down to 51 % of the requested number for BAs with aug-TZVP-MOLOPT-GTH tier 2 at RI_AO_RATIO 5); with the pull request it follows the request in every test case.

![Indirect G₀W₀ gap as a function of RI_AO_RATIO](figures/gw_gaps.png)

Indirect G₀W₀ band gap in meV, relative to the value of the pull request at RI_AO_RATIO 3 of the same test case. With the pull request the gap still moves with RI_AO_RATIO for aug-TZVP-MOLOPT-GTH tier 2, for example by −69 meV for AlP and by −52 meV for Si from RI_AO_RATIO 3 to 5: the RI basis is not converged at RI_AO_RATIO 3 for this basis set, which is why it matters that higher values of RI_AO_RATIO are reached. With the current CP2K master the gap of these test cases cannot move, because the RI basis stays the same (flat blue lines). For aug-SZV-MOLOPT-GTH tier 2 the gaps change by at most 14 meV between RI_AO_RATIO 3 and 5 with the pull request.

The pull request also changes the gap where the current CP2K master already reaches the requested number, because the RI functions are contracted from a larger reference RI basis. The largest such change is Si with aug-SZV-MOLOPT-GTH tier 2 at RI_AO_RATIO 3, 1.100 eV → 1.119 eV. Where the current CP2K master is short of the requested number the change is larger, for example BAs with aug-TZVP-MOLOPT-GTH tier 2 at RI_AO_RATIO 3, 1.860 eV → 1.823 eV.

## Table of all test cases

N_AO is the number of orbital basis functions in the unit cell, "requested" is NINT(RI_AO_RATIO·N_AO), "used" is the number of RI functions in the G₀W₀ calculation.

| system | AO basis | N_AO | RI_AO_RATIO | requested | used, current master | used, PR | indirect G₀W₀ gap, current master (eV) | indirect G₀W₀ gap, PR (eV) |
|---|---|---|---|---|---|---|---|---|
| MoS₂ (2D) | aug-SZV-MOLOPT-GTH tier 2 | 52 | 3 | 156 | 157 | 157 | 2.443 | 2.442 |
| MoS₂ (2D) | aug-SZV-MOLOPT-GTH tier 2 | 52 | 4 | 208 | 208 | 208 | 2.440 | 2.441 |
| MoS₂ (2D) | aug-SZV-MOLOPT-GTH tier 2 | 52 | 5 | 260 | 260 | 261 | 2.438 | 2.434 |
| MoSe₂ (2D) | aug-SZV-MOLOPT-GTH tier 2 | 52 | 3 | 156 | 157 | 156 | 2.034 | 2.043 |
| MoSe₂ (2D) | aug-SZV-MOLOPT-GTH tier 2 | 52 | 4 | 208 | 208 | 208 | 2.035 | 2.042 |
| MoSe₂ (2D) | aug-SZV-MOLOPT-GTH tier 2 | 52 | 5 | 260 | 260 | 260 | 2.044 | 2.043 |
| WS₂ (2D) | aug-SZV-MOLOPT-GTH tier 2 | 52 | 3 | 156 | 156 | 156 | 2.682 | 2.678 |
| WS₂ (2D) | aug-SZV-MOLOPT-GTH tier 2 | 52 | 4 | 208 | 208 | 208 | 2.671 | 2.674 |
| WS₂ (2D) | aug-SZV-MOLOPT-GTH tier 2 | 52 | 5 | 260 | 260 | 260 | 2.667 | 2.664 |
| WSe₂ (2D) | aug-SZV-MOLOPT-GTH tier 2 | 52 | 3 | 156 | 156 | 156 | 2.229 | 2.242 |
| WSe₂ (2D) | aug-SZV-MOLOPT-GTH tier 2 | 52 | 4 | 208 | 208 | 208 | 2.233 | 2.248 |
| WSe₂ (2D) | aug-SZV-MOLOPT-GTH tier 2 | 52 | 5 | 260 | 260 | 260 | 2.233 | 2.246 |
| AlP | aug-SZV-MOLOPT-GTH tier 2 | 26 | 3 | 78 | 79 | 78 | 2.278 | 2.279 |
| AlP | aug-SZV-MOLOPT-GTH tier 2 | 26 | 4 | 104 | 103 | 104 | 2.281 | 2.284 |
| AlP | aug-SZV-MOLOPT-GTH tier 2 | 26 | 5 | 130 | 103 | 130 | 2.281 | 2.276 |
| BAs | aug-SZV-MOLOPT-GTH tier 2 | 26 | 3 | 78 | 78 | 78 | 1.853 | 1.853 |
| BAs | aug-SZV-MOLOPT-GTH tier 2 | 26 | 4 | 104 | 104 | 104 | 1.857 | 1.859 |
| BAs | aug-SZV-MOLOPT-GTH tier 2 | 26 | 5 | 130 | 122 | 130 | 1.858 | 1.864 |
| CdTe | aug-SZV-MOLOPT-GTH tier 2 | 48 | 3 | 144 | 144 | 145 | 1.493 | 1.487 |
| CdTe | aug-SZV-MOLOPT-GTH tier 2 | 48 | 4 | 192 | 193 | 192 | 1.491 | 1.491 |
| CdTe | aug-SZV-MOLOPT-GTH tier 2 | 48 | 5 | 240 | 241 | 241 | 1.492 | 1.496 |
| GaAs | aug-SZV-MOLOPT-GTH tier 2 | 51 | 3 | 153 | 153 | 153 | 1.136 | 1.131 |
| GaAs | aug-SZV-MOLOPT-GTH tier 2 | 51 | 4 | 204 | 204 | 204 | 1.138 | 1.132 |
| GaAs | aug-SZV-MOLOPT-GTH tier 2 | 51 | 5 | 255 | 255 | 256 | 1.139 | 1.139 |
| Ge | aug-SZV-MOLOPT-GTH tier 2 | 26 | 3 | 78 | 78 | 80 | 0.497 | 0.491 |
| Ge | aug-SZV-MOLOPT-GTH tier 2 | 26 | 4 | 104 | 104 | 106 | 0.500 | 0.501 |
| Ge | aug-SZV-MOLOPT-GTH tier 2 | 26 | 5 | 130 | 108 | 130 | 0.500 | 0.497 |
| LiCl | aug-SZV-MOLOPT-GTH tier 2 | 19 | 3 | 57 | 57 | 57 | 8.486 | 8.482 |
| LiCl | aug-SZV-MOLOPT-GTH tier 2 | 19 | 4 | 76 | 76 | 76 | 8.485 | 8.485 |
| LiCl | aug-SZV-MOLOPT-GTH tier 2 | 19 | 5 | 95 | 82 | 95 | 8.485 | 8.484 |
| Si | aug-SZV-MOLOPT-GTH tier 2 | 26 | 3 | 78 | 80 | 78 | 1.100 | 1.119 |
| Si | aug-SZV-MOLOPT-GTH tier 2 | 26 | 4 | 104 | 92 | 106 | 1.100 | 1.129 |
| Si | aug-SZV-MOLOPT-GTH tier 2 | 26 | 5 | 130 | 92 | 130 | 1.100 | 1.131 |
| MoS₂ (2D) | aug-TZVP-MOLOPT-GTH tier 2 | 175 | 3 | 525 | 525 | 525 | 2.406 | 2.407 |
| MoS₂ (2D) | aug-TZVP-MOLOPT-GTH tier 2 | 175 | 4 | 700 | 546 | 701 | 2.407 | 2.399 |
| MoS₂ (2D) | aug-TZVP-MOLOPT-GTH tier 2 | 175 | 5 | 875 | 546 | 876 | 2.407 | 2.414 |
| MoSe₂ (2D) | aug-TZVP-MOLOPT-GTH tier 2 | 175 | 3 | 525 | 525 | 525 | 2.081 | 2.099 |
| MoSe₂ (2D) | aug-TZVP-MOLOPT-GTH tier 2 | 175 | 4 | 700 | 578 | 700 | 2.080 | 2.076 |
| MoSe₂ (2D) | aug-TZVP-MOLOPT-GTH tier 2 | 175 | 5 | 875 | 578 | 875 | 2.080 | 2.077 |
| WS₂ (2D) | aug-TZVP-MOLOPT-GTH tier 2 | 175 | 3 | 525 | 525 | 525 | 2.650 | 2.653 |
| WS₂ (2D) | aug-TZVP-MOLOPT-GTH tier 2 | 175 | 4 | 700 | 546 | 700 | 2.652 | 2.655 |
| WS₂ (2D) | aug-TZVP-MOLOPT-GTH tier 2 | 175 | 5 | 875 | 546 | 875 | 2.652 | 2.652 |
| WSe₂ (2D) | aug-TZVP-MOLOPT-GTH tier 2 | 175 | 3 | 525 | 525 | 525 | 2.278 | 2.274 |
| WSe₂ (2D) | aug-TZVP-MOLOPT-GTH tier 2 | 175 | 4 | 700 | 578 | 700 | 2.279 | 2.275 |
| WSe₂ (2D) | aug-TZVP-MOLOPT-GTH tier 2 | 175 | 5 | 875 | 578 | 875 | 2.279 | 2.280 |
| AlP | aug-TZVP-MOLOPT-GTH tier 2 | 108 | 3 | 324 | 285 | 324 | 2.528 | 2.522 |
| AlP | aug-TZVP-MOLOPT-GTH tier 2 | 108 | 4 | 432 | 285 | 432 | 2.528 | 2.496 |
| AlP | aug-TZVP-MOLOPT-GTH tier 2 | 108 | 5 | 540 | 285 | 540 | 2.528 | 2.453 |
| BAs | aug-TZVP-MOLOPT-GTH tier 2 | 108 | 3 | 324 | 274 | 324 | 1.860 | 1.823 |
| BAs | aug-TZVP-MOLOPT-GTH tier 2 | 108 | 4 | 432 | 274 | 432 | 1.860 | 1.796 |
| BAs | aug-TZVP-MOLOPT-GTH tier 2 | 108 | 5 | 540 | 274 | 540 | 1.860 | 1.799 |
| CdTe | aug-TZVP-MOLOPT-GTH tier 2 | 130 | 3 | 390 | 390 | 390 | 1.413 | 1.416 |
| CdTe | aug-TZVP-MOLOPT-GTH tier 2 | 130 | 4 | 520 | 442 | 520 | 1.413 | 1.410 |
| CdTe | aug-TZVP-MOLOPT-GTH tier 2 | 130 | 5 | 650 | 442 | 650 | 1.413 | 1.404 |
| Ge | aug-TZVP-MOLOPT-GTH tier 2 | 108 | 3 | 324 | 326 | 324 | 0.609 | 0.611 |
| Ge | aug-TZVP-MOLOPT-GTH tier 2 | 108 | 4 | 432 | 354 | 434 | 0.609 | 0.605 |
| Ge | aug-TZVP-MOLOPT-GTH tier 2 | 108 | 5 | 540 | 354 | 542 | 0.609 | 0.588 |
| LiCl | aug-TZVP-MOLOPT-GTH tier 2 | 85 | 3 | 255 | 256 | 256 | 9.167 | 9.168 |
| LiCl | aug-TZVP-MOLOPT-GTH tier 2 | 85 | 4 | 340 | 268 | 340 | 9.167 | 9.166 |
| LiCl | aug-TZVP-MOLOPT-GTH tier 2 | 85 | 5 | 425 | 268 | 425 | 9.167 | 9.169 |
| Si | aug-TZVP-MOLOPT-GTH tier 2 | 108 | 3 | 324 | 304 | 324 | 1.159 | 1.165 |
| Si | aug-TZVP-MOLOPT-GTH tier 2 | 108 | 4 | 432 | 304 | 432 | 1.159 | 1.147 |
| Si | aug-TZVP-MOLOPT-GTH tier 2 | 108 | 5 | 540 | 304 | 540 | 1.159 | 1.113 |

## How to rerun

Set `CP2K_BUILDS` (a folder with the two build directories `master_5df860e2df` and `pr_6775`, each containing `cp2k.psmp`), `CP2K_SOURCE` (a CP2K source tree, for its `data` folder) and `GW_INPUTS` (the `cases` folder of JWilhelm/CP2K_GW_RIRS_Bandstructures_3D_2D), then run, from the top folder of this repository, `SUBMIT=1 scripts/setup_and_submit_case.sh <case> <nodes> <time limit>` for every test case (for example `Si_aug-SZ2 2 02:00:00`). When all jobs have finished, `python3 scripts/collect.py > table_of_all_test_cases.txt` writes the raw table and `python3 scripts/plot.py` makes the figures.
