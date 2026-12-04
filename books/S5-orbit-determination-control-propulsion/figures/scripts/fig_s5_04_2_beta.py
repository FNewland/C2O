#!/usr/bin/env python3
"""Figure 4.2: solar beta angle over the first year from T-0 for LTAN 10:00 (EOSAT-1),
09:40 (after the two-year third-body drift) and 10:30, with conical-umbra eclipse duration
on the right axis for LTAN 10:00. Data: analysis/ch04_beta_series.npz (c2o_core.orbit).
"""
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))  # noqa: E401
from s5_fig_ch01_04_common import apply_style, COLORS, plt, save, VOL
import math
import numpy as np
import ch02_astro as A
from c2o_core import orbit as CO


def main():
    apply_style()
    d = np.load(VOL / "analysis" / "ch04_beta_series.npz")
    fig, ax = plt.subplots(figsize=(8, 4.8))
    ax.plot(d["days"], d["ltan_10_00"], color=COLORS["accent"], label="LTAN 10:00 (EOSAT-1)")
    ax.plot(d["days"], d["ltan_09_40"], color=COLORS["accent_2"], ls="--", label="LTAN 09:40")
    ax.plot(d["days"], d["ltan_10_30"], color=COLORS["accent_3"], ls=":", label="LTAN 10:30")
    ax.set_xlabel("Days from T-0 (20 Aug 2026)"); ax.set_ylabel("Beta angle (deg)")
    alt = (A.a_kepler(15.24) - A.RE) * 1e3
    a2 = ax.twinx()
    ec = [CO.eclipse_duration(alt, math.radians(b), "conical") / 60 for b in d["ltan_10_00"]]
    a2.plot(d["days"], ec, color=COLORS["grey"], lw=1, label="eclipse, LTAN 10:00 (right)")
    a2.set_ylabel("Eclipse duration (min)"); a2.set_ylim(30, 37); a2.grid(False)
    a2.spines["right"].set_visible(True)
    h1, l1 = ax.get_legend_handles_labels(); h2, l2 = a2.get_legend_handles_labels()
    ax.legend(h1 + h2, l1 + l2, fontsize=8, loc="lower left")
    save(fig, "fig_s5_04_2_beta")


if __name__ == "__main__":
    main()
