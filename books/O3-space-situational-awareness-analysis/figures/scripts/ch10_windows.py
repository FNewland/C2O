"""Ch10: re-entry window half-width vs time to the predicted re-entry for Orrery's
ensemble predictions and Space-Track TIP messages in the author's live snapshot of
13 Nov 2026 (aggregates of issue/nominal/window only, extracted to ch10_windows_data.json
next to this script). Deterministic."""
import json, pathlib
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

OUT = pathlib.Path(__file__).resolve().parents[1] / "generated" / "ch10_windows.pdf"
DATA = json.loads((pathlib.Path(__file__).resolve().parent / "ch10_windows_data.json").read_text())
plt.rcParams.update({"font.size": 10.5, "axes.spines.top": False, "axes.spines.right": False})
pts = {k: [tuple(x) for x in DATA[k] if x[0] > 0.02] for k in ("orrery", "spacetrack_tip")}
fig, ax = plt.subplots(figsize=(6.0, 3.6))
for src, col, mk, lab in (("orrery", "#0072B2", "o", "Orrery ensemble (p10-p90)/2"),
                          ("spacetrack_tip", "#D55E00", "^", "Space-Track TIP window")):
    a = np.array(sorted(pts[src]))
    ax.loglog(a[:, 0], a[:, 1], ls="none", marker=mk, ms=5, mfc="none", mec=col, mew=1.0,
              label=f"{lab} (n = {len(a)})")
x = np.logspace(-2, 3, 10)
ax.loglog(x, 0.2 * x, color="0.3", lw=1.0, ls="--", label=r"$\pm 20\,\%$ of time remaining")
ax.loglog(x, x, color="0.6", lw=0.8, ls=":", label=r"$\pm 100\,\%$")
ax.set_xlabel("Time from issue to predicted re-entry (days)")
ax.set_ylabel("Window half-width (days)")
ax.grid(True, which="major", color="0.9", lw=0.5)
ax.legend(frameon=False, fontsize=8.5, loc="upper left")
fig.tight_layout()
fig.savefig(OUT, bbox_inches="tight", pad_inches=0.03)