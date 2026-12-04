#!/usr/bin/env python3
"""Figure 1.2: EOSAT-1 project lifecycle, phases and reviews (X-07 milestones in
analysis/d2_extensions.yaml; T0 = orbit.yaml t0_epoch)."""
import datetime as dt, pathlib, sys
import yaml
ROOT = pathlib.Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / "tools/c2o_core/src"))
from c2o_core.plotting import apply_style, COLORS
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
apply_style()
VOL = pathlib.Path(__file__).resolve().parents[2]
ms = {k: (v if isinstance(v, dt.date) else dt.date.fromisoformat(str(v)))
      for k, v in yaml.safe_load(open(VOL / "analysis/d2_extensions.yaml"))["milestones"].items()}
phases = [("B", "KO_phaseB", "PDR"), ("C", "PDR", "CDR"), ("D", "CDR", "ORR"), ("E", "ORR", "ELR"), ("F", "ELR", "MCR")]
fig, ax = plt.subplots(figsize=(11, 3.6))
col = [COLORS["accent"], COLORS["accent_6"], COLORS["accent_2"], COLORS["accent_3"], COLORS["accent_4"]]
for i, (p, a, b) in enumerate(phases):
    ax.barh(1.0, (ms[b] - ms[a]).days, left=mdates.date2num(ms[a]), height=0.45, color=col[i], alpha=0.85)
    mid = ms[a] + (ms[b] - ms[a]) / 2
    ax.text(mdates.date2num(mid), 1.0, f"Phase {p}" if p != "F" else "F", ha="center", va="center", color="white", fontsize=9, weight="bold")
LAB = {  # label date and level, chosen to keep labels apart
    "KO_phaseB": ("2024-01-08", 0), "SRR": ("2024-04-20", 1), "PDR": ("2024-08-01", 0),
    "CDR": ("2025-03-17", 0), "QR": ("2026-01-05", 0), "AR": ("2026-02-15", 2),
    "ORR": ("2026-05-15", 1), "FRR": ("2026-08-10", 2), "LRR": ("2026-11-01", 1),
    "T0": ("2027-02-01", 2), "CRR": ("2027-04-01", 0), "ELR": ("2028-08-21", 0), "MCR": ("2028-12-10", 1)}
for r, (d, lev) in LAB.items():
    x = mdates.date2num(ms[r]); xl = mdates.date2num(dt.date.fromisoformat(d))
    y = 0.42 - 0.27 * lev
    ax.plot([x, x, xl], [0.77, y + 0.12, y + 0.05], color=COLORS["grey"], lw=0.7)
    ax.plot(x, 0.77, marker="v", color=COLORS["accent_2"] if r == "T0" else COLORS["ink"], ms=6)
    lab = {"T0": "Launch (T0)", "KO_phaseB": "Phase B kick-off"}.get(r, r)
    ax.text(xl, y, f"{lab}\n{ms[r]:%d %b %y}", ha="center", va="top", fontsize=7.2)
ax.set_ylim(-0.38, 1.3); ax.set_yticks([])
ax.xaxis.set_major_locator(mdates.MonthLocator(bymonth=[1, 7]))
ax.xaxis.set_major_formatter(mdates.DateFormatter("%b %Y"))
ax.spines["left"].set_visible(False); ax.grid(axis="y", visible=False)
ax.set_xlim(mdates.date2num(dt.date(2023, 11, 1)), mdates.date2num(dt.date(2029, 1, 31)))
fig.savefig(VOL / "figures/out/fig_d2_01_2_eosat_gantt.png", dpi=200, bbox_inches="tight")
print("wrote fig_d2_01_2_eosat_gantt.png")
