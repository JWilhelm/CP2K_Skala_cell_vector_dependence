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
