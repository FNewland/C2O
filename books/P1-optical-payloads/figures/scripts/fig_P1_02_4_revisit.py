#!/usr/bin/env python3
"""Figure 2.4 -- revisit-gap histogram at the equator and revisit versus latitude
(analysis/ch02_revisit.json)."""
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
VOL = HERE.parents[1]
REPO = HERE.parents[3]
sys.dont_write_bytecode = True   # no __pycache__ outside the volume (review 2026-12-03)
sys.path.insert(0, str(REPO / "tools" / "c2o_core" / "src"))
from c2o_core import plotting as cp  # noqa: E402
cp.apply_style()
import matplotlib.pyplot as plt  # noqa: E402

r = json.load(open(VOL / "analysis" / "ch02_revisit.json"))
fig, (a1, a2) = plt.subplots(1, 2, figsize=(10, 4.0))
gaps = np.array(r["gaps_equator"])
a1.hist(gaps, bins=np.arange(0, 23, 1), color=cp.COLORS["accent"], edgecolor="white", weights=np.ones_like(gaps) / gaps.size)
a1.set_xlabel("Gap between nadir-swath visits at the equator (days)")
a1.set_ylabel("Fraction of gaps")
lats = sorted(int(k) for k in r["lats"])
L = r["lats"]
a2.plot(lats, [L[str(k)]["mean_revisit_days"] for k in lats], "o-", label="mean revisit (simulation)", color=cp.COLORS["accent"])
a2.plot(lats, [L[str(k)]["coverage_estimate_days"] for k in lats], "s", mfc="none", label="coverage-fraction estimate", color=cp.COLORS["ink"])
a2.plot(lats, [L[str(k)]["max_gap_days"] for k in lats], "^--", label="longest gap", color=cp.COLORS["accent_2"])
a2.plot(lats, [L[str(k)]["cloud_wait_mc_days"] for k in lats], "d:", label="expected wait, 30 % clear", color=cp.COLORS["accent_3"])
a2.set_xlabel("Latitude (deg)")
a2.set_ylabel("Days")
a2.legend(fontsize=8)
cp.save(fig, "fig_P1_02_4_revisit", VOL / "figures" / "out")
