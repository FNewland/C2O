#!/usr/bin/env python3
"""Figure 4.3: LTAN error against time for inclination offsets of 0.01-0.1 deg from the
Sun-synchronous value (linear growth, SGP4 secular sensitivity 0.1326 deg/day per deg),
and the quadratic growth from the solar and lunar inclination drift for LTAN 10:00
(annual estimate, analysis/ch04_third_body_inclination.json) with and without an
initial inclination bias of +0.046 deg.
"""
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))  # noqa: E401
from s5_fig_ch01_04_common import apply_style, COLORS, plt, save, VOL
import json
import numpy as np


def main():
    apply_style()
    s = json.loads((VOL / "analysis" / "ch04_sso.json").read_text())
    tb = json.loads((VOL / "analysis" / "ch04_third_body_inclination.json").read_text())
    d = s["dnode_di_sgp4_deg_day_per_deg"]
    di = tb["di_dt_annual_estimate_deg_yr"] / 365.25
    t = np.linspace(0, 730.5, 300)
    fig, ax = plt.subplots(figsize=(8, 5))
    for k, off in enumerate((0.01, 0.02, 0.05, 0.1)):
        ax.plot(t / 365.25, d * off * t * 4, color=plt.cm.Blues(0.4 + 0.17 * k), label=f"Δi = +{off}°")
    ax.plot(t / 365.25, 0.5 * d * di * t**2 * 4, color=COLORS["accent_2"], lw=2.2,
            label="Sun + Moon drift, no bias")
    b = tb["inclination_bias_deg"]
    ax.plot(t / 365.25, d * (b * t + 0.5 * di * t**2) * 4, color=COLORS["accent_2"], ls="--",
            label=f"Sun + Moon drift, bias +{b:.3f}°")
    ax.axhline(0, color=COLORS["grey"], lw=0.8)
    ax.set_xlabel("Years after injection"); ax.set_ylabel("LTAN error (min)")
    ax.legend(fontsize=8, loc="upper left")
    save(fig, "fig_s5_04_3_ltan_drift")


if __name__ == "__main__":
    main()
