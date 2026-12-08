# Native Skala in CP2K: energy and stress depend on the choice of the primitive cell vectors

For an identical crystal and the identical set of 365 k-points, describing the lattice by the equivalent
primitive basis (a1 + a2, a2, a3) instead of (a1, a2, a3) changes the total energy of the native Skala
functional (`&SKALA_NATIVE`, GAPW) by +2.14 meV/atom for Si and +5.20 meV/atom for C, and it changes the
analytic stress tensor. PBE with the same inputs is unchanged (energy within 3e-5 meV/atom, stress identical
within 0.1 bar). The cause is not known.

## Main test: three equivalent sets of primitive cell vectors

Diamond-structure Si and C, unrotated, atoms unchanged in Cartesian coordinates, Monkhorst-Pack 9×9×9.
An integer change of the lattice basis with determinant 1 maps this mesh onto the same set of k-points
(CP2K reports 365 k-points in every run), so the exact energy and stress are identical.
ΔE = E − E(a1, a2, a3) in meV/atom, stress in bar. Data: `cell_table.txt`.

| Functional | Crystal | Cell vectors | ΔE | σxx | σyy | σzz | σxy | σxz | σyz |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| Skala | Si | a1, a2, a3 | 0.000 | 22884.5 | 22884.5 | 22884.5 | −301.8 | −301.8 | −301.8 |
| Skala | Si | a1 + a2, a2, a3 | 2.138 | 23383.1 | 23330.5 | 23100.2 | −576.2 | −111.3 | −150.0 |
| Skala | Si | a1, a2 + a3, a3 | 2.138 | 23100.2 | 23384.2 | 23329.4 | −110.4 | −151.0 | −576.2 |
| Skala | C | a1, a2, a3 | 0.000 | 33537.0 | 33537.0 | 33537.0 | −2431.1 | −2431.1 | −2431.1 |
| Skala | C | a1 + a2, a2, a3 | 5.201 | 36666.8 | 36764.2 | 34605.0 | −4104.5 | −1277.7 | −1289.6 |
| Skala | C | a1, a2 + a3, a3 | 5.201 | 34605.0 | 36666.8 | 36764.3 | −1277.6 | −1289.6 | −4104.5 |
| PBE | Si | a1, a2, a3 | 0.000 | 24832.8 | 24832.8 | 24832.8 | 0.0 | 0.0 | 0.0 |
| PBE | Si | a1 + a2, a2, a3 | 0.000 | 24832.8 | 24832.8 | 24832.8 | 0.0 | 0.0 | 0.0 |
| PBE | Si | a1, a2 + a3, a3 | 0.000 | 24832.8 | 24832.8 | 24832.8 | 0.0 | 0.0 | 0.0 |
| PBE | C | a1, a2, a3 | 0.000 | 70699.6 | 70699.6 | 70699.6 | 0.0 | 0.0 | 0.0 |
| PBE | C | a1 + a2, a2, a3 | 0.000 | 70699.6 | 70699.6 | 70699.6 | 0.0 | 0.0 | 0.0 |
| PBE | C | a1, a2 + a3, a3 | 0.000 | 70699.6 | 70699.6 | 70699.6 | 0.0 | 0.0 | 0.0 |

## Smallest reproducer

`skala_Si/z0/run.inp` and `cell_skala_Si/a1+a2/run.inp`. The two inputs differ only in the cell vector `A`.
Each run takes about 3 minutes on 16 cores (4 MPI processes × 4 OpenMP threads) and 18 SCF steps.

```
export OMP_NUM_THREADS=4
export SKALA_MODEL=/path/to/skala-1.1-rev1.fun
cd skala_Si/z0 && mpirun -np 4 cp2k.psmp -i run.inp -o run.out
```

Then compare the line `Total energy:` and the block `STRESS| Analytical stress tensor [bar]` of the two
outputs. Every run folder here holds `run.inp` and the CP2K output `run.out`.

## Build

The current CP2K master (commit 81f8ca8356, 3 December 2026) without any change. CMake with
`CP2K_USE_LIBTORCH=ON` and `CP2K_USE_SKALA_FTORCH=ON`, libtorch from PyTorch 2.3.0 (CPU), GCC 14.3,
OpenBLAS, ScaLAPACK, libxc 7.1.2, libint2.

Skala model: `skala-1.1-rev1.fun` from huggingface.co/microsoft/skala-1.1,
sha256 `7f3e8622e1eb520ccd88a55464c3e359ac4d7e5ccbd1fb77a26afa1e1c20a5cd`.

Exception: the runs in `without_pr6713` used a test build, commit 81f8ca8356 with the source part of pull
request #6713 (merge commit 92a429b0ce; `src/qs_vxc_atom.F` and `src/qs_vxc_atom_utils.F`) reverted. The
effect is unchanged (+2.142 meV/atom for Si, +5.199 meV/atom for C), so #6713 is not the cause.

## Settings common to all inputs

- Diamond-structure Si (a = 5.421 Å) and C (a = 3.553 Å), 2-atom primitive fcc cell unless stated.
- All-electron GAPW, non-relativistic, radial grid 160 / Lebedev grid 302, `CUTOFF` 600 Ry,
  `REL_CUTOFF` 60, `EPS_SCF` 1e-8.
- Monkhorst-Pack 9×9×9. The mesh is odd and hence Γ-centred; this avoids the separate symmetry lowering
  of shifted even meshes.
- Si: pc-2 from the CP2K data file `EMSL_BASIS_SETS`, Broyden mixing with `GMIX_P T`.
- C: pc-2 without the primitives with exponents below 0.10 bohr⁻² (file `BASIS_C_pc-2-cut0.10` in this
  repository; the inputs read it by a relative path, whereas the C outputs print the absolute path of the
  same file on the cluster where they were run), direct density-matrix mixing with `ALPHA` 0.3.
- Skala and PBE inputs differ only in the `&XC_FUNCTIONAL` section.

## Folders

| Folder | Content | Results |
|---|---|---|
| `skala_Si`, `skala_C`, `pbe_Si`, `pbe_C` | `z0`: unrotated cell; `z15`: rigid rotation of cell vectors and atoms by 15° about z. `rotation.txt` holds the matrix R with r_lab = R r_crystal. | `table.txt` |
| `shear_skala_Si`, `shear_skala_C` | Symmetric shear x' = x + εy, y' = y + εx with ε = ±0.002 of the `z0` cell. σxy from the two energies equals the printed analytic value. | `shear_table.txt` |
| `image_skala_Si`, `image_skala_C` | `image_m1`, `image_p2`: atom 2 written as another periodic image (r2 − a1, r2 + 2 a1); nothing changes. `conventional` (Si only): 8-atom cubic cell, Monkhorst-Pack 5×5×5; the off-diagonal stress is zero. | `image_table.txt` |
| `cell_skala_Si`, `cell_skala_C`, `cell_pbe_Si`, `cell_pbe_C` | The main test. `a1+a2`: cell vectors (a1 + a2, a2, a3); `a2+a3`: (a1, a2 + a3, a3). The original cell is `skala_*/z0` and `pbe_*/z0`. | `cell_table.txt` |
| `without_pr6713` | Skala, original and `a1+a2` cell vectors for Si and C with the test build described above. | `without_pr6713_table.txt` |
| `canonicalize_true` | Si, Skala and PBE, original and `a1+a2` cell vectors, each with `CANONICALIZE T` in `&CELL`. | `canonicalize_true_table.txt` |

## Other observations

- A rigid rotation of the crystal by 15° about z changes the Skala energy by 4.74 meV/atom (Si) and
  9.82 meV/atom (C) and the pressure by −1128 bar (Si) and −202 bar (C). PBE is unchanged in energy and in
  all six stress components (within 0.1 bar).
- In the unrotated primitive cells Skala gives σxy = σxz = σyz ≠ 0 (Si −301.8 bar, C −2431.1 bar), although
  the cubic symmetry of the crystal requires zero. PBE gives 0.0 bar.
- The shear test gives σxy = −301.5 bar (Si) and −2428.4 bar (C) from finite energy differences. The analytic
  stress is therefore consistent with the Skala energy; the energy itself lacks the symmetry.
- Writing atom 2 as another periodic image changes neither energy nor stress.
- In the 8-atom conventional cubic Si cell, whose cell vectors have the cubic symmetry, the off-diagonal
  Skala stress is below 1e-5 bar.
- With `CELL%CANONICALIZE TRUE` the dependence on the cell vectors remains. CP2K then rotates the whole crystal so that the
  first cell vector lies along x (|a| = 3.833 Å for the original cell, 6.639 Å for (a1 + a2, a2, a3)), so the two crystals
  are rotated differently. Skala: ΔE = −0.273 meV/atom, pressure 22386.3 bar against 22357.8 bar. PBE: ΔE = +3e-5 meV/atom,
  stress unchanged. Rotating the original cell into the canonical orientation alone changes the Skala energy by
  +4.317 meV/atom. Data: `canonicalize_true_table.txt`.

## Check of pull request #6829 (8 December 2026)

Folder `pr6829/`: 56 runs with two builds from one source tree: the CP2K master of 8 December 2026 without
the pull request (commit de3565890a, the parent commit of pull request cp2k/cp2k#6829; folders `base`) and
the pull request itself (commit 10a4eccfd5; folders `pr`). libtorch 2.7.1 (CPU), GCC 14.3, otherwise as above. All runs ended normally with a converged
SCF. Every number below is in `pr6829/eval_pr6829.txt`, written by `pr6829/eval_pr6829.py`.

### Test set of ten crystals

The cells I usually test on: two-atom primitive fcc cells at the experimental lattice constant a, first atom
at the origin, second atom at the position given below, pc-2 basis sets from `pr6829/BASIS_PC_TRIMMED`,
settings as above. One input per crystal: `pr6829/cell/pr/<crystal>/a1,a2,a3/run.inp`.

| Crystal | Structure | a (Å) | Second atom |
|---|---|---:|---|
| Si | diamond | 5.421 | (a/4, a/4, a/4) |
| C | diamond | 3.553 | (a/4, a/4, a/4) |
| SiC | zincblende | 4.346 | (a/4, a/4, a/4) |
| BN | zincblende | 3.601 | (a/4, a/4, a/4) |
| BP | zincblende | 4.523 | (a/4, a/4, a/4) |
| AlP | zincblende | 5.451 | (a/4, a/4, a/4) |
| NaCl | rocksalt | 5.569 | (a/2, a/2, a/2) |
| LiF | rocksalt | 3.972 | (a/2, a/2, a/2) |
| MgO | rocksalt | 4.189 | (a/2, a/2, a/2) |
| NaF | rocksalt | 4.582 | (a/2, a/2, a/2) |

### Results

**The dependence on the cell vectors is gone** (`pr6829/cell/`): (a1 + a2, a2, a3) against (a1, a2, a3)
with the pull request changes the energy by at most 0.086 meV/atom (BP; seven of ten crystals below
0.008 meV/atom) and a stress component by at most 156 bar (MgO). With `CUTOFF` 1200 Ry instead of 600 Ry
(`pr6829/cut1200/`) the rest is 0.002 meV/atom and 17 bar for MgO, 0.001 meV/atom and 2.6 bar for BP.
σxy from the energies of two sheared cells agrees with the printed value (`pr6829/shear/`: Si 19.8 against
19.7 bar, C −5.1 against −5.5 bar). A rotation of the crystal by 15° about z still changes the energy by
0.31 meV/atom (Si) and 4.40 meV/atom (C) (`pr6829/rot/`).

**NaCl is wrong with the pull request** (`pr6829/escan/`, `pr6829/pcheck/`, figure
`pr6829/nacl_e_of_a_pr6829.png`). Primitive cell with (a1, a2, a3), lattice constant a = 5.569 Å scaled by
1 + s. E − E(s = 0) in meV/atom, printed pressure (trace of the analytic stress / 3) in bar:

| s (%) | E, commit de3565890a | pressure, commit de3565890a | E, pull request | pressure, pull request |
|---:|---:|---:|---:|---:|
| −0.20 | 0.887 | 11904 | 34.789 | 666956 |
| −0.15 | 0.652 | 11454 | 19.990 | 814554 |
| −0.10 | 0.426 | 11004 | 1.854 | 962787 |
| −0.05 | 0.208 | 10682 | −17.748 | 7285886 |
| 0.00 | 0.000 | 10072 | 0.000 | −862883 |
| 0.05 | −0.199 | 9628 | 16.484 | −742151 |
| 0.10 | −0.390 | 9182 | 30.092 | −613534 |
| 0.15 | −0.571 | 8735 | 41.440 | −509690 |
| 0.20 | −0.744 | 8291 | 50.773 | −415569 |

Without the pull request the energy is smooth and the printed pressure equals −dE/dV within 230 bar. With
the pull request the energy has a kink between s = −0.05 % and 0, and −dE/dV from s = ±0.1 % is
−349258 bar against the printed −862883 bar. A finer atomic grid (radial 240, Lebedev 590 instead of
160 / 302) changes the NaCl energy with the pull request by 98.8 meV/atom. The same checks for diamond
pass (−dE/dV 35929 bar, printed 35972 bar). The cause is not known.
