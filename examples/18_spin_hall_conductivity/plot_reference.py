#!/usr/bin/env python3
"""Render Chapter 18 (DC & AC Spin Hall Conductivity) reference figures from saved data."""
from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import math
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
E_CHARGE = 1.602176634e-19
H_PLANCK = 6.62607015e-34
E2_OVER_H = (E_CHARGE ** 2) / H_PLANCK  # S; sigma^{2D} in (hbar/2e)*S divided by E2_OVER_H gives (hbar/2e)*(e^2/h)


def load_shc_table(path: Path) -> tuple[list[str], "np.ndarray"]:
    import numpy as np

    headers = []
    rows = []
    with path.open("r", encoding="utf-8") as fh:
        for line in fh:
            s = line.strip()
            if not s:
                continue
            if s.startswith("#"):
                headers.append(s)
                continue
            rows.append([float(x) for x in s.split()])
    arr = np.asarray(rows, dtype=float)
    # Find column names from last header line containing "_real" or "kx"
    cols: list[str] = []
    for h in reversed(headers):
        toks = h.lstrip("#").strip().split()
        if any(t.endswith("_real") or t == "kx" or t == "mu_eV" or t == "energy_eV" for t in toks):
            cols = toks
            break
    return cols, arr


def col_pair(cols: list[str], arr, comp: str) -> tuple["np.ndarray", "np.ndarray"]:
    """Return (Re, Im) columns for tensor component e.g. 'xy_z'."""
    re_names = (f"{comp}_real", f"Re({comp})", f"Re_{comp}", f"{comp}_Re", f"re_{comp}")
    im_names = (f"{comp}_imag", f"Im({comp})", f"Im_{comp}", f"{comp}_Im", f"im_{comp}")
    re_idx = next((i for i, c in enumerate(cols) if c in re_names), None)
    im_idx = next((i for i, c in enumerate(cols) if c in im_names), None)
    if re_idx is None or im_idx is None:
        # Fallback: standard 2D SHC order (xx_z, xy_z, yx_z, yy_z or 3x3x3)
        raise ValueError(f"Component {comp} not found in columns: {cols}")
    return arr[:, re_idx], arr[:, im_idx]


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument(
        "--figure",
        choices=[
            "bhz_shc_dc_plateaus",
            "bhz_shc_ac_spectrum",
            "bhz_shc_kslice_maps",
            "bhz_magnetic_6op_dual_channel",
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
    from matplotlib.colors import TwoSlopeNorm

    chapter = ROOT / "examples/18_spin_hall_conductivity"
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

    # ------------------------------------------------------------------
    # Figure 1: BHZ bands + DC SHC chemical-potential plateaus
    # ------------------------------------------------------------------
    if args.figure in (None, "bhz_shc_dc_plateaus"):
        bands = np.loadtxt(track("bhz_bands.tsv"), comments="#")
        kdist = bands[:, 0]
        # Segment ticks at indices 0, 60, 120, 180
        ticks = [kdist[0], kdist[60], kdist[120], kdist[180]]
        tlabels = [r"$\Gamma$", r"$X$", r"$M$", r"$\Gamma$"]

        c_qsh, a_qsh = load_shc_table(track("bhz_qsh_dc__bhz_qsh_dc__spin_hall_conductivity.dat"))
        c_tri, a_tri = load_shc_table(track("bhz_trivial_dc__bhz_trivial_dc__spin_hall_conductivity.dat"))
        c_ras, a_ras = load_shc_table(track("bhz_rashba_dc__bhz_rashba_dc__spin_hall_conductivity.dat"))

        mu = a_qsh[:, 0]
        qsh_xy = col_pair(c_qsh, a_qsh, "xyz")[0] / E2_OVER_H
        tri_xy = col_pair(c_tri, a_tri, "xyz")[0] / E2_OVER_H
        ras_xy = col_pair(c_ras, a_ras, "xyz")[0] / E2_OVER_H
        ras_exact = 2.0 / (1.0 + 0.4 ** 2)

        fig, (ax1, ax2) = plt.subplots(
            1, 2, figsize=(10.2, 4.3), gridspec_kw={"width_ratios": [1.0, 1.25]}, layout="constrained"
        )
        # Left panel: bands
        for b in range(4):
            ax1.plot(kdist, bands[:, 3 + b], color="#104E8B", lw=1.6, label="QSH ($M=1.0$)" if b == 0 else None)
            ax1.plot(kdist, bands[:, 7 + b], color="#7A7A7A", lw=1.1, ls=":", label="Trivial ($M=2.5$)" if b == 0 else None)
            ax1.plot(kdist, bands[:, 11 + b], color="#FF7F24", lw=1.25, ls="--", label=r"Rashba ($\lambda_R=0.4$)" if b == 0 else None)
        for tk in ticks[1:-1]:
            ax1.axvline(tk, color="0.75", lw=0.8)
        ax1.axhspan(-1.0, 1.0, color="#104E8B", alpha=0.07)
        ax1.axhline(0.0, color="0.4", lw=0.7, ls="-.")
        ax1.set_xticks(ticks)
        ax1.set_xticklabels(tlabels)
        ax1.set_xlim(ticks[0], ticks[-1])
        ax1.set_ylim(-3.6, 3.6)
        ax1.set_ylabel("Energy (eV)")
        ax1.set_title("(a) 2D BHZ band dispersions")
        ax1.tick_params(which="both", direction="in", top=True, right=True)
        ax1.legend(loc="upper right", fontsize=9.5, frameon=True, facecolor="white", framealpha=0.88, edgecolor="none")

        # Right panel: DC SHC plateaus
        ax2.axvspan(-1.0, 1.0, color="#104E8B", alpha=0.07)
        ax2.axhline(2.0, color="#104E8B", lw=0.9, ls=":", alpha=0.7)
        ax2.axhline(ras_exact, color="#FF7F24", lw=0.9, ls=":", alpha=0.7)
        ax2.axhline(0.0, color="0.5", lw=0.7)
        ax2.plot(mu, qsh_xy, color="#104E8B", lw=2.0, label=r"QSH ($M=1.0$, $\lambda_R=0$)")
        ax2.plot(mu, ras_xy, color="#FF7F24", lw=1.8, ls="--", label=r"Rashba ($M=1.0$, $\lambda_R=0.4$)")
        ax2.plot(mu, tri_xy, color="#555555", lw=1.5, ls="-.", label=r"Trivial ($M=2.5$, $\lambda_R=0$)")
        ax2.annotate(
            r"Quantized $+2$",
            xy=(0.0, 2.0),
            xytext=(1.15, 2.12),
            fontsize=10,
            color="#104E8B",
            arrowprops={"arrowstyle": "->", "color": "#104E8B", "lw": 0.9},
        )
        ax2.annotate(
            r"$2/(1+\lambda_R^2)=1.724$",
            xy=(0.0, ras_exact),
            xytext=(1.28, 1.36),
            fontsize=10,
            color="#D95F02",
            arrowprops={"arrowstyle": "->", "color": "#D95F02", "lw": 0.9},
        )
        ax2.set_xlim(-3.0, 3.0)
        ax2.set_ylim(-0.35, 2.45)
        ax2.set_xlabel(r"Chemical potential $\mu$ (eV)")
        ax2.set_ylabel(r"$\sigma_{xy}^{z,\mathrm{2D}}$ [$\frac{\hbar}{2e}\frac{e^2}{h}$]")
        ax2.set_title("(b) DC spin Hall conductivity plateaus")
        ax2.tick_params(which="both", direction="in", top=True, right=True)
        ax2.grid(alpha=0.2)
        ax2.legend(loc="lower center", fontsize=9.5, frameon=True, facecolor="white", framealpha=0.9, edgecolor="none")

        save(fig, "bhz_shc_dc_plateaus")

    # ------------------------------------------------------------------
    # Figure 2: AC SHC photon-energy spectrum (Re & Im)
    # ------------------------------------------------------------------
    if args.figure in (None, "bhz_shc_ac_spectrum"):
        c_ac, a_ac = load_shc_table(track("bhz_qsh_ac__bhz_qsh_ac__ac_spin_hall_conductivity.dat"))
        hw = a_ac[:, 0]
        re_xy, im_xy = col_pair(c_ac, a_ac, "xyz")
        re_q = re_xy / E2_OVER_H
        im_q = im_xy / E2_OVER_H

        fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(7.6, 5.8), sharex=True, layout="constrained")
        for ax in (ax1, ax2):
            ax.axvline(2.0, color="0.45", lw=1.0, ls="--", label=r"Gap edge $2\Delta = 2.0$ eV")
            ax.axvline(2.4, color="#C71585", lw=1.0, ls=":", label=r"\texttt{ACSHCK} slice $\hbar\omega = 2.4$ eV")
            ax.axhline(0.0, color="0.65", lw=0.7)
            ax.tick_params(which="both", direction="in", top=True, right=True)
            ax.grid(alpha=0.2)

        ax1.plot(hw, re_q, color="#104E8B", lw=1.9, label=r"$\mathrm{Re}\,\sigma_{xy}^{z,\mathrm{2D}}(\omega)$")
        ax1.scatter([0.0], [re_q[0]], color="#104E8B", s=26, zorder=5)
        ax1.set_ylabel(r"$\mathrm{Re}\,\sigma_{xy}^{z,\mathrm{2D}}$ [$\frac{\hbar}{2e}\frac{e^2}{h}$]")
        ax1.set_title(r"2D QSH BHZ AC spin Hall conductivity ($\mu=0$, $\eta=0.08$ eV)")
        ax1.legend(loc="upper right", fontsize=9.5, frameon=True, facecolor="white", framealpha=0.9, edgecolor="none")

        ax2.plot(hw, im_q, color="#FF7F24", lw=1.9, label=r"$\mathrm{Im}\,\sigma_{xy}^{z,\mathrm{2D}}(\omega)$")
        ax2.set_xlabel(r"Photon energy $\hbar\omega$ (eV)")
        ax2.set_ylabel(r"$\mathrm{Im}\,\sigma_{xy}^{z,\mathrm{2D}}$ [$\frac{\hbar}{2e}\frac{e^2}{h}$]")
        ax2.set_xlim(0.0, 6.0)
        ax2.legend(loc="upper right", fontsize=9.5, frameon=True, facecolor="white", framealpha=0.9, edgecolor="none")

        save(fig, "bhz_shc_ac_spectrum")

    # ------------------------------------------------------------------
    # Figure 3: Single-energy SHCK & ACSHCK k-slice maps
    # ------------------------------------------------------------------
    if args.figure in (None, "bhz_shc_kslice_maps"):
        c_dc_k, a_dc_k = load_shc_table(track("bhz_qsh_shck__bhz_qsh_shck__spin_hall_conductivity_kslice.dat"))
        c_ac_k, a_ac_k = load_shc_table(track("bhz_qsh_acshck__bhz_qsh_acshck__ac_spin_hall_conductivity_kslice.dat"))

        n = int(round(math.sqrt(a_dc_k.shape[0])))
        assert n * n == a_dc_k.shape[0]
        kx = a_dc_k[:, 0].reshape(n, n)
        ky = a_dc_k[:, 1].reshape(n, n)
        # Convert k-integrand in (hbar/2e)*S*m^2 to dimensionless (hbar/2e)*(e^2/h)*Angstrom^2? Keep clean SI*1e22 or (e^2/h)*A^2!
        # Since integral = (1/A_cell) * sum_k w_k * integrand, and A_cell = 16 A^2 = 16e-20 m^2:
        # integrand / (E2_OVER_H * 1e-20) has clean units of (hbar/2e)*(e^2/h)*A^2!
        scale_k = E2_OVER_H * 1e-20
        z_dc = col_pair(c_dc_k, a_dc_k, "xyz")[0].reshape(n, n) / scale_k
        z_ac_im = col_pair(c_ac_k, a_ac_k, "xyz")[1].reshape(n, n) / scale_k

        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.0, 4.35), layout="constrained")
        vmax1 = float(np.max(np.abs(z_dc)))
        im1 = ax1.pcolormesh(kx, ky, z_dc, cmap="RdBu_r", norm=TwoSlopeNorm(0.0, vmin=-vmax1, vmax=vmax1), shading="auto")
        cb1 = fig.colorbar(im1, ax=ax1, pad=0.02, shrink=0.92)
        cb1.set_label(r"$\mathrm{Re}\,\mathcal{I}_{xy}^{z}$ [$\frac{\hbar}{2e}\frac{e^2}{h}\,\mathrm{\AA}^2$]")
        ax1.set_aspect("equal")
        ax1.set_xlabel(r"$k_x / b_1$")
        ax1.set_ylabel(r"$k_y / b_2$")
        ax1.set_title(r"(a) \texttt{SHCK} integrand ($\mu = 0$ eV)")
        ax1.tick_params(which="both", direction="in", top=True, right=True)

        vmax2 = float(np.max(np.abs(z_ac_im)))
        im2 = ax2.pcolormesh(kx, ky, z_ac_im, cmap="RdBu_r", norm=TwoSlopeNorm(0.0, vmin=-vmax2, vmax=vmax2), shading="auto")
        cb2 = fig.colorbar(im2, ax=ax2, pad=0.02, shrink=0.92)
        cb2.set_label(r"$\mathrm{Im}\,\mathcal{I}_{xy}^{z}$ [$\frac{\hbar}{2e}\frac{e^2}{h}\,\mathrm{\AA}^2$]")
        ax2.set_aspect("equal")
        ax2.set_xlabel(r"$k_x / b_1$")
        ax2.set_ylabel(r"$k_y / b_2$")
        ax2.set_title(r"(b) \texttt{ACSHCK} resonance ($\hbar\omega = 2.4$ eV)")
        ax2.tick_params(which="both", direction="in", top=True, right=True)

        save(fig, "bhz_shc_kslice_maps")

    # ------------------------------------------------------------------
    # Figure 4: 6-op complete_spin_velocity vs defined_finite_model & M_x*T IBZ
    # ------------------------------------------------------------------
    if args.figure in (None, "bhz_magnetic_6op_dual_channel"):
        c_fin_dc, a_fin_dc = load_shc_table(track("bhz_magnetic_finite_full__bhz_mag_fin_dc__spin_hall_conductivity.dat"))
        c_6f_dc, a_6f_dc = load_shc_table(track("bhz_magnetic_6op_full__bhz_mag_6op_full_dc__spin_hall_conductivity.dat"))
        c_6i_dc, a_6i_dc = load_shc_table(track("bhz_magnetic_6op_ibz__bhz_mag_6op_ibz_dc__spin_hall_conductivity.dat"))

        c_fin_ac, a_fin_ac = load_shc_table(track("bhz_magnetic_finite_full__bhz_mag_fin_ac__ac_spin_hall_conductivity.dat"))
        c_6f_ac, a_6f_ac = load_shc_table(track("bhz_magnetic_6op_full__bhz_mag_6op_full_ac__ac_spin_hall_conductivity.dat"))
        c_6i_ac, a_6i_ac = load_shc_table(track("bhz_magnetic_6op_ibz__bhz_mag_6op_ibz_ac__ac_spin_hall_conductivity.dat"))

        mu = a_6f_dc[:, 0]
        hw = a_6f_ac[:, 0]

        fig, axes = plt.subplots(2, 2, figsize=(10.4, 7.2), layout="constrained")

        # (a) DC i-type: yxz (T-even)
        ax = axes[0, 0]
        ax.plot(mu, col_pair(c_fin_dc, a_fin_dc, "yxz")[0] / E2_OVER_H, color="#7A7A7A", lw=1.6, ls=":", label=r"\texttt{defined\_finite\_model} (Full BZ)")
        ax.plot(mu, col_pair(c_6f_dc, a_6f_dc, "yxz")[0] / E2_OVER_H, color="#104E8B", lw=2.0, label=r"6-op \texttt{complete\_spin\_velocity} (Full BZ)")
        ax.plot(mu[::3], col_pair(c_6i_dc, a_6i_dc, "yxz")[0][::3] / E2_OVER_H, color="#FF7F24", ls="none", marker="o", ms=3.8, mfc="none", mew=1.1, label=r"6-op $M_x\mathcal{T}$ IBZ (reduced)")
        ax.axhline(0.0, color="0.65", lw=0.7)
        ax.set_xlabel(r"Chemical potential $\mu$ (eV)")
        ax.set_ylabel(r"$\sigma_{yx}^{z,\mathrm{2D}}$ [$\frac{\hbar}{2e}\frac{e^2}{h}$]")
        ax.set_title(r"(a) DC $\mathcal{T}$-even ($i$-type) $\sigma_{yx}^z$")
        ax.tick_params(which="both", direction="in", top=True, right=True)
        ax.grid(alpha=0.2)
        ax.legend(loc="best", fontsize=8.8, frameon=True, facecolor="white", framealpha=0.9, edgecolor="none")

        # (b) DC c-type: yyz (T-odd)
        ax = axes[0, 1]
        ax.plot(mu, col_pair(c_fin_dc, a_fin_dc, "yyz")[0] / E2_OVER_H, color="#7A7A7A", lw=1.6, ls=":", label=r"\texttt{defined\_finite\_model} (Full BZ)")
        ax.plot(mu, col_pair(c_6f_dc, a_6f_dc, "yyz")[0] / E2_OVER_H, color="#3CB371", lw=2.0, label=r"6-op \texttt{complete\_spin\_velocity} (Full BZ)")
        ax.plot(mu[::3], col_pair(c_6i_dc, a_6i_dc, "yyz")[0][::3] / E2_OVER_H, color="#C71585", ls="none", marker="s", ms=3.5, mfc="none", mew=1.1, label=r"6-op $M_x\mathcal{T}$ IBZ (reduced)")
        ax.axhline(0.0, color="0.65", lw=0.7)
        ax.set_xlabel(r"Chemical potential $\mu$ (eV)")
        ax.set_ylabel(r"$\sigma_{yy}^{z,\mathrm{2D}}$ [$\frac{\hbar}{2e}\frac{e^2}{h}$]")
        ax.set_title(r"(b) DC $\mathcal{T}$-odd ($c$-type) $\sigma_{yy}^z$")
        ax.tick_params(which="both", direction="in", top=True, right=True)
        ax.grid(alpha=0.2)
        ax.legend(loc="best", fontsize=8.8, frameon=True, facecolor="white", framealpha=0.9, edgecolor="none")

        # (c) AC i-type: yxz (Re and Im)
        ax = axes[1, 0]
        ax.plot(hw, col_pair(c_fin_ac, a_fin_ac, "yxz")[0] / E2_OVER_H, color="#7A7A7A", lw=1.3, ls=":", label=r"Finite model ($\mathrm{Re}$)")
        ax.plot(hw, col_pair(c_6f_ac, a_6f_ac, "yxz")[0] / E2_OVER_H, color="#104E8B", lw=1.9, label=r"6-op Full ($\mathrm{Re}$)")
        ax.plot(hw, col_pair(c_6f_ac, a_6f_ac, "yxz")[1] / E2_OVER_H, color="#104E8B", lw=1.6, ls="--", label=r"6-op Full ($\mathrm{Im}$)")
        ax.plot(hw[::4], col_pair(c_6i_ac, a_6i_ac, "yxz")[0][::4] / E2_OVER_H, color="#FF7F24", ls="none", marker="o", ms=3.6, mfc="none", mew=1.1, label=r"6-op IBZ ($\mathrm{Re}/\mathrm{Im}$)")
        ax.plot(hw[::4], col_pair(c_6i_ac, a_6i_ac, "yxz")[1][::4] / E2_OVER_H, color="#FF7F24", ls="none", marker="^", ms=3.6, mfc="none", mew=1.1)
        ax.axhline(0.0, color="0.65", lw=0.7)
        ax.set_xlim(0.0, 5.0)
        ax.set_xlabel(r"Photon energy $\hbar\omega$ (eV)")
        ax.set_ylabel(r"$\sigma_{yx}^{z,\mathrm{2D}}(\omega)$ [$\frac{\hbar}{2e}\frac{e^2}{h}$]")
        ax.set_title(r"(c) AC $\mathcal{T}$-even ($i$-type) $\sigma_{yx}^z(\omega)$")
        ax.tick_params(which="both", direction="in", top=True, right=True)
        ax.grid(alpha=0.2)
        ax.legend(loc="best", fontsize=8.4, frameon=True, facecolor="white", framealpha=0.9, edgecolor="none")

        # (d) AC c-type: yyz (Re and Im)
        ax = axes[1, 1]
        ax.plot(hw, col_pair(c_fin_ac, a_fin_ac, "yyz")[0] / E2_OVER_H, color="#7A7A7A", lw=1.3, ls=":", label=r"Finite model ($\mathrm{Re}$)")
        ax.plot(hw, col_pair(c_6f_ac, a_6f_ac, "yyz")[0] / E2_OVER_H, color="#3CB371", lw=1.9, label=r"6-op Full ($\mathrm{Re}$)")
        ax.plot(hw, col_pair(c_6f_ac, a_6f_ac, "yyz")[1] / E2_OVER_H, color="#3CB371", lw=1.6, ls="--", label=r"6-op Full ($\mathrm{Im}$)")
        ax.plot(hw[::4], col_pair(c_6i_ac, a_6i_ac, "yyz")[0][::4] / E2_OVER_H, color="#C71585", ls="none", marker="s", ms=3.4, mfc="none", mew=1.1, label=r"6-op IBZ ($\mathrm{Re}/\mathrm{Im}$)")
        ax.plot(hw[::4], col_pair(c_6i_ac, a_6i_ac, "yyz")[1][::4] / E2_OVER_H, color="#C71585", ls="none", marker="v", ms=3.4, mfc="none", mew=1.1)
        ax.axhline(0.0, color="0.65", lw=0.7)
        ax.set_xlim(0.0, 5.0)
        ax.set_xlabel(r"Photon energy $\hbar\omega$ (eV)")
        ax.set_ylabel(r"$\sigma_{yy}^{z,\mathrm{2D}}(\omega)$ [$\frac{\hbar}{2e}\frac{e^2}{h}$]")
        ax.set_title(r"(d) AC $\mathcal{T}$-odd ($c$-type) $\sigma_{yy}^z(\omega)$")
        ax.tick_params(which="both", direction="in", top=True, right=True)
        ax.grid(alpha=0.2)
        ax.legend(loc="best", fontsize=8.4, frameon=True, facecolor="white", framealpha=0.9, edgecolor="none")

        save(fig, "bhz_magnetic_6op_dual_channel")

    (out / "ch18-render-report.json").write_text(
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
    print(f"CH18_FIGURES_RENDERED {len(rendered)}")


if __name__ == "__main__":
    main()
