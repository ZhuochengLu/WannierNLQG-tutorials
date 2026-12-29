# 18 · DC and AC spin Hall conductivity

## In this tutorial

- Compute DC chemical-potential scans (`SHC`) and AC photon-energy spectra (`ACSHC`) on a self-contained four-band 2D quantum spin Hall (QSH) Bernevig–Hughes–Zhang (BHZ) tight-binding model.
- Inspect single-energy momentum-resolved k-slices (`SHCK` and `ACSHCK`) following WannierNLQG 1.3's unified single-energy `KSlice` contract.
- Contrast `input_semantics = "defined_finite_model"` against the full six-operator `input_semantics = "complete_spin_velocity"` formulation (`hamiltonian`, `position`, `spin`, `spin_times_hamiltonian`, `spin_times_position`, `spin_times_hamiltonian_position`).
- Demonstrate magnetic point-group IBZ reduction ($`M_x\mathcal{T}`$) with simultaneous $`\mathcal{T}`$-even (`i-type`) and $`\mathcal{T}`$-odd (`c-type`) spin Hall channels, and check which published tutorial material bundles provide the full six-operator set.

## Physics and model

The Kubo–Bastin spin Hall conductivity tensor $`\sigma_{\alpha\beta}^{\gamma}(\omega)`$ describes the linear spin current $`J_\alpha^\gamma`$ with spin polarization $`\gamma`$ flowing along direction $`\alpha`$ in response to an electric field $`E_\beta`$ at photon energy $`\hbar\omega`$. Note the tensor index convention: the linear SHC triplet `[α, β, γ]` places the spin-polarization axis `γ` in the third slot (for example, `yxz` denotes $`\sigma_{yx}^{z}`$), in contrast to the fourth-rank nonlinear spin-photocurrent convention `[a, s, b, c]` in Chapters 03 and 05 where the spin index sits in the second slot.

In WannierNLQG 1.3, the physical spin-velocity operator is symmetrized as

```math
\hat{j}_\alpha^\gamma = \frac{1}{2}\left\{\hat{s}^\gamma, \hat{v}_\alpha\right\},
\qquad
\hat{s}^\gamma = \frac{\hbar}{2}\hat{\sigma}^\gamma,
```

and the conductivity is evaluated in the Wannier or tight-binding gauge following Qiao et al., *Phys. Rev. B* **98**, 214402 (2018), and Ryoo, Park, & Souza, *Phys. Rev. B* **99**, 235113 (2019).

- **`input_semantics = "complete_spin_velocity"` (default)**: evaluates the full gauge-covariant spin-velocity matrix elements from all six real-space operators (`hamiltonian`, `position`, `spin`, `spin_times_hamiltonian`, `spin_times_position`, `spin_times_hamiltonian_position`), retaining external-band $`sHu`$ and $`sIu`$ completion terms.
- **`input_semantics = "defined_finite_model"`**: closes the Hilbert space strictly inside the declared finite tight-binding basis using only `hamiltonian`, `position`, and `spin`. When external-band completion vanishes, both semantics agree to machine precision; when external-band coupling is present, `input_semantics = "complete_spin_velocity"` captures the additional inter-subspace contribution.

Integral outputs use dimension-dependent SI units: $`(\hbar/2e)\,\mathrm{S\cdot m}`$ in 1D, $`(\hbar/2e)\,\mathrm{S}`$ in 2D, and $`(\hbar/2e)\,\mathrm{S/m}`$ in 3D. For a 2D slab of cell height $`L_z`$, $`\sigma^{\mathrm{2D}} = L_z \sigma^{\mathrm{3D}}`$; in 3D bulk, $`1\,(\hbar/e)(\Omega\cdot\mathrm{cm})^{-1} = 200\,(\hbar/2e)\,\mathrm{S/m}`$. For a 2D model (`spatial_dimension = 2`), the out-of-plane spin polarization index $`\gamma = 3`$ remains independently available alongside the two in-plane spatial indices $`\alpha, \beta \in \{x, y\}`$.

This chapter uses the self-contained 2D four-band BHZ model in [BHZSpinHallModel.jl](../../models/bhz_shc/BHZSpinHallModel.jl) on a square lattice ($`a = 4.0`$ Å, auxiliary height $`L_z = 10.0`$ Å) in the $`(s_\uparrow, p_\uparrow, s_\downarrow, p_\downarrow)`$ basis:

```math
\begin{aligned}
H(\mathbf{k}) &= \sin(k_x a)\,\sigma_z\tau_x + \sin(k_y a)\,\sigma_0\tau_y
+ \left[\cos(k_x a) + \cos(k_y a) - M\right]\sigma_0\tau_z \\
&\quad + \lambda_R\left[\sin(k_y a)\,\sigma_x\tau_x - \sin(k_x a)\,\sigma_y\tau_x\right]
+ b_z\,\sigma_z\tau_0 + t_x\cos(k_x a)\,\sigma_0\tau_0.
\end{aligned}
```

- **QSH phase ($`M = 1.0`$, $`\lambda_R = b_z = t_x = 0`$)**: $`s_z`$-conserving topological insulator with bulk gap $`2\Delta = 2.0`$ eV and quantized DC spin Hall plateau $`\sigma_{xy}^{z} = +2\,(\hbar/2e)(e^2/h)`$ across $`\mu \in (-1, 1)`$ eV.
- **Trivial phase ($`M = 2.5`$, $`\lambda_R = b_z = t_x = 0`$)**: band-uninverted insulator with $`\sigma_{xy}^{z}(\mu=0) = 0`$.
- **Spin-mixing Rashba phase ($`M = 1.0`$, $`\lambda_R = 0.4`$)**: breaks $`s_z`$ conservation while preserving $`\mathcal{T}`$, reducing the exact clean-limit plateau to $`\sigma_{xy}^{z}(\mu=0) = \frac{2}{1+\lambda_R^2}\,(\hbar/2e)(e^2/h) \approx 1.724138\,(\hbar/2e)(e^2/h)`$.
- **Magnetic six-operator phase ($`M = 1.1`$, $`\lambda_R = 0.4`$, $`b_z = 0.35`$, $`t_x = 0.2`$)**: breaks $`\mathcal{T}`$ while preserving the antiunitary mirror-time-reversal symmetry $`M_x\mathcal{T}`$ (generated in [bhz_magnetic_6op_mxt_symmetry.json](inputs/bhz_magnetic_6op_mxt_symmetry.json)). Both the $`\mathcal{T}`$-even (`i-type`) transverse components ($`\sigma_{xy}^z, \sigma_{yx}^z`$) and the $`\mathcal{T}`$-odd (`c-type`) longitudinal components ($`\sigma_{xx}^z, \sigma_{yy}^z`$) are symmetry-allowed and simultaneously nonzero. Adding an $`M_x\mathcal{T}`$-covariant external-band coupling ($`\delta(\sigma H r)_{y,z} = 0.22\,\sigma_0 \otimes i\tau_y`$) directly demonstrates the physical shift captured by `input_semantics = "complete_spin_velocity"`.

## Parameters

No external material files are needed for the BHZ examples.

| Case | Model identity | Semantics & symmetry | Sampling | Scan / energy |
| --- | --- | --- | --- | --- |
| `bhz_qsh_dc` | `bhz_shc/qsh` | `defined_finite_model`, full BZ | `BZMesh [81, 81]` (2D) | $`\mu \in [-3, 3]`$ eV (121 pts), $`T=0`$ K, $`\eta=0`$ |
| `bhz_trivial_dc` | `bhz_shc/trivial` | `defined_finite_model`, full BZ | `BZMesh [81, 81]` (2D) | $`\mu \in [-3, 3]`$ eV (121 pts), $`T=0`$ K, $`\eta=0`$ |
| `bhz_rashba_dc` | `bhz_shc/rashba` | `defined_finite_model`, full BZ | `BZMesh [81, 81]` (2D) | $`\mu \in [-3, 3]`$ eV (121 pts), $`T=0`$ K, $`\eta=0`$ |
| `bhz_qsh_ac` | `bhz_shc/qsh` | `defined_finite_model`, full BZ | `BZMesh [81, 81]` (2D) | $`\hbar\omega \in [0, 6]`$ eV (121 pts), $`\mu=0`$, $`\eta=0.08`$ eV |
| `bhz_qsh_shck` | `bhz_shc/qsh` | `defined_finite_model`, single-energy slice | `KSlice [81, 81]` (2D) | $`\mu = 0.0`$ eV, component `(1, 2, 3)` (`xyz`) |
| `bhz_qsh_acshck` | `bhz_shc/qsh` | `defined_finite_model`, single-energy slice | `KSlice [81, 81]` (2D) | $`\hbar\omega = 2.4`$ eV, $`\mu=0`$, $`\eta=0.08`$ eV, component `xyz` |
| `bhz_magnetic_finite_full` | `bhz_shc/magnetic` | `defined_finite_model`, full BZ | `BZMesh [48, 48]` (2D) | DC $`\mu\in[-2,2]`$ eV & AC $`\hbar\omega\in[0,5]`$ eV, $`T=300`$ K, $`\eta=0.12`$ eV |
| `bhz_magnetic_6op_full` | `bhz_shc/magnetic_6op` | `complete_spin_velocity`, full BZ | `BZMesh [48, 48]` (2D) | Same DC & AC scans with explicit 6-operator completion |
| `bhz_magnetic_6op_ibz` | `bhz_shc/magnetic_6op` | `complete_spin_velocity`, $`M_x\mathcal{T}`$ IBZ | `BZMesh [48, 48]` (2D) | Same DC & AC scans using reduced $`M_x\mathcal{T}`$ IBZ orbits |

## Run

From the repository root, check all Chapter 18 inputs and run any reference case:

```bash
julia --project=.runtime/env scripts/run_group.jl 18 --check
julia --project=.runtime/env scripts/run_group.jl 18 --case=bhz_qsh_dc --output=.runtime/ch18-qsh-dc
julia --project=.runtime/env scripts/run_group.jl 18 --case=bhz_magnetic_6op_ibz --output=.runtime/ch18-mag-ibz
```

Other reference inputs: [bhz_trivial_dc](inputs/bhz_trivial_dc.toml), [bhz_rashba_dc](inputs/bhz_rashba_dc.toml), [bhz_qsh_ac](inputs/bhz_qsh_ac.toml), [bhz_qsh_shck](inputs/bhz_qsh_shck.toml), [bhz_qsh_acshck](inputs/bhz_qsh_acshck.toml), [bhz_magnetic_finite_full](inputs/bhz_magnetic_finite_full.toml), [bhz_magnetic_6op_full](inputs/bhz_magnetic_6op_full.toml).

### Operator inventory of the published GeS and Fe material assets

If you have installed the unified v1.2.0 material bundles ([material data guide](../../Materials/README.md)):

- **`Materials/GeS/operators.h5`** (55 components across 11 operator classes) **already contains all six spin-velocity operators** (`hamiltonian`, `position`, `spin`, `spin_times_hamiltonian`, `spin_times_position`, `spin_times_hamiltonian_position`), so it supports `input_semantics = "complete_spin_velocity"` for `SHC` and `ACSHC` directly. You can generate a starter TOML with WannierNLQG 1.3's CLI:

  ```bash
  julia --project=.runtime/env "$WN_SOURCE/scripts/wanniernlqg.jl" init .runtime/ges_shc.toml --task SHC,ACSHC --from-model /path/to/Materials/GeS/operators.h5
  ```

- **`Materials/Fe/operators.h5`** (31 components across 7 operator classes) is an orbital-only bundle without spin operators (`spin` and `spin_times_*` are absent), so spin Hall tasks fail fast on that asset unless spin operators are constructed from spinor DFT inputs.

## Read the figures

These reference figures are rendered from saved WannierNLQG 1.3.0 calculation outputs.

### DC spin Hall plateaus and BHZ band dispersions

<a href="figures/bhz_shc_dc_plateaus.png"><img src="figures/bhz_shc_dc_plateaus.png" alt="2D BHZ band dispersions and DC spin Hall conductivity plateaus for QSH, Rashba, and trivial phases" width="880"></a>

In the clean insulating gap $`\mu \in (-1, 1)`$ eV, the $`s_z`$-conserving QSH phase exhibits the exact quantized plateau $`\sigma_{xy}^{z} = +2\,(\hbar/2e)(e^2/h)`$, the trivial phase vanishes, and turning on Rashba spin-orbit coupling ($`\lambda_R = 0.4`$) lowers the plateau smoothly to the analytic value $`2/(1+\lambda_R^2) \approx 1.724138\,(\hbar/2e)(e^2/h)`$. [Original PNG](figures/bhz_shc_dc_plateaus.png) · [PDF](figures/bhz_shc_dc_plateaus.pdf).

### AC spin Hall photon-energy spectrum

<a href="figures/bhz_shc_ac_spectrum.png"><img src="figures/bhz_shc_ac_spectrum.png" alt="Real and imaginary AC spin Hall conductivity versus photon energy for the 2D QSH BHZ model" width="680"></a>

The real part approaches the quantized DC plateau as $`\hbar\omega \to 0`$ (modified slightly by finite broadening $`\eta = 0.08`$ eV), while the imaginary absorptive part turns on sharply at the direct optical gap $`2\Delta = 2.0`$ eV. [Original PNG](figures/bhz_shc_ac_spectrum.png) · [PDF](figures/bhz_shc_ac_spectrum.pdf).

### Single-energy `SHCK` and `ACSHCK` momentum-resolved maps

<a href="figures/bhz_shc_kslice_maps.png"><img src="figures/bhz_shc_kslice_maps.png" alt="Momentum-resolved SHCK integrand at mu=0 and ACSHCK imaginary resonance contour at 2.4 eV" width="880"></a>

Both slices follow the single-energy `KSlice` contract: `SHCK` resolves the smooth Berry-like spin-curvature distribution centered along the minimal-gap cross in the 2D Brillouin zone, while `ACSHCK` at $`\hbar\omega = 2.4\text{ eV} > 2\Delta`$ concentrates sharply along the interband optical resonance contour where $`E_c(\mathbf{k}) - E_v(\mathbf{k}) = 2.4`$ eV. [Original PNG](figures/bhz_shc_kslice_maps.png) · [PDF](figures/bhz_shc_kslice_maps.pdf).

### Six-operator completion and magnetic $`M_x\mathcal{T}`$ dual-channel IBZ reduction

<a href="figures/bhz_magnetic_6op_dual_channel.png"><img src="figures/bhz_magnetic_6op_dual_channel.png" alt="Comparison of defined_finite_model versus six-operator complete_spin_velocity and M_x*T IBZ reduction for i-type and c-type DC and AC spin Hall channels" width="880"></a>

For the $`M_x\mathcal{T}`$-invariant magnetic BHZ model, both the $`\mathcal{T}`$-even (`i-type`) component $`\sigma_{yx}^z`$ and the $`\mathcal{T}`$-odd (`c-type`) component $`\sigma_{yy}^z`$ are finite across DC and AC scans. The external-band $`sHu/sIu`$ term shifts the `input_semantics = "complete_spin_velocity"` response relative to `input_semantics = "defined_finite_model"`, while $`M_x\mathcal{T}`$ IBZ orbit reduction reproduces the full-BZ six-operator calculation to machine precision (maximum absolute difference $`< 10^{-18}\,(\hbar/2e)\,\mathrm{S}`$). [Original PNG](figures/bhz_magnetic_6op_dual_channel.png) · [PDF](figures/bhz_magnetic_6op_dual_channel.pdf).

## Redraw the examples

From the repository root, list, check, or redraw any figure into a new output directory without recomputing responses:

```bash
python examples/18_spin_hall_conductivity/plot.py --list
python examples/18_spin_hall_conductivity/plot.py --check
python examples/18_spin_hall_conductivity/plot.py --figure=bhz_shc_dc_plateaus --output=.runtime/plot-ch18-dc
python examples/18_spin_hall_conductivity/plot.py --figure=bhz_shc_ac_spectrum --output=.runtime/plot-ch18-ac
python examples/18_spin_hall_conductivity/plot.py --figure=bhz_shc_kslice_maps --output=.runtime/plot-ch18-kslice
python examples/18_spin_hall_conductivity/plot.py --figure=bhz_magnetic_6op_dual_channel --output=.runtime/plot-ch18-6op
```

## Physical and numerical limits

- `input_semantics = "defined_finite_model"` is exact only for a self-contained tight-binding Hamiltonian whose Hilbert space is closed. For ab initio Wannier models truncated from a larger DFT manifold, use `input_semantics = "complete_spin_velocity"` with all six operators to include external-band contributions.
- AC spectra require a finite positive broadening $`\eta > 0`$; peak heights near band edges and van Hove singularities depend sensitively on both $`\eta`$ and k-mesh density.
- Magnetic IBZ reduction requires model-bound symmetry operations verified against the actual operators and grid; check `response_symmetry_summary.json` for orbit counts and channel classifications.

[Reproducibility](reproduce.json)

## References

- J. Qiao, J. Zhou, Z. Yuan, and W. Zhao, “Calculation of intrinsic spin Hall conductivity by Wannier interpolation,” *Physical Review B* **98**, 214402 (2018). [DOI](https://doi.org/10.1103/PhysRevB.98.214402).
- J. H. Ryoo, C.-H. Park, and I. Souza, “Computation of intrinsic spin Hall conductivities from first principles using maximally localized Wannier functions,” *Physical Review B* **99**, 235113 (2019). [DOI](https://doi.org/10.1103/PhysRevB.99.235113).
- B. A. Bernevig, T. L. Hughes, and S.-C. Zhang, “Quantum spin Hall effect and topological phase transition in HgTe quantum wells,” *Science* **314**, 1757–1761 (2006). [DOI](https://doi.org/10.1126/science.1133734).
