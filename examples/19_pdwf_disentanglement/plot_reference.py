#!/usr/bin/env python3
"""Render Chapter 19 (Projectability-Disentangled Wannier Functions) figures from saved data."""
from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def apply_legend(ax, *, loc: str = "best", framed: bool = False, fontsize: float = 9.5, ncol: int = 1):
    """Apply nlqg_figure.py legend styling (frameless in whitespace; thin gray frame over curves/shading)."""
    if not framed:
        return ax.legend(loc=loc, fontsize=fontsize, ncol=ncol, frameon=False)
    leg = ax.legend(loc=loc, fontsize=fontsize, ncol=ncol, frameon=True, fancybox=True, framealpha=0.92)
    frame = leg.get_frame()
    frame.set_facecolor("white")
    frame.set_edgecolor("0.25")
    frame.set_linewidth(0.8)
    return leg


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument(
        "--figure",
        choices=[
            "si_pdwf_projectability_otsu",
            "si_pdwf_band_comparison",
            "si_pdwf_spread_and_errors",
        ],
    )
    args = parser.parse_args()
    out = args.output.resolve()
    if out.exists():
        raise ValueError("fresh output directory required")
    out.mkdir(parents=True)

    spec = importlib.util.spec_from_file_location("nlqg_style", ROOT / "scripts/plot_support/nlqg_figure.py")
    nf = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(nf)
    nf.configure_profile()

    import matplotlib.pyplot as plt
    import numpy as np

    chapter = ROOT / "examples/19_pdwf_disentanglement"
    data_dir = chapter / "data"
    sources: dict[str, str] = {}
    rendered: list[str] = []

    def track(rel: str) -> Path:
        p = data_dir / rel
        sources[os.path.relpath(p, ROOT)] = hashlib.sha256(p.read_bytes()).hexdigest()
        return p

    def save(fig, stem: str) -> None:
        fig.savefig(out / f"{stem}.png", dpi=600, bbox_inches="tight")
        fig.savefig(out / f"{stem}.pdf", bbox_inches="tight")
        plt.close(fig)
        rendered.append(stem)

    summary = json.loads(track("pdwf_comparison_summary.json").read_text(encoding="utf-8"))
    ef = float(summary["dft_vbm_ev"])
    pmin_auto = float(summary["effective_config_replay"]["resolved_dis_proj_min"])
    pmax_auto = float(summary["effective_config_replay"]["resolved_dis_proj_max"])

    # ------------------------------------------------------------------
    # Figure 1: Raw pre-Lowdin projectability vs energy + multi-Otsu 3-class histogram
    # ------------------------------------------------------------------
    if args.figure in (None, "si_pdwf_projectability_otsu"):
        proj = np.loadtxt(track("si_projectabilities.tsv"), comments="#")
        band_idx = proj[:, 1].astype(int)
        en_rel = proj[:, 2] - ef
        pvals = proj[:, 3]

        fig, (ax1, ax2) = plt.subplots(
            1, 2, figsize=(10.4, 4.45), gridspec_kw={"width_ratios": [1.3, 1.0]}, layout="constrained"
        )

        # (a) Projectability vs energy
        m_val = band_idx <= 4
        m_cond = (band_idx >= 5) & (band_idx <= 8)
        m_high = band_idx >= 9

        ax1.axvspan(0.0, pmin_auto, color="#D9534F", alpha=0.09, label=r"Excluded ($p < p_{\min}$)")
        ax1.axvspan(pmin_auto, pmax_auto, color="#F0AD4E", alpha=0.11, label=r"Disentangle ($p_{\min} \le p < p_{\max}$)")
        ax1.axvspan(pmax_auto, 1.05, color="#3CB371", alpha=0.11, label=r"Frozen ($p \ge p_{\max}$)")

        ax1.scatter(pvals[m_high], en_rel[m_high], s=14, color="#8C8C8C", alpha=0.65, marker="^", label="Higher bands ($9$--$16$)")
        ax1.scatter(pvals[m_cond], en_rel[m_cond], s=18, color="#FF7F24", alpha=0.82, marker="s", label="Lower conduction ($5$--$8$)")
        ax1.scatter(pvals[m_val], en_rel[m_val], s=20, color="#104E8B", alpha=0.88, marker="o", label="Valence ($1$--$4$)")

        ax1.axvline(pmin_auto, color="#B22222", lw=1.4, ls="--")
        ax1.axvline(pmax_auto, color="#2E8B57", lw=1.4, ls="--")
        ax1.axhline(0.0, color="0.45", lw=0.8, ls=":")
        ax1.text(pmin_auto + 0.015, 19.2, rf"$p_{{\min}}={pmin_auto:.4f}$", color="#B22222", fontsize=9.5, va="top")
        ax1.text(pmax_auto - 0.015, 19.2, rf"$p_{{\max}}={pmax_auto:.4f}$", color="#2E8B57", fontsize=9.5, ha="right", va="top")
        ax1.set_xlim(-0.02, 1.04)
        ax1.set_ylim(-13.2, 21.0)
        ax1.set_xlabel(r"Raw pre-L\"owdin projectability $p_{n\mathbf{k}}$")
        ax1.set_ylabel(r"$E_{n\mathbf{k}} - E_{\mathrm{VBM}}$ (eV)")
        ax1.set_title(r"(a) Band projectability on $4\times 4\times 4$ Si mesh")
        ax1.tick_params(which="both", direction="in", top=True, right=True)
        apply_legend(ax1, loc="lower left", framed=True, fontsize=9.5)

        # (b) Histogram & 3-class multi-Otsu split
        p_clamped = np.clip(pvals, 0.0, 1.0)
        bins = np.linspace(0.0, 1.0, 41)
        ax2.axvspan(0.0, pmin_auto, color="#D9534F", alpha=0.09)
        ax2.axvspan(pmin_auto, pmax_auto, color="#F0AD4E", alpha=0.11)
        ax2.axvspan(pmax_auto, 1.02, color="#3CB371", alpha=0.11)
        ax2.hist(p_clamped, bins=bins, color="#104E8B", edgecolor="white", linewidth=0.5, alpha=0.85)
        ax2.axvline(pmin_auto, color="#B22222", lw=1.5, ls="--", label=rf"Multi-Otsu $p_{{\min}} = {pmin_auto:.6f}$")
        ax2.axvline(pmax_auto, color="#2E8B57", lw=1.5, ls="--", label=rf"Multi-Otsu $p_{{\max}} = {pmax_auto:.6f}$")
        ax2.set_xlim(-0.02, 1.02)
        ax2.set_xlabel(r"Clamped projectability $p_{n\mathbf{k}} \in [0, 1]$")
        ax2.set_ylabel(r"State count ($16 \times 64 = 1024$)")
        ax2.set_title(r"(b) Three-class multi-Otsu threshold partition")
        ax2.tick_params(which="both", direction="in", top=True, right=True)
        ax2.grid(axis="y", alpha=0.2)
        apply_legend(ax2, loc="upper center", framed=True, fontsize=9.5)

        save(fig, "si_pdwf_projectability_otsu")

    # ------------------------------------------------------------------
    # Figure 2: Band comparison (DFT vs PDWF auto vs Standard wide vs Standard manual)
    # ------------------------------------------------------------------
    if args.figure in (None, "si_pdwf_band_comparison"):
        dft = np.loadtxt(track("dft_si_bands.tsv"), comments="#")
        kdist = dft[:, 0]
        dft_rel = dft[:, 4:20] - ef
        ticks = [kdist[0], kdist[60], kdist[120], kdist[180], kdist[240]]
        tlabels = [r"$L$", r"$\Gamma$", r"$X$", r"$K$", r"$\Gamma$"]

        b_auto = np.loadtxt(track("si_pdwf_auto_bands.dat"), comments="#")[:, 4:12]
        b_wide = np.loadtxt(track("si_standard_wide_bands.dat"), comments="#")[:, 4:12]
        b_man = np.loadtxt(track("si_standard_manual_bands.dat"), comments="#")[:, 4:12]

        fig, axes = plt.subplots(1, 3, figsize=(11.4, 4.45), sharey=True, layout="constrained")
        panels = [
            (axes[0], b_wide, "#C71585", "(a) Standard SMV (wide window)", "si_standard_wide"),
            (axes[1], b_man, "#FF7F24", "(b) Standard SMV (manual window)", "si_standard_manual"),
            (axes[2], b_auto, "#104E8B", "(c) PDWF (auto Otsu)", "si_pdwf_auto"),
        ]
        for ax, tb_bands, color, title, key in panels:
            for b in range(16):
                ax.plot(kdist, dft_rel[:, b], color="0.35", lw=1.1, alpha=0.8, label="QE DFT" if b == 0 else None)
            for b in range(8):
                ax.plot(kdist, tb_bands[:, b], color=color, lw=1.35, ls="--", label="Wannier TB" if b == 0 else None)
            for tk in ticks[1:-1]:
                ax.axvline(tk, color="0.78", lw=0.75)
            ax.axhline(0.0, color="0.5", lw=0.7, ls=":")
            ax.axhline(2.0, color="0.5", lw=0.7, ls=":")
            err = summary["routes"][key]["band_errors"]
            ax.text(
                0.03,
                0.96,
                f"Valence RMS: {err['valence_rms_mev']:.1f} meV\n"
                + r"$E \le E_{\mathrm{VBM}}+2$ eV: "
                + f"{err['near_vbm_plus_2ev_rms_mev']:.1f} meV",
                transform=ax.transAxes,
                va="top",
                fontsize=9.5,
                bbox={
                    "boxstyle": "round,pad=0.3",
                    "facecolor": "white",
                    "alpha": 0.92,
                    "edgecolor": "0.25",
                    "linewidth": 0.8,
                },
            )
            ax.set_xticks(ticks)
            ax.set_xticklabels(tlabels)
            ax.set_xlim(ticks[0], ticks[-1])
            ax.set_ylim(-12.8, 12.2)
            ax.set_title(title, fontsize=12)
            ax.tick_params(which="both", direction="in", top=True, right=True)
            apply_legend(ax, loc="lower right", framed=True, fontsize=9.5)

        axes[0].set_ylabel(r"$E - E_{\mathrm{VBM}}$ (eV)")
        save(fig, "si_pdwf_band_comparison")

    # ------------------------------------------------------------------
    # Figure 3: Spread decomposition (Omega_I, Omega_tilde) & band RMS comparison
    # ------------------------------------------------------------------
    if args.figure in (None, "si_pdwf_spread_and_errors"):
        order = [
            ("si_standard_wide", "Standard\n(wide)"),
            ("si_standard_manual", "Standard\n(manual)"),
            ("si_pdwf_manual", "PDWF\n(0.05/0.75)"),
            ("si_pdwf_auto", "PDWF\n(auto Otsu)"),
        ]
        labels = [lbl for _, lbl in order]
        omega_i = [summary["routes"][k]["omega_i_angstrom2"] for k, _ in order]
        omega_tilde = [summary["routes"][k]["omega_tilde_angstrom2"] for k, _ in order]
        omega_tot = [summary["routes"][k]["omega_total_angstrom2"] for k, _ in order]
        val_rms = [summary["routes"][k]["band_errors"]["valence_rms_mev"] for k, _ in order]
        near2_rms = [summary["routes"][k]["band_errors"]["near_vbm_plus_2ev_rms_mev"] for k, _ in order]

        x = np.arange(len(order))
        w = 0.52
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.4, 4.4), layout="constrained")

        # (a) Stacked spreads
        ax1.bar(x, omega_i, width=w, color="#104E8B", label=r"Gauge-invariant $\Omega_I$")
        ax1.bar(x, omega_tilde, width=w, bottom=omega_i, color="#FF7F24", label=r"Gauge-dependent $\widetilde{\Omega}$")
        for i, tot in enumerate(omega_tot):
            ax1.text(x[i], tot + 0.65, f"{tot:.2f}", ha="center", va="bottom", fontsize=9.5)
        ax1.set_xticks(x)
        ax1.set_xticklabels(labels)
        ax1.set_ylim(0.0, max(omega_tot) * 1.25)
        ax1.set_ylabel(r"Total spread $\Omega\ (\mathrm{\AA}^2)$")
        ax1.set_title(r"(a) Wannier spread decomposition ($N_w = 8$)")
        ax1.tick_params(which="both", direction="in", top=True, right=True)
        ax1.grid(axis="y", alpha=0.2)
        apply_legend(ax1, loc="upper left", framed=False, fontsize=9.5)

        # (b) Band RMS errors
        w2 = 0.34
        ax2.bar(x - w2 / 2, val_rms, width=w2, color="#3CB371", label="Valence (bands $1$--$4$)")
        ax2.bar(x + w2 / 2, near2_rms, width=w2, color="#C71585", label=r"Near-gap ($E \le E_{\mathrm{VBM}} + 2$ eV)")
        for i in range(len(order)):
            ax2.text(x[i] - w2 / 2, val_rms[i] + max(near2_rms) * 0.018, f"{val_rms[i]:.1f}", ha="center", va="bottom", fontsize=9.5)
            ax2.text(x[i] + w2 / 2, near2_rms[i] + max(near2_rms) * 0.018, f"{near2_rms[i]:.1f}", ha="center", va="bottom", fontsize=9.5)
        ax2.set_xticks(x)
        ax2.set_xticklabels(labels)
        ax2.set_ylim(0.0, max(near2_rms) * 1.24)
        ax2.set_ylabel("Band interpolation RMS error (meV)")
        ax2.set_title("(b) Interpolated band accuracy vs QE DFT")
        ax2.tick_params(which="both", direction="in", top=True, right=True)
        ax2.grid(axis="y", alpha=0.2)
        apply_legend(ax2, loc="upper right", framed=False, fontsize=9.5)

        save(fig, "si_pdwf_spread_and_errors")

    (out / "ch19-render-report.json").write_text(
        json.dumps(
            {
                "scope": "SAVED_DATA_PLOT_ONLY",
                "sources_sha256": sources,
                "rendered_figures": rendered,
                "calculation_rerun": False,
            },
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )
    print(f"CH19_FIGURES_RENDERED {len(rendered)}")


if __name__ == "__main__":
    main()
