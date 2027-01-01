# Tutorials 1.3.0: release review

This review records the verified local release candidate for **WannierNLQG Tutorials 1.3.0** (`19` chapters, `174` ordinary inputs: `102` reference and `72` smoke; `69` selected figure recipes) while retaining the archived **1.2.0** GeS/Fe material and licensing evidence unchanged.

## Tutorials 1.3.0 candidate checks

| Item | Actual status | Scope and evidence |
| --- | --- | --- |
| Software compatibility (`WannierNLQG 1.3.0`) | PASS | Final verification bound to published R4 public release archive (`sha256 = 3121ffd969ca704b010b34fdad17759d044c78276a7a0126d0aeb0ba158fec7c`, `release_tree_sha256 = 5e4314065526c32057cfaaf787f5e15fbf63072a04d20cc04d4a3c3f3b5fb82f`, `source_manifest_sha256 = 1903d8062a2742f8ef904cb46263605c1f2e4914d06919c59d4020810235850d`, public commit `77845e132c98ec8371e8759caa2ef7ac3ee3f9b3`, GitHub Release `https://github.com/ZhuochengLu/WannierNLQG/releases/tag/v1.3.0`, CI Run `53002842128` 10/10 PASS, `tag-release-gate` Run `53071645722` PASS); preserves the full `dad50c1f → 32b49b35 → 3121ffd9` audit chain from the original Ch 18/19 calculation archive (`dad50c1f6dcaead0c8ac9daf217c2fca71b0435adb98855c0b849ea14925779a`, `source_manifest_sha256 = e29b1caadc5b51d88f80937374d1ff6f9643ac49b32ee02590c3e112174aec6b`) via sealed `32b49b35...` (`source_manifest_sha256 = 943e32caa64f400a3efeda8a9f763ae1f9f3e4f69870d940da066a68432a9bb9`) to published R4 `3121ffd9...`, with zero physics, numerical, public API, or output-schema changes. `Project.toml` and `scripts/bootstrap.jl` upgraded to `1.3`; Chapter 12 `fe_native_ordinary.toml` updated to `num_dump_cycles = 0` without altering recorded v1.2.0 evidence. |
| Existing 17 chapters | PASS (no recomputation required) | All 154 pre-existing ordinary inputs resolve cleanly on WannierNLQG 1.3.0 (re-confirmed on `32b49b35...` and published R4 `3121ffd9...`); none use multi-energy `KSlice` axes or `AHCK`/`LORK` slices. |
| Chapter 18 (DC & AC spin Hall conductivity) | PASS | 9 reference inputs, 6 smoke fixtures, 4 Times/LaTeX 600-dpi PNG/PDF figures visually inspected; generated on immutable `dad50c1f...` and smoke re-verified on `32b49b35...` and published R4 `3121ffd9...` (`bhz_magnetic_6op_ibz` `SMALL_RUN` PASS + 6/6 smoke checks PASS). QSH clean plateau `+2.0000000012`, trivial `-1.81e-14`, Rashba analytic error `1.06e-9`, closed 6-op vs finite diff `1.36e-20`, and $`M_x\mathcal{T}`$ IBZ vs full-BZ diff `5.42e-20` (DC) and `1.63e-19` (AC) in $`(\hbar/2e)\,\mathrm{S}`$. |
| Chapter 19 (Ordinary PDWF on diamond Si) | PASS | Bundled open-source QE 7.6 diamond Si (`4 × 4 × 4`, 5.2 MB uncompressed, zero VASP files); all 4 Wannierization routes `COMPLETED` on `dad50c1f...` and smoke re-verified on `32b49b35...` and published R4 `3121ffd9...` (`si_pdwf_auto_bands` `SMALL_RUN` PASS + `test/smoke.jl` PASS); 3-class multi-Otsu resolved `(0.328125, 0.734375)` with `0.0` `effective_config.toml` replay drift; `initialization = "random"` failed fast with `PROJECTABILITY_INPUT_PRECONDITION`; 3 Times/LaTeX 600-dpi PNG/PDF figures visually inspected. |
| Layout, Python tests, and Julia smoke | PASS | `test/validate_layout.py` (`chapters=19 inputs=174 selected_recipes=69`), 33/33 Python unit tests, Ch 18/19 `plot.py --list/--check/--figure`, plus isolated Julia 1.13.0 runs against both `32b49b35...` and published R4 `3121ffd9...` (`Pkg.precompile(; strict=true)`, `ΔSwapouts = 0`): `test/current_inputs.jl --run` (174/174 resolved, Ch 13–19 7/7 `SMALL_RUN` PASS) and `test/smoke.jl` (29 self-contained PASS, 43 external material `UNAVAILABLE_INPUT`). |
| v1.2.0 GeS/Fe external release assets | REUSED UNCHANGED | Both published v1.2.0 archives (`351,451,536` bytes total, four scientific files `7,196,026,439` bytes) remain bit-identical and reused without re-upload; no new external release archive added for v1.3.0. |
| Software/data CFF | PASS | `CITATION.cff` updated to `1.3.0` (`cff-version: 1.2.0`); `DATA_CITATION.cff` and `LICENSE_DATA.md` preserved unchanged. |
| Remote push, tag, GitHub Release | NOT RUN | Local candidate prepared for user review prior to synchronized dual-repository publication. |

## Archived Tutorials 1.2.0 GeS/Fe material & scientific review

The following v1.2.0 review records remain valid and unmodified for the unchanged GeS/Fe payload and Chapters 01–17:

| Item | Recorded v1.2.0 status | Scope and evidence |
| --- | --- | --- |
| Unified GeS/Fe models | PASS | Exactly four format 3.0 files, 7,196,026,439 bytes; the 97 material inputs use one pair per material. [Requirements](manifests/material_requirements.json). |
| Data authority, license and credit | APPLIED | CC BY 4.0, Zhuocheng Lu; tutorial code remains GPL-2.0-only. [License](LICENSE_DATA.md), [data citation](DATA_CITATION.cff). |
| Licensed archives and installation | PASS | Two archives total 351,451,536 bytes; verified in [Assets](Materials/ASSETS.md) and [licensing evidence](manifests/material_licensing420.json). |
| Complete reader and representative smoke | RETAINED | GeS (55 components / 11 classes, including all six spin-velocity operators) and Fe (31 components / 7 orbital classes) reader checks and representative smoke runs recorded in [release_preparation414.json](manifests/release_preparation414.json) and [installed_material_smoke419.json](manifests/installed_material_smoke419.json). |
| THG third-party curve | APPROVED HANDLING APPLIED | 122-point PDF-vector digitization, Fig. 3(a), attributed and excluded from the GeS/Fe CC BY 4.0 grant. [Notice](THIRD_PARTY_REFERENCES.md). |

## Retained scientific boundaries

- **Chapter 18**: `input_semantics = "defined_finite_model"` applies strictly to closed tight-binding models; ab initio Wannier models require six-operator `input_semantics = "complete_spin_velocity"`, and AC peak amplitudes depend on broadening and k-mesh density.
- **Chapter 19**: Uses a compact `4 × 4 × 4` teaching mesh (~75–91 meV finite-mesh Fourier interpolation error even on frozen valence bands); production semiconductor models require denser meshes. Covers ordinary-route PDWF only.
- **Retained v1.2.0 limits**: Chapter 12's recorded Fe Wannierization Z stage did not reach tolerance and remains unqualified; Chapter 16's graphene THG retains its finite six-valley domain, budget terminations, and broadening-prescription disclosures; and Chapter 17's GeS jerk `xxxx` channel retains its measured grid sensitivity (8.5641% for 200→300 and 2.2713% for 300→400, [jerk_grid_review414.json](manifests/jerk_grid_review414.json)).

See [CHECKS.md](CHECKS.md), [DATA_PROVENANCE.md](DATA_PROVENANCE.md), [RELEASE_NOTES.md](RELEASE_NOTES.md), and [software_validation.json](manifests/software_validation.json) for complete source identities and hashes.
