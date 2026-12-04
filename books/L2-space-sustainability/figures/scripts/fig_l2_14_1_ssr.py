#!/usr/bin/env python3
"""Figure 14.1: SSR modules, weights and verifiability factors as published in SSR2021
(Letizia et al., 2021). Schematic redrawn for this book; no figure copied."""
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))  # noqa: E401
from l2_fig_late_common import apply_style, COLORS, plt, save

MODS = [("Mission Index\n(simulation)", 50, COLORS["accent"]),
        ("Detectability,\nidentification,\ntracking", 15, COLORS["accent_6"]),
        ("Collision\navoidance\ncapabilities", 15, COLORS["accent_3"]),
        ("Data sharing", 15, COLORS["accent_2"]),
        ("Standards", 5, COLORS["accent_4"])]
VF = [("Assertion by applicant", 0.5), ("Assertion with technical\ndocumentation", 0.6),
      ("Public release of\ntechnical documentation", 0.8), ("Authority (independent\nreview)", 1.0)]


def main():
    apply_style()
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(10.0, 3.9), gridspec_kw={"width_ratios": [1.5, 1], "wspace": 0.55})
    left = 0
    for name, w, c in MODS:
        a1.barh(0, w, left=left, color=c, height=0.55, edgecolor="white",
                label=name.replace("\n", " ") + f" ({w} %)")
        if w >= 10:
            a1.text(left + w / 2, 0, f"{w} %", ha="center", va="center", color="white", fontsize=9,
                    weight="bold")
        left += w
    a1.barh(0.62, 100, color=COLORS["band_2"], height=0.22, edgecolor=COLORS["grey_light"])
    a1.text(50, 0.62, "External services: bonus only, reported separately from the tier",
            ha="center", va="center", fontsize=7.2)
    a1.legend(loc="upper left", bbox_to_anchor=(0.0, 0.42), ncol=2, fontsize=7.2)
    a1.set_xlim(0, 100); a1.set_ylim(-1.15, 0.9); a1.axis("off")
    a1.set_title("Tier score: weighted modules", fontsize=9, loc="left")
    ys = range(len(VF))
    a2.barh(list(ys), [v for _, v in VF], color=COLORS["accent"], height=0.55)
    for y, (lab, v) in zip(ys, VF):
        a2.text(v + 0.02, y, f"{v:.1f}", va="center", fontsize=8)
    a2.set_yticks(list(ys)); a2.set_yticklabels([l for l, _ in VF], fontsize=7.2)
    a2.invert_yaxis(); a2.set_xlim(0, 1.15); a2.set_xlabel("Verifiability factor")
    a2.set_title("Applied to each answer", fontsize=9, loc="left")
    save(fig, "fig_l2_14_1_ssr")


if __name__ == "__main__":
    main()
