#!/usr/bin/env python3
"""Figure 10.2 -- expected third-party loss E_c * V and the MPL-style bound (largest number
of casualties with probability >= 1e-7, 14 CFR 440.3) versus casualty expectation, against
the UK EUR 60 m baseline (UK-CAA-INS). V is the assumed EUR 10 m per casualty of
analysis/ch10_insurance_mpl.py; EOSAT-1 point from ch10_insurance_mpl.json.
Output: figures/out/fig_L1_10_2_expected_loss.png"""
import json
import math
import sys
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

VOL = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(VOL / "analysis"))
from ch10_insurance_mpl import poisson_tail, mpl_count  # noqa: E402

OUT = VOL / "figures" / "out" / "fig_L1_10_2_expected_loss.png"
d = json.loads((VOL / "analysis" / "ch10_insurance_mpl.json").read_text())
V = d["inputs"]["V_eur_assumed"]; UK = d["inputs"]["uk_baseline_eur"]
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 8.5})
ec = np.logspace(-7, -2, 400)
el = ec * V
mpl = np.array([mpl_count(lambda n, e=e: poisson_tail(e, n), 1e-7) * V for e in ec])
fig, ax = plt.subplots(figsize=(6.6, 3.8), dpi=200)
ax.loglog(ec, el, color="#2171b5", lw=1.6, label="expected loss  $E_c V$")
ax.step(ec, np.where(mpl > 0, mpl, np.nan), where="post", color="#6a51a3", lw=1.4,
        label="MPL-style bound (casualties with $P \\geq 10^{-7}$) $\\times V$")
ax.axhline(UK, color="#d94801", lw=1.2, ls="--", label="UK baseline insurance, €60 m (OSA)")
ax.axvline(1e-4, color="#777777", lw=0.9, ls=":")
ax.text(1.1e-4, 2e1, "1:10 000\ncriterion", fontsize=7, color="#555555")
e0 = d["spacecdf"]["casualty_expectation"]
ax.plot(e0, e0 * V, "o", color="#08306b", ms=5)
ax.annotate(f"EOSAT-1 screening\n$E_c$ = {e0:.2e}, E[L] = €{d['expected_loss_eur']:,}",
            xy=(e0, e0 * V), xytext=(2e-7, 3e3), fontsize=7, arrowprops=dict(arrowstyle="-", lw=0.6, color="#555555"))
ax.set_xlabel("casualty expectation of the re-entry, $E_c$")
ax.set_ylabel("amount (€, V = €10 m per casualty assumed)")
ax.set_ylim(1, 3e8)
ax.grid(True, which="major", color="#e5e5e5", lw=0.6)
for s in ["top", "right"]:
    ax.spines[s].set_visible(False)
ax.legend(fontsize=7, frameon=False, loc="lower right")
fig.tight_layout()
fig.savefig(OUT, dpi=200, facecolor="white")
print(OUT)
