#!/usr/bin/env python3
"""Figure 11.4: EVM status at month 15 (X-11): PV curve (beta(2, b) fitted to PV = 55 % of BAC at
month 15), EV and AC drawn proportional to PV before the status date (illustrative), forecasts."""
import json, pathlib, sys
import numpy as np
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[3] / "tools" / "c2o_core" / "src"))
from c2o_core.plotting import apply_style, save, COLORS, SERIES, plt  # noqa: E402
apply_style()
AN = HERE.parents[1] / "analysis"
from scipy import special  # noqa: E402
r = json.load(open(AN / "ch11_results.json"))["11D"]
T, t, bac = 31, 15, r["bac"]
m = np.linspace(0, 36, 361)
PV = bac * special.betainc(2, r["beta_b"], np.clip(m / T, 0, 1))
fig, ax = plt.subplots(figsize=(8, 4.5))
ax.plot(m, PV, color=COLORS["accent"], label="Planned value (PV)")
mm = m[m <= t]; pv_ = bac * special.betainc(2, r["beta_b"], mm / T)
ax.plot(mm, pv_ * r["ev"] / r["pv"], color=COLORS["accent_3"], label="Earned value (EV)")
ax.plot(mm, pv_ * r["ac"] / r["pv"], color=COLORS["accent_2"], label="Actual cost (AC)")
ax.plot([t, r["forecast_spi"]], [r["ac"], r["eac"]["cpi"]], color=COLORS["accent_2"], ls="--", lw=1.2, label="Forecast to EAC = BAC/CPI")
ax.axhline(bac, color=COLORS["grey"], lw=0.8, ls=":"); ax.text(32.2, bac + 20, f"BAC {bac:.0f}", fontsize=8, color=COLORS["grey"])
ax.axhline(r["eac"]["cpi"], color=COLORS["accent_2"], lw=0.8, ls=":"); ax.text(24, r["eac"]["cpi"] + 20, f"EAC {r['eac']['cpi']:.0f}", fontsize=8, color=COLORS["accent_2"])
ax.axvline(t, color=COLORS["ink"], lw=0.8); ax.text(t + 0.3, 80, "status\nmonth 15", fontsize=8)
ax.annotate("", (r["t_es"], r["ev"]), (t, r["ev"]), arrowprops=dict(arrowstyle="<-", color=COLORS["accent_3"]))
ax.text(r["t_es"] - 0.3, r["ev"] + 25, f"ES = {r['t_es']:.1f}", ha="right", fontsize=8, color=COLORS["accent_3"])
ax.set_xlabel("Months from Phase B kick-off"); ax.set_ylabel("kCAD 2025 (Phase B-D development)")
ax.set_xlim(0, 36); ax.set_ylim(0, 1650); ax.legend(loc="lower right", fontsize=8)
save(fig, "fig_d2_11_4_evm", HERE.parent / "out", strict=False)
