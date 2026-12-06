#!/usr/bin/env python3
"""Figure 15.1: EOSAT-1's sustainability case on one page. Schematic; content from the
trace table of Chapter 15 (Table 15.2) and the chapters it cites."""
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))  # noqa: E401
from l2_fig_late_common import apply_style, COLORS, plt, save
from matplotlib.patches import FancyBboxPatch

LAYERS = [
    ("Sources", "ISED SMSE-009-26 (D4, D5, D10, D11) · ESSB-ST-U-007 · IADC Rev. 4 · ESSB-ST-U-004 · "
                "Radio Regulations 22.1 · Registration Convention IV(3) · DQS recommendations", COLORS["accent"]),
    ("Requirements", "REL-01 · DISP-01…04 · PASS-01…05 · REN-01 · CA-01…04 · SKY-01…03 · "
                     "OPS-01…04 · ENV-01 (Table 15.1; Appendix B)", COLORS["accent_6"]),
    ("Design", "Iodine ion thruster, 40 m/s reserve · 390 km perigee in ~460 arcs · demisable parts · "
               "GPS orbit · S-band + UHF beacon with command cut-off · no pressurant · no battery switch", COLORS["accent_3"]),
    ("Analysis and verification", "Lifetime 1.46 / 4.17 yr, p50 1.63 yr · Δv 34.32 m/s · P(disposal) 0.92 · "
                                  "casualty: all parts demise · brightest 6.78, night 7.44 Vmag · CAM 25.6 km in 24 h · ATP 0.242 / 0.432 m²·yr",
     COLORS["accent_5"]),
    ("Operations", "NOM-004/013 (CAM) · end-of-life review · NOM-014 (arcs, heater off) · EOL-001 (passivation) · "
                   "EOL-002 (silence) · EOL-003 (report, track to re-entry)", COLORS["accent_2"]),
    ("Reporting", "Published commitments (WE 13.2) · SDMP/SDMR (Appendix B) · final report ≤ 60 days · "
                  "removal notice and registry date · unofficial rating 0.362–0.767", COLORS["accent_4"]),
]


def main():
    apply_style()
    fig, ax = plt.subplots(figsize=(10.5, 5.4))
    n = len(LAYERS)
    ax.set_xlim(0, 10); ax.set_ylim(0, n); ax.axis("off")
    for i, (name, body, c) in enumerate(LAYERS):
        y = n - 1 - i
        ax.add_patch(FancyBboxPatch((0.05, y + 0.1), 1.9, 0.8, boxstyle="round,pad=0.02", fc=c, ec="none"))
        ax.text(1.0, y + 0.5, name, ha="center", va="center", color="white", fontsize=8.5, weight="bold",
                wrap=True)
        ax.add_patch(FancyBboxPatch((2.1, y + 0.1), 7.85, 0.8, boxstyle="round,pad=0.02",
                                    fc=COLORS["band"] if i % 2 == 0 else COLORS["band_2"], ec=COLORS["grey_light"]))
        words, lines, cur = body.split(" "), [], ""
        for w in words:
            if len(cur) + len(w) > 105:
                lines.append(cur); cur = w
            else:
                cur = (cur + " " + w).strip()
        lines.append(cur)
        ax.text(2.2, y + 0.5, "\n".join(lines), ha="left", va="center", fontsize=7.4)
        if i < n - 1:
            ax.annotate("", xy=(1.0, y + 0.08), xytext=(1.0, y + 0.12 - 0.04),
                        arrowprops=dict(arrowstyle="-|>", color=COLORS["grey"], lw=1))
    save(fig, "fig_l2_15_1_case")


if __name__ == "__main__":
    main()
