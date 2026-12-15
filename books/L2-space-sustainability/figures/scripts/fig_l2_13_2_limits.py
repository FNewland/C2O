#!/usr/bin/env python3
"""Figure 13.2: LEO post-mission disposal lifetime limits by instrument and date, with
EOSAT-1's residual and natural lifetimes. Data: analysis/ch13_obligations.json (dates from
SOURCES.md entries IADC2025, ECSSUAS10C, ESSBSTU007, FCC2274, ISEDSMSE00926) and the
00_baseline_check lifetimes (H1, H3)."""
import json
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))  # noqa: E401
from l2_fig_late_common import apply_style, COLORS, plt, save, ANALYSIS


def main():
    d = json.loads((ANALYSIS / "ch13_obligations.json").read_text())
    apply_style()
    fig, ax = plt.subplots(figsize=(8.2, 4.4))
    for name, yr, lim, note in d["fig13_2_limits"]:
        c = COLORS["accent"] if lim == 25 else COLORS["accent_2"]
        hollow = "(decided)" in name or "(adopted)" in name
        ax.plot(yr, lim, "o", ms=8, mfc="white" if hollow else c, mec=c, mew=1.6)
        dy = 1.2 if lim == 25 else 1.0
        label = name.replace(" (", "\n(")
        if "D19" in name and "fig13_2_d19_late_year" in d:
            # D19 has two candidate dates (L1 section 12.2.4): bar from 1 April to 23 June 2028
            late = d["fig13_2_d19_late_year"]
            ax.plot([yr, late], [lim, lim], "-", color=c, lw=1.6, zorder=1)
            ax.plot(late, lim, "o", ms=8, mfc=c, mec=c, mew=1.6)
            label += "\n1 April or 23 June 2028"
        ax.text(yr, lim + dy, label, ha="center", va="bottom" if dy > 0 else "top",
                fontsize=6.8)
    L = d["lifetimes_yr"]
    for val, lab, ls in [(L["natural_solmin"], "EOSAT-1 natural decay, solar minimum", "--"),
                         (L["residual_solmin"], "EOSAT-1 after disposal, solar minimum", ":")]:
        ax.axhline(val, color=COLORS["grey"], ls=ls, lw=1)
        ax.text(2026.6, val + 0.4 if val > 10 else val - 1.0, f"{lab}: {val:.2f} yr", ha="center",
                va="bottom" if val > 10 else "top", fontsize=7, color=COLORS["grey"])
    ax.set_xlim(2021.9, 2029.0); ax.set_ylim(0, 30)
    ax.set_xlabel("Year the limit was decided (hollow) or applies (filled)")
    ax.set_ylabel("Post-mission lifetime limit in LEO (yr)")
    save(fig, "fig_l2_13_2_limits")


if __name__ == "__main__":
    main()
