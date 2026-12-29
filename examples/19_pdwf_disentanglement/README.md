# 19 · Projectability-disentangled Wannier functions (PDWF)

## In this tutorial

- Run WannierNLQG 1.3's ordinary-route projectability-disentangled Wannier construction (`PDWF`) on a compact, self-contained open-source Quantum ESPRESSO diamond Si dataset (`si.win`, `si.eig`, `si.mmn`, `si.amn`).
- Inspect raw pre-Löwdin band projectabilities $`p_{n\mathbf{k}} = \sum_j |A^{(\mathbf{k})}_{nj}|^2`$ and automatic three-class multi-Otsu threshold selection (`dis_proj_auto = true`).
- Read back resolved thresholds from `effective_config.toml` and verify bit-exact `0.0` replay.
- Compare Wannier spreads ($`\Omega_I`$, $`\widetilde{\Omega}`$, $`\Omega`$) and interpolated band structures against manual projectability thresholds (`0.05` / `0.75`) and standard energy-window Souza–Marzari–Vanderbilt (SMV) disentanglement.

## Physics and model

In entangled band manifolds such as silicon's valence plus lowest conduction $`sp^3`$ bands, choosing energy-only outer and frozen windows manually can either admit free-electron-like states that distort the conduction dispersion (wide outer window) or require material-by-material tuning. Projectability-disentangled Wannier functions (Qiao, Pizzi, & Marzari, *npj Comput. Mater.* **9**, 208 (2023)) replace energy cutoffs with orbital-character projectabilities evaluated directly from the raw projection matrix $`A^{(\mathbf{k})}_{nj} = \langle \psi_{n\mathbf{k}} | g_j \rangle`$ **before** Löwdin orthogonalization:

```math
p_{n\mathbf{k}} = \sum_{j=1}^{N_{\mathrm{proj}}} \left|A^{(\mathbf{k})}_{nj}\right|^2.
```

WannierNLQG 1.3 enforces finiteness, non-negativity, and the per-entry Cauchy–Schwarz bound $`|A^{(\mathbf{k})}_{nj}|^2 \le 1 + 10^{-2}`$, and constructs the outer and frozen disentanglement windows at each k-point via set algebra:

```math
O_{\mathbf{k}} = E_{\mathrm{out}}(\mathbf{k}) \cap \left\{n : p_{n\mathbf{k}} \ge p_{\min}\right\},
\qquad
F_{\mathbf{k}} = E_{\mathrm{froz}}(\mathbf{k}) \cup X_{\mathrm{froz}}(\mathbf{k}) \cup \left\{n : p_{n\mathbf{k}} \ge p_{\max}\right\},
```

requiring $`F_{\mathbf{k}} \subseteq O_{\mathbf{k}}`$ and $`|F_{\mathbf{k}}| \le N_w \le |O_{\mathbf{k}}|`$ at every k-point.

- **Required initialization (`initialization = "amn"`)**: PDWF requires raw projections from external `AMN` matrices or native PAW wavefunctions. Specifying `initialization = "random"` with PDWF thresholds fails fast with `PROJECTABILITY_INPUT_PRECONDITION`.
- **Automatic multi-Otsu selection (`dis_proj_auto = true`)**: A deterministic pure-Julia 256-bin three-class multi-Otsu classifier (with a two-class bimodal fallback) partitions candidate $`p_{n\mathbf{k}}`$ values into excluded, disentanglement, and frozen classes without manual window tuning. The resolved numeric thresholds `(dis_proj_min, dis_proj_max)` are written into `effective_config.toml` (replacing `dis_proj_auto`) so replaying `effective_config.toml` reproduces the solved spreads and centers to `0.0` drift.
- **Bundled open-source diamond Si dataset**: Generated with Quantum ESPRESSO 7.6 (LDA PZ norm-conserving pseudopotential `Si.pz-vbc.UPF` with pseudo-atomic wavefunctions, `ecutwfc = 40 Ry`, `a = 10.20 bohr`, $`4\times 4\times 4`$ unshifted Monkhorst–Pack mesh, $`N_b = 16`$ bands, $`N_w = 8`$ `Si:s;p` projections exported with `atom_proj = .true.`). No external material download or VASP file is required.

## Parameters

All input matrices live inside [wannierization/inputs/](wannierization/inputs/si.win). Four Wannierization configurations share identical `4 × 4 × 4` matrices, `initialization = "amn"`, and solver controls (`z_mix_ratio = 0.5`, `u_mix_ratio = 1.0`, `dis_conv_tol = 1e-10`, `conv_tol = 1e-10`, `num_dump_cycles = 0`):

### Input configurations

| Route | Wannierization input | Band input | Window specification |
| --- | --- | --- | --- |
| Standard (wide) | [si_standard_wide.toml](wannierization/si_standard_wide.toml) | [si_standard_wide_bands.toml](inputs/si_standard_wide_bands.toml) | $`E_{\mathrm{out}}=[-7, 25]`$ eV, $`E_{\mathrm{froz}}=[-7, 6.5]`$ eV |
| Standard (manual) | [si_standard_manual.toml](wannierization/si_standard_manual.toml) | [si_standard_manual_bands.toml](inputs/si_standard_manual_bands.toml) | $`E_{\mathrm{out}}=[-7, 17]`$ eV, $`E_{\mathrm{froz}}=[-7, 10.0]`$ eV |
| PDWF (manual) | [si_pdwf_manual.toml](wannierization/si_pdwf_manual.toml) | [si_pdwf_manual_bands.toml](inputs/si_pdwf_manual_bands.toml) | `dis_proj_min = 0.05`, `dis_proj_max = 0.75` |
| PDWF (auto Otsu) | [si_pdwf_auto.toml](wannierization/si_pdwf_auto.toml) | [si_pdwf_auto_bands.toml](inputs/si_pdwf_auto_bands.toml) | `dis_proj_auto = true` → `(0.328125, 0.734375)` |

### Spread and band-error comparison

| Route | $`\Omega_I`$ (Å²) | $`\widetilde{\Omega}`$ (Å²) | $`\Omega`$ (Å²) | Valence RMS (meV) | $`E \le E_{\mathrm{VBM}}+2`$ eV RMS (meV) | $`E \le E_{\mathrm{VBM}}+4`$ eV RMS (meV) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Standard (wide) | 8.409 | 1.521 | 9.930 | 55.7 | 772.8 | 871.3 |
| Standard (manual) | 12.118 | 7.091 | 19.209 | 74.5 | 87.5 | 158.0 |
| PDWF (manual) | 12.063 | 6.707 | 18.770 | 86.3 | 178.5 | 267.2 |
| PDWF (auto Otsu) | 13.312 | 10.424 | 23.736 | 90.7 | 112.0 | 133.1 |

For the automatic PDWF route, three-class multi-Otsu over 54 occupied bins (out of 256) yields `dis_proj_min = 0.328125` and `dis_proj_max = 0.734375` (between-class variance `0.160304`), excluding 494 low-projectability states and freezing 422 high-projectability states across the 64 k-points ($`8 \le |O_{\mathbf{k}}| \le 10`$, $`6 \le |F_{\mathbf{k}}| \le 8`$).

## Run

### 1. Run ordinary PDWF Wannierization and replay `effective_config.toml`

From the repository root, with `WN_SOURCE` pointing to your WannierNLQG 1.3 directory:

```bash
export WN_SOURCE=/path/to/WannierNLQG-v1.3.0
mkdir -p .runtime/ch19-pdwf-work/results
cp -r examples/19_pdwf_disentanglement/wannierization/inputs .runtime/ch19-pdwf-work/inputs
cp examples/19_pdwf_disentanglement/wannierization/si_pdwf_auto.toml .runtime/ch19-pdwf-work/si_pdwf_auto.toml
julia --project=.runtime/env "$WN_SOURCE/scripts/wanniernlqg.jl" check .runtime/ch19-pdwf-work/si_pdwf_auto.toml
julia --project=.runtime/env "$WN_SOURCE/scripts/wanniernlqg.jl" run .runtime/ch19-pdwf-work/si_pdwf_auto.toml --records .runtime/ch19-pdwf-records
```

Inspect `.runtime/ch19-pdwf-records/effective_config.toml` (a portable copy of the recorded output is stored in [si_pdwf_auto_effective_config.toml](data/si_pdwf_auto_effective_config.toml)). Under `[windows]`, `dis_proj_auto` is replaced by the exact resolved thresholds `dis_proj_min = 0.328125` and `dis_proj_max = 0.734375`. Re-running that resolved file produces `0.0` maximum absolute difference in $`\Omega_I`$, individual Wannier spreads, and Wannier centers.

### 2. Evaluate band structures along $`L`$–$`\Gamma`$–$`X`$–$`K`$–$`\Gamma`$

The four exported tight-binding models are saved in `data/` and can be evaluated directly via the standard tutorial runner:

```bash
julia --project=.runtime/env scripts/run_group.jl 19 --check
julia --project=.runtime/env scripts/run_group.jl 19 --case=si_pdwf_auto_bands --output=.runtime/ch19-bands-auto
julia --project=.runtime/env scripts/run_group.jl 19 --case=si_standard_wide_bands --output=.runtime/ch19-bands-wide
```

Other band inputs: [si_pdwf_manual_bands](inputs/si_pdwf_manual_bands.toml), [si_standard_manual_bands](inputs/si_standard_manual_bands.toml).

## Read the figures

These reference figures are rendered from saved WannierNLQG 1.3.0 outputs.

### Raw projectabilities and automatic three-class multi-Otsu partition

<a href="figures/si_pdwf_projectability_otsu.png"><img src="figures/si_pdwf_projectability_otsu.png" alt="Raw pre-Lowdin Si band projectabilities versus energy and three-class multi-Otsu threshold histogram" width="880"></a>

Valence bands (1–4) cluster tightly near $`p_{n\mathbf{k}} \approx 0.96\text{--}1.00`$, the lowest four conduction bands (5–8) span intermediate-to-high $`sp^3`$ projectability (0.17–0.98), and higher free-electron-like bands (9–16) carry predominantly low projectability. Without any energy window, three-class multi-Otsu places $`p_{\min} = 0.328125`$ and $`p_{\max} = 0.734375`$ cleanly between the three populations. [Original PNG](figures/si_pdwf_projectability_otsu.png) · [PDF](figures/si_pdwf_projectability_otsu.pdf).

### Interpolated band structures versus Quantum ESPRESSO DFT

<a href="figures/si_pdwf_band_comparison.png"><img src="figures/si_pdwf_band_comparison.png" alt="Band structure comparison along L-Gamma-X-K-Gamma for standard wide, standard manual, and automatic PDWF Si models against QE DFT" width="880"></a>

With a wide energy-only window (panel a), minimizing $`\Omega_I`$ mixes high-energy free-electron states into the conduction subspace, creating a 772.8 meV near-gap RMS distortion. Automatic PDWF (panel c) eliminates this hybridization with zero manual energy windows, lowering the $`E \le E_{\mathrm{VBM}} + 2`$ eV RMS error nearly sevenfold to 112.0 meV and achieving the lowest $`E \le E_{\mathrm{VBM}} + 4`$ eV RMS error (133.1 meV) of all four routes. [Original PNG](figures/si_pdwf_band_comparison.png) · [PDF](figures/si_pdwf_band_comparison.pdf).

### Spread decomposition and band-accuracy trade-off

<a href="figures/si_pdwf_spread_and_errors.png"><img src="figures/si_pdwf_spread_and_errors.png" alt="Wannier spread decomposition and band interpolation RMS errors across standard and PDWF routes" width="880"></a>

A smaller total spread $`\Omega`$ does not automatically indicate better near-gap band fidelity when a wide energy window sacrifices conduction-band character (`si_standard_wide` has the smallest $`\Omega = 9.93`$ Å² but the largest near-gap error). Projectability selection preserves physical $`sp^3`$ character across the gap automatically. [Original PNG](figures/si_pdwf_spread_and_errors.png) · [PDF](figures/si_pdwf_spread_and_errors.pdf).

## Redraw the examples

From the repository root, list, check, or redraw any figure into a new output directory without rerunning Wannierization:

```bash
python examples/19_pdwf_disentanglement/plot.py --list
python examples/19_pdwf_disentanglement/plot.py --check
python examples/19_pdwf_disentanglement/plot.py --figure=si_pdwf_projectability_otsu --output=.runtime/plot-ch19-otsu
python examples/19_pdwf_disentanglement/plot.py --figure=si_pdwf_band_comparison --output=.runtime/plot-ch19-bands
python examples/19_pdwf_disentanglement/plot.py --figure=si_pdwf_spread_and_errors --output=.runtime/plot-ch19-spread
```

## Physical and numerical limits

- **Coarse teaching mesh**: To keep the bundled open-source dataset compact (~5.2 MB uncompressed), this chapter uses a $`4\times 4\times 4`$ Monkhorst–Pack mesh (64 k-points), which leaves ~75–91 meV finite-mesh Fourier interpolation error even on the frozen valence bands. Production semiconductor models require denser meshes (e.g., $`6\times 6\times 6`$ to $`12\times 12\times 12`$) and independent mesh-convergence checks.
- **Pseudo-atomic projections**: Meaningful band projectabilities require physical atomic-orbital projections (for example, Quantum ESPRESSO atomic-orbital projection export with `atom_proj = .true.` using pseudopotentials carrying `<PP_PSWFC>` atomic wavefunctions, or native PAW projections). Analytic trial Gaussians or pseudopotentials without atomic wavefunctions do not yield physical PAO projectabilities.
- **SAWF distinction**: This chapter demonstrates ordinary-route PDWF (`mode = "ordinary"`). Symmetry-adapted PDWF (`mode = "symmetry_adapted"`) additionally requires native QE/VASP inputs and representation closure without automatic `band_block_labels` expansion.

[Reproducibility](reproduce.json)

## References

- J. Qiao, G. Pizzi, and N. Marzari, “Projectability disentanglement for accurate and automated electronic-structure Hamiltonians,” *npj Computational Materials* **9**, 208 (2023). [DOI](https://doi.org/10.1038/s41524-023-01146-w).
- I. Souza, N. Marzari, and D. Vanderbilt, “Maximally localized Wannier functions for entangled energy bands,” *Physical Review B* **65**, 035109 (2001). [DOI](https://doi.org/10.1103/PhysRevB.65.035109).
- N. Marzari, A. A. Mostofi, J. R. Yates, I. Souza, and D. Vanderbilt, “Maximally localized Wannier functions: Theory and applications,” *Reviews of Modern Physics* **84**, 1419–1475 (2012). [DOI](https://doi.org/10.1103/RevModPhys.84.1419).
