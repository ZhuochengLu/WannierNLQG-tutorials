# WannierNLQG Tutorials v1.3.0

This release upgrades the tutorial collection to **WannierNLQG 1.3** and expands it from 17 to 19 chapters with complete workflows for DC/AC spin Hall conductivity and projectability-disentangled Wannier functions (PDWF).

## Highlights

- **Chapter 18 · DC and AC spin Hall conductivity (`SHC`/`SHCK`, `ACSHC`/`ACSHCK`)**: Demonstrates quantized and Rashba-modified DC spin Hall plateaus, AC photon-energy spectra, single-energy `SHCK`/`ACSHCK` momentum-resolved maps, six-operator `input_semantics = "complete_spin_velocity"` versus `"defined_finite_model"`, and $`M_x\mathcal{T}`$ magnetic point-group IBZ reduction with simultaneous $`\mathcal{T}`$-even (`i-type`) and $`\mathcal{T}`$-odd (`c-type`) channels on a self-contained 2D BHZ model.
- **Chapter 19 · Projectability-disentangled Wannier functions (PDWF)**: Demonstrates ordinary-route PDWF (`initialization = "amn"`, `dis_proj_auto = true`) on a self-contained open-source Quantum ESPRESSO 7.6 diamond Si dataset (`4 × 4 × 4` mesh, 5.2 MB uncompressed), comparing raw pre-Löwdin projectabilities, deterministic three-class multi-Otsu thresholds, bit-exact `0.0` `effective_config.toml` replay, Wannier spreads, and band interpolation against standard energy-window disentanglement.
- **WannierNLQG 1.3 compatibility**: Updates `Project.toml` (`WannierNLQG = "1.3"`), `scripts/bootstrap.jl`, and Chapter 12's native Fe Wannierization template (`num_dump_cycles = 0` for terminal-only checkpoints); audits all 17 existing chapters against v1.3.0's single-energy `KSlice` and filename contracts with zero required recomputation of existing saved tables.
- **CLI workflow onboarding**: Adds WannierNLQG 1.3 `list-tasks`, `init`, and read-only `--from-model` quickstart examples to the root [README](README.md) and documents that the published v1.2.0 `Materials/GeS/operators.h5` bundle already carries all six spin-velocity operators (while `Materials/Fe/operators.h5` is orbital-only).

## Getting started

Use this release with **WannierNLQG 1.3** (Julia 1.11 or later, or Julia 1.13.0). Follow the [repository instructions](README.md) to set up the tutorial environment and run an example.

The Fe and GeS material examples (Chapters 01–12 and the GeS cases in Chapter 17) continue to reuse the unchanged versioned **v1.2.0** release archives ([`tutorial-data-1.2.0-GeS-model3.tar.gz`](https://github.com/ZhuochengLu/WannierNLQG-tutorials/releases/download/v1.2.0/tutorial-data-1.2.0-GeS-model3.tar.gz) and [`tutorial-data-1.2.0-Fe-model3.tar.gz`](https://github.com/ZhuochengLu/WannierNLQG-tutorials/releases/download/v1.2.0/tutorial-data-1.2.0-Fe-model3.tar.gz)) so existing users do not need to re-download the 350 MB material assets. Chapters 13–19 require no external GeS/Fe download; Chapter 19 bundles its compact open-source QE diamond Si matrices directly inside the chapter directory. See [Materials/README.md](Materials/README.md) and [Materials/ASSETS.md](Materials/ASSETS.md) for acquisition, installation, and checksum verification.

The unified GeS/Fe numerical datasets remain licensed [CC BY 4.0](LICENSE_DATA.md) with data attribution to **Zhuocheng Lu**. Tutorial code remains [GPL-2.0-only](LICENSE); [third-party literature references](THIRD_PARTY_REFERENCES.md) are outside the material-data license.

## Notes on the examples

- **Chapter 18 (BHZ spin Hall model)**: `input_semantics = "defined_finite_model"` applies only to closed tight-binding models; ab initio Wannier models require all six spin-velocity operators (`input_semantics = "complete_spin_velocity"`), and AC peak amplitudes depend on broadening and k-mesh density.
- **Chapter 19 (diamond Si PDWF)**: Uses a compact `4 × 4 × 4` teaching mesh (64 k-points) to keep the bundled open-source dataset lightweight, leaving ~75–91 meV finite-mesh Fourier interpolation error even on frozen valence bands; production semiconductor models require denser k-meshes and mesh-convergence checks.
- **Retained v1.2.0 limits**: Chapter 12's recorded Fe Wannierization Z stage did not reach tolerance and remains unqualified; Chapter 16's graphene THG example retains its finite valley domain, budget terminations, and prescription disclosures; and Chapter 17's GeS jerk-current `xxxx` channel retains its measured grid sensitivity.

See the [individual tutorials](README.md#chapters), [data provenance](DATA_PROVENANCE.md), [checks](CHECKS.md), and [release review](RELEASE_REVIEW.md) for calculation details, references, and checksums.
