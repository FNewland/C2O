#!/usr/bin/env python3
"""Figure 4.5: EOSAT-1's orbit-averaged eccentricity vector over 210 days from Cowell
(J2-J4) and from SGP4, circulating about the frozen point (0, e_f).
Data: analysis/ch04_frozen_series.npz and ch04_frozen.json.
"""
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))  # noqa: E401
from s5_fig_ch01_04_common import apply_style, COLORS, plt, save, VOL
import json
import numpy as np


def main():
    apply_style()
    d = np.load(VOL / "analysis" / "ch04_frozen_series.npz")
    j = json.loads((VOL / "analysis" / "ch04_frozen.json").read_text())
    fig, ax = plt.subplots(figsize=(6, 6))
    ax.plot(d["em"][:, 0] * 1e3, d["em"][:, 1] * 1e3, color=COLORS["accent"], label="Cowell J$_2$–J$_4$, orbit mean")
    ax.plot(d["ems"][:, 0] * 1e3, d["ems"][:, 1] * 1e3, color=COLORS["accent_2"], lw=0.8, alpha=0.8, label="SGP4, orbit mean")
    ax.plot(d["em"][0, 0] * 1e3, d["em"][0, 1] * 1e3, "o", color=COLORS["ink"], label="T-0")
    ax.plot(0, j["e_frozen_kepler"] * 1e3, "+", ms=14, mew=2, color=COLORS["accent_3"],
            label=f"frozen point, $e_f$ = {j['e_frozen_kepler']:.5f}")
    ax.set_aspect("equal")
    ax.set_xlabel(r"$e\cos\omega$ ($10^{-3}$)"); ax.set_ylabel(r"$e\sin\omega$ ($10^{-3}$)")
    ax.set_xlim(-0.3, 0.3); ax.set_ylim(0.78, 1.38)
    ax.legend(fontsize=8, loc="upper right")
    save(fig, "fig_s5_04_5_frozen")


if __name__ == "__main__":
    main()
