#!/usr/bin/env python3
"""Figure 14.2: EOSAT-1's unofficial SSR module contributions at two verifiability levels.
Data: analysis/ch14_ssr_self_assessment.json."""
import json
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))  # noqa: E401
from l2_fig_late_common import apply_style, COLORS, plt, save, ANALYSIS
import numpy as np

ORDER = [("MI", "Mission Index", COLORS["accent"]), ("DIT", "DIT", COLORS["accent_6"]),
         ("CA", "Collision avoidance", COLORS["accent_3"]), ("DS", "Data sharing", COLORS["accent_2"]),
         ("STD", "Standards", COLORS["accent_4"])]
CASES = [("A_assertion", "Case A: assertion (0.5)"), ("A_docs", "Case A: with documentation (0.6)"),
         ("B_public", "Case B: public release (0.8)"), ("B_authority", "Case B: independent review (1.0)")]


def main():
    d = json.loads((ANALYSIS / "ch14_ssr_self_assessment.json").read_text())["totals"]
    apply_style()
    fig, ax = plt.subplots(figsize=(8.2, 3.6))
    y = np.arange(len(CASES))
    for yi, (key, lab) in zip(y, CASES):
        left = 0
        for m, name, c in ORDER:
            v = d[key]["weighted_contrib"][m]
            ax.barh(yi, v, left=left, color=c, height=0.6, edgecolor="white",
                    label=name if yi == 0 else None)
            left += v
        ax.text(left + 0.01, yi, f"{d[key]['total']:.3f}", va="center", fontsize=8)
    ax.set_yticks(y); ax.set_yticklabels([l for _, l in CASES], fontsize=8); ax.invert_yaxis()
    ax.set_xlim(0, 1.0); ax.set_xlabel("Weighted score (maximum 1.0), unofficial")
    ax.legend(ncol=5, fontsize=7, loc="upper center", bbox_to_anchor=(0.45, 1.16))
    save(fig, "fig_l2_14_2_eosat1_ssr")


if __name__ == "__main__":
    main()
