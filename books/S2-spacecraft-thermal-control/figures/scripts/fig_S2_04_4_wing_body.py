#!/usr/bin/env python3
"""Figure 4.4: wing-body view factors of EOSAT-1 against the solar-array drive angle (Monte Carlo).

Data: analysis/ch04_wing_body_vf.json. Output: figures/out/fig_S2_04_4_wing_body.png. CC BY 4.0.
"""
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
VOL = HERE.parents[1]
REPO = VOL.parents[1]
sys.dont_write_bytecode = True  # no __pycache__ outside the volume
sys.path.insert(0, str(REPO / "tools" / "c2o_core" / "src"))
from c2o_core.plotting import apply_style, COLORS, SERIES  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402

apply_style()
AN = VOL / "analysis"
OUT = VOL / "figures" / "out"


def save(fig, name):
    p = OUT / f"{name}.png"
    fig.savefig(p, dpi=200, bbox_inches="tight")
    print(p)
d = json.loads((AN / "ch04_wing_body_vf.json").read_text())
a = [r["a_deg"] for r in d["rows"]]
fig, ax = plt.subplots(figsize=(8, 4))
ax.plot(a, [r["F_py_to_wing"] for r in d["rows"]], "o-", color=COLORS["accent"], label="+Y face → wing (both sides)")
ax.plot(a, [b["F_earth_blocked"] for b in d["earth_blocking"]], "s-", color=COLORS["accent_3"], label="+Y face: Earth view hidden by the wing")
ax.plot(a, [r["F_front_to_py"] for r in d["rows"]], "^-", color=COLORS["accent_2"], label="wing front → +Y face")
ax.plot(a, [r["front"]["body+X"] for r in d["rows"]], "v-", color=COLORS["accent_4"], ms=4, lw=1, label="wing front → +X face")
ax.axhline(d["earth_blocking"][0]["F_earth"], color=COLORS["grey"], ls=":", lw=1, label="+Y face Earth view, no wing (0.2647)")
ax.set_xlabel("Solar-array drive angle a (deg); a = 90° at orbit noon")
ax.set_ylabel("View factor")
ax.set_xlim(0, 180)
ax.set_ylim(0, 0.45)
ax.legend(fontsize=7.5, loc="upper center", ncol=2)
save(fig, "fig_S2_04_4_wing_body")
