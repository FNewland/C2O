#!/usr/bin/env python3
"""Figure 5.2 -- EOSAT-1 bus-voltage protection ladder and the eps_undervoltage cascade."""
import contextlib, importlib.util, io, sys
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager

VOL = Path(__file__).resolve().parents[2]
OUT = VOL / "figures" / "out"
INK, BLUE, ORANGE, GREEN, PURPLE, GREY, BAND = "#1f1f1f", "#1f4e79", "#c55a11", "#2e7d32", "#6a1b9a", "#6e6e6e", "#e8eef5"
_fams = {f.name for f in font_manager.fontManager.ttflist}
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9,
                     "axes.edgecolor": INK, "axes.labelcolor": INK, "xtick.color": INK, "ytick.color": INK,
                     "axes.spines.top": False, "axes.spines.right": False, "figure.facecolor": "white",
                     "axes.facecolor": "white", "savefig.facecolor": "white"})


def load(name):
    spec = importlib.util.spec_from_file_location(name, VOL / "analysis" / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    argv, sys.argv = sys.argv, [str(spec.origin)]
    with contextlib.redirect_stdout(io.StringIO()):
        spec.loader.exec_module(mod)
    sys.argv = argv
    return mod


def save(fig, name):
    fig.savefig(OUT / f"{name}.png", dpi=200, bbox_inches="tight", pad_inches=0.05)
    print("wrote", OUT / f"{name}.png")
m = load("ch05_fmeca")
fig, (a1, a2) = plt.subplots(1, 2, figsize=(7.2, 3.0), gridspec_kw=dict(width_ratios=[1.25, 1]))
soc = [0, 100]; v = [m.v0, m.v100]
a1.plot(soc, v, color=BLUE, lw=1.4)
for (name, vv, s), col, dy in zip(m.ladder_soc, [GREEN, ORANGE, PURPLE, INK], [0.3, -0.3, 0.3, -0.35]):
    a1.axhline(vv, color=col, lw=0.8, ls="--")
    a1.plot([s], [vv], "o", color=col, ms=4)
    a1.text(50, vv + dy, f"{vv:.1f} V = {s:.1f} % SoC: {name.split(' (')[1].rstrip(')')}", fontsize=6.4, va="center", color=col)
a1.set_xlim(0, 100); a1.set_ylim(24, 34); a1.set_xlabel("State of charge (%)"); a1.set_ylabel("Battery OCV (V)")
a1.set_title("Protection ladder (linear OCV, eps.yaml)", fontsize=8.5, loc="left")
tl = m.timeline
a2.set_xlim(-0.5, 9.5); a2.set_ylim(-0.5, len(tl) + 0.8)
a2.plot([0, m.t_fire], [len(tl), len(tl)], color=GREY, lw=3)
a2.text(0, len(tl) + 0.35, f"bus < {m.casc['threshold']} V, persists {m.t_fire:.0f} s", fontsize=6.8, color=INK)
for i, (ts, sub, act) in enumerate(tl):
    y = len(tl) - 1 - i
    a2.plot([m.t_fire, ts], [y, y], color=BLUE, lw=1)
    a2.plot([ts], [y], "s", color=ORANGE, ms=5)
    a2.text(ts + 0.2, y, f"{sub}: {act}", fontsize=6.8, va="center")
a2.set_yticks([]); a2.spines["left"].set_visible(False)
a2.set_xlabel("Time after threshold crossing (s)")
a2.set_title("Cascade (fault_propagation.yaml)", fontsize=8.5, loc="left")
save(fig, "fig_d4_05_2_cascade")
