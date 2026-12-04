#!/usr/bin/env python3
"""Figure 13.2 -- Doppler shift and rate for a high Svalbard pass, with the RF compatibility test offsets.
Data: analysis/ch13_doppler.json and ch13_rf_test_matrix.json (run those scripts first)."""
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

HERE = Path(__file__).resolve().parent
VOL = HERE.parents[1]
REPO = VOL.parents[1]
OUT = VOL / "figures" / "out"
OUT.mkdir(parents=True, exist_ok=True)
for _f in sorted((REPO / "design" / "docs" / "assets" / "fonts").glob("Montserrat-*.ttf")):
    fm.fontManager.addfont(str(_f))
plt.rcParams.update({"font.family": ["Montserrat", "DejaVu Sans"], "mathtext.fontset": "dejavusans",
                     "font.size": 9, "axes.spines.top": False, "axes.spines.right": False,
                     "figure.facecolor": "white", "savefig.facecolor": "white", "savefig.dpi": 200,
                     "axes.edgecolor": "#1f1f1f", "axes.grid": True, "grid.color": "#bdbdbd",
                     "grid.linewidth": 0.5, "grid.alpha": 0.6, "legend.frameon": False})
INK, BLUE, ORANGE, GREEN, PURPLE, GREY, BAND = "#1f1f1f", "#1f4e79", "#c55a11", "#2e7d32", "#6a1b9a", "#6e6e6e", "#e8eef5"


def box(ax, x, y, w, h, text, fc="white", ec=INK, fs=8.5, weight="normal", ls="-"):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.08",
                                fc=fc, ec=ec, lw=1.1, ls=ls))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fs, weight=weight, color=INK, wrap=True)


def arrow(ax, x0, y0, x1, y1, text=None, color=INK, both=False, fs=7.5, off=(0, 0.12), ls="-"):
    ax.add_patch(FancyArrowPatch((x0, y0), (x1, y1), arrowstyle="<|-|>" if both else "-|>",
                                 mutation_scale=10, lw=1.0, color=color, ls=ls, shrinkA=2, shrinkB=2))
    if text:
        ax.text((x0 + x1) / 2 + off[0], (y0 + y1) / 2 + off[1], text, ha="center", va="center",
                fontsize=fs, color=color, bbox=dict(fc="white", ec="none", pad=0.5))


def blank(figsize, xlim, ylim):
    fig, ax = plt.subplots(figsize=figsize)
    ax.set_xlim(*xlim); ax.set_ylim(*ylim); ax.axis("off")
    return fig, ax


def save(fig, name):
    p = OUT / f"{name}.png"
    fig.savefig(p, dpi=200, bbox_inches="tight", pad_inches=0.08)
    plt.close(fig)
    print("wrote", p.relative_to(REPO))

import json
import numpy as np


def main():
    d = json.loads((VOL / "analysis" / "ch13_doppler.json").read_text(encoding="utf-8"))
    p = d["svalbard_highest_pass_profile"]
    off = json.loads((VOL / "analysis" / "ch13_rf_test_matrix.json").read_text(encoding="utf-8"))["test_offsets"]
    t = np.array(p["t_s"]) / 60.0
    fd = np.array(p["doppler_dl_hz"]) / 1e3
    rate = np.array(p["doppler_rate_dl_hz_s"])
    fig, (a1, a2) = plt.subplots(2, 1, figsize=(6.6, 4.6), sharex=True, gridspec_kw={"height_ratios": [3, 2]})
    a1.plot(t, fd, color=BLUE, lw=2, label="Doppler shift, highest Svalbard pass in 48 h")
    for s, lab in ((1, "+fd test offset"), (-1, "-fd test offset")):
        a1.axhline(s * off["fd_dl_hz"] / 1e3, color=ORANGE, lw=1.2, ls="--")
        a1.text(t[-1] if s > 0 else t[0], s * off["fd_dl_hz"] / 1e3 - s * 5, f"{s*off['fd_dl_hz']/1e3:+.0f} kHz test offset",
                ha="right" if s > 0 else "left", va="center", fontsize=7.5, color=ORANGE)
    a1.set_ylabel("Doppler at 2200 MHz (kHz)")
    a1.set_ylim(-62, 62)
    a1.legend(loc="center right", fontsize=7.5)
    a2.plot(t, rate, color=GREEN, lw=2)
    a2.axhline(-off["rate_dl_hz_s"], color=ORANGE, lw=1.2, ls="--")
    a2.text(t[0], -off["rate_dl_hz_s"] + 60, f"ramp test rate {off['rate_dl_hz_s']:.0f} Hz/s",
            fontsize=7.5, color=ORANGE, va="bottom")
    a2.set_ylabel("Doppler rate (Hz/s)")
    a2.set_xlabel("Time from acquisition of signal (min)")
    a2.set_ylim(-950, 150)
    fig.text(0.99, 0.005, f"Max elevation {p['max_el_deg']:.1f} deg, pass {p['duration_s']/60:.1f} min; SGP4 from orbit.yaml TLE",
             ha="right", fontsize=7, color=GREY)
    fig.tight_layout()
    save(fig, "fig_v1_13_2_doppler")


if __name__ == "__main__":
    main()
