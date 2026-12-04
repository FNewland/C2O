#!/usr/bin/env python3
"""Figure 8.2 -- pneumatic stored energy of the EOSAT-1 tank over the blowdown."""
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
m = load("ch08_safety")
fig, ax = plt.subplots(figsize=(6.0, 3.4))
ax.fill_between(m.tank["curve_bar"], m.tank["curve_adi"], m.tank["curve_iso"], color=BAND)
ax.plot(m.tank["curve_bar"], m.tank["curve_iso"], color=BLUE, label="isothermal expansion (upper bound)")
ax.plot(m.tank["curve_bar"], m.tank["curve_adi"], color=ORANGE, label="adiabatic expansion, N$_2$ (gamma 1.4)")
for p, lab in ((22.0, "BOL 22.0 bar"), (9.33, "EOL 9.33 bar")):
    ax.axvline(p, color=GREY, ls=":", lw=0.8); ax.text(p - 0.2, 1700, lab, fontsize=7, ha="right", color=GREY)
ax.set_xlabel("Tank pressure (bar), isothermal blowdown"); ax.set_ylabel("Energy released to 1 atm (J)")
ax.set_ylim(0, 1800); ax.legend(frameon=False, fontsize=7.5, loc="lower right")
save(fig, "fig_d4_08_2_tank_energy")
