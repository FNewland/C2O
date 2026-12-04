#!/usr/bin/env python3
"""Figure 15.2: EOSAT-1 from launch to re-entry, with and without disposal, at mean activity
and solar minimum, and the obligations timeline. Data: analysis/ch13_obligations.json and
analysis/ch15_extend_or_dispose.json (H1, H3; O1 Table 19.2)."""
import json
from datetime import date
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))  # noqa: E401
from l2_fig_late_common import apply_style, COLORS, plt, save, ANALYSIS


def yr(s, t0):
    return (date.fromisoformat(s) - t0).days / 365.25


def main():
    d13 = json.loads((ANALYSIS / "ch13_obligations.json").read_text())
    tl = d13["timeline"]; t0 = date.fromisoformat(tl["launch_assumed_t0"])
    f = json.loads((ANALYSIS / "ch15_extend_or_dispose.json").read_text())["fig15_2"]
    apply_style()
    fig, ax = plt.subplots(figsize=(9.5, 4.0))
    rows = [("No disposal, solar minimum", f["nat_min"], COLORS["grey"]),
            ("No disposal, mean activity", f["nat_mean"], COLORS["grey_light"]),
            ("Disposal, solar minimum", f["res_min"], COLORS["accent_2"]),
            ("Disposal, mean activity", f["res_mean"], COLORS["accent"])]
    for i, (lab, L, c) in enumerate(rows):
        ax.barh(i, 2.0, color=COLORS["accent_3"], height=0.5)
        ax.barh(i, L, left=2.0, color=c, height=0.5)
        ax.text(2.0 + L + 0.15, i, f"+{L:.2f} yr", va="center", fontsize=7.5)
    ax.set_yticks(range(len(rows))); ax.set_yticklabels([r[0] for r in rows], fontsize=8)
    dl = yr(tl["five_year_deadline"], t0)
    ax.axvline(dl, color="#b00020", lw=1.3, ls="--")
    ax.text(dl + 0.1, 3.45, "five-year deadline\n(ISED D10)", fontsize=7, color="#b00020", va="top")
    marks = [("notice to ISED", tl["ised_six_month_notice_due"]), ("end of operational life", tl["end_of_operational_life"]),
             ("final report due", tl["ised_final_report_due_60d"])]
    for k, (lab, s) in enumerate(marks):
        x = yr(s, t0)
        ax.plot([x, x], [-0.6, -0.4], color=COLORS["ink"], lw=1)
        ax.text(x, -0.65 - 0.32 * k, lab, ha="center", va="top", fontsize=6.8)
    ax.text(1.0, 3.45, "active phase", ha="center", fontsize=7, color=COLORS["accent_3"], va="top")
    ax.set_xlim(0, 17.5); ax.set_ylim(-1.7, 3.6)
    ax.set_xlabel("Years from launch (20 August 2026, assumed)")
    save(fig, "fig_l2_15_2_timeline")


if __name__ == "__main__":
    main()
