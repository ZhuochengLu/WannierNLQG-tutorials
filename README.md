# WannierNLQG Tutorials

These tutorials demonstrate band structures, optical and transport responses, spin Hall conductivity, quantum geometry, projectability-disentangled Wannier construction, and model and material workflows with WannierNLQG. Each chapter provides its own explanation, inputs, saved data, figures, and plotting scripts.

## Chapters

- 01 · [Band structure of GeS](examples/01_band_structure/README.md)
- 02 · [Integral charge responses](examples/02_integral_charge_responses/README.md)
- 03 · [Integral spin-current responses](examples/03_integral_spin_responses/README.md)
- 04 · [Momentum-resolved charge responses](examples/04_kslice_charge_responses/README.md)
- 05 · [Momentum-resolved spin-current responses](examples/05_kslice_spin_responses/README.md)
- 06 · [Pairwise quantum geometry](examples/06_qg_pairwise/README.md)
- 07 · [Momentum derivatives of quantum geometry](examples/07_qg_multipoles/README.md)
- 08 · [Shift vectors and quantum Hermitian connections](examples/08_shift_geometry/README.md)
- 09 · [Higher and Zeeman-weighted interband geometry](examples/09_higher_and_spin_geometry/README.md)
- 10 · [Second-harmonic generation in GeS](examples/10_second_harmonic_generation/README.md)
- 11 · [Orbital magnetization and linear response in Fe](examples/11_fe_oam_and_linear_response/README.md)
- 12 · [Fe Wannierization and band assessment](examples/12_fe_wannierization/README.md)
- 13 · [Haldane model and anomalous Hall conductance](examples/13_haldane_anomalous_hall/README.md)
- 14 · [Rice–Mele model and shift current](examples/14_rice_mele_shift_current/README.md)
- 15 · [Nonperiodic Dirac model and response limits](examples/15_nonperiodic_dirac_response/README.md)
- 16 · [Third-harmonic generation in monolayer graphene](examples/16_monolayer_graphene_thg/README.md)
- 17 · [Jerk current: model and material examples](examples/17_jerk_current/README.md)
- 18 · [DC and AC spin Hall conductivity](examples/18_spin_hall_conductivity/README.md)
- 19 · [Projectability-disentangled Wannier functions (PDWF)](examples/19_pdwf_disentanglement/README.md)

## Environment and execution

Julia 1.11 or later (or Julia 1.13.0) and WannierNLQG 1.3 are required. Select an existing WannierNLQG 1.3 source directory. The [software validation record](manifests/software_validation.json) identifies the sources used for the recorded tutorial calculations.

From the tutorial repository root, prepare the environment and run a self-contained example such as [Chapter 13 (Haldane model)](examples/13_haldane_anomalous_hall/README.md) or [Chapter 18 (Spin Hall conductivity)](examples/18_spin_hall_conductivity/README.md), neither of which requires the external GeS or Fe material data:

```bash
export WN_SOURCE=/path/to/WannierNLQG-v1.3.0
julia --project=. scripts/bootstrap.jl "$WN_SOURCE"
julia --project=.runtime/env scripts/run_group.jl 13 --check
julia --project=.runtime/env scripts/run_group.jl 13 --case=tb_topological --output=.runtime/haldane
```

Bootstrap creates a private environment in `.runtime/env` by default. Set `WANNIERNLQG_TUTORIAL_ENV` to choose another location; use that same location in the `--project` option of subsequent Julia commands. Choose a new output directory for a calculation.

With WannierNLQG 1.3, you can also query supported tasks and generate starter TOML configurations directly from the package CLI, optionally probing a model's metadata read-only with `--from-model`:

```bash
julia --project=.runtime/env "$WN_SOURCE/scripts/wanniernlqg.jl" list-tasks
julia --project=.runtime/env "$WN_SOURCE/scripts/wanniernlqg.jl" init .runtime/shc_template.toml --task SHC --sampling bz_mesh
julia --project=.runtime/env "$WN_SOURCE/scripts/wanniernlqg.jl" init .runtime/ges_shc.toml --task SHC,ACSHC --from-model /path/to/Materials/GeS/operators.h5
```

Material examples (Chapters 01–12 and the GeS cases in Chapter 17) require explicitly supplied GeS/Fe data; see the [material data guide](Materials/README.md). Missing data are reported as `UNAVAILABLE_INPUT`, without an automatic download or substitution of another model. Chapter 12 additionally requires user-supplied VASP inputs as described in its chapter; Chapter 19 bundles its compact open-source Quantum ESPRESSO diamond Si matrices directly inside the chapter directory.

## Plotting and checks

Plotting requires the Python dependencies in [requirements-plot.txt](requirements-plot.txt), plus system installations of Times New Roman, TeX/newtxtext/newtxmath/bm/textgreek, and Poppler. Fonts and TeX assets are not distributed with this package; there is no silent font or Mathtext fallback.

For example, list and check the available figures in [chapter 18](examples/18_spin_hall_conductivity/README.md), then draw one from saved data:

```bash
python examples/18_spin_hall_conductivity/plot.py --list
python examples/18_spin_hall_conductivity/plot.py --check
python examples/18_spin_hall_conductivity/plot.py --figure=bhz_shc_dc_plateaus --output=.runtime/shc-figure
```

`--figure` reads saved data without recomputing responses. Each chapter’s `reproduce.json` maps its inputs, data, and figures. Chapters use `plot_configs/` or dedicated reference scripts where applicable; shared runners and plotting styles are in `scripts/`, and model code is in `models/`.

To check the tutorial layout and current inputs:

```bash
python test/validate_layout.py
julia --project=.runtime/env test/current_inputs.jl .runtime/input-check
```

The ordinary suite contains 102 reference inputs and 72 smoke-test fixtures (174 total). Of these, 97 use the unified GeS/Fe material pairs; the other 77 do not require those external assets. The chapter-specific graphene THG valley replay and Wannierization workflows (Chapter 12 and Chapter 19) are separate workflow entries. See [checks](CHECKS.md) and [material case provenance](manifests/material_case_results.json) for recorded validation and execution identities.

## Material data and licenses

Tutorial code is licensed [GPL-2.0-only](LICENSE). The separately supplied unified GeS/Fe numerical model and operator data are licensed **CC BY 4.0** by **Zhuocheng Lu**. See [LICENSE_DATA.md](LICENSE_DATA.md) for the exact four-file scope, attribution and exclusions, and [DATA_CITATION.cff](DATA_CITATION.cff) for the data citation. Use [CITATION.cff](CITATION.cff) for the software citation. Third-party literature references are excluded from the material-data license; see [third-party attribution](THIRD_PARTY_REFERENCES.md).

The four scientific GeS/Fe files total 7,196,026,439 bytes and continue to be distributed unchanged through the versioned v1.2.0 release archives (`tutorial-data-1.2.0-GeS-model3.tar.gz` and `tutorial-data-1.2.0-Fe-model3.tar.gz`) so existing users do not need to re-download them. The two archives also include family-specific license and citation notices. See [asset identities and availability](Materials/ASSETS.md), the [distribution manifest](manifests/material_distribution.json), and the [material data guide](Materials/README.md) for acquisition, checksum verification, and installation.

Representative local GeS/Fe smoke responses and output reading and plotting have been checked with their recorded sources; these checks do not establish complete material, mesh, or full-spectrum convergence. Chapter 12’s unconverged Z, THG’s finite-domain, budget, and prescription limits, the recorded GeS jerk grid sensitivity, and the single-model / coarse-mesh teaching scopes of Chapters 18 and 19 remain relevant. See the individual chapters, [data provenance](DATA_PROVENANCE.md), and [release review](RELEASE_REVIEW.md) for details.
