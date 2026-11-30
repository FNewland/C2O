"""Ch11: launch-vehicle and ground-segment concentration (HHI) of the 15 critical systems
in Orrery's registry, as assessed in the author's live snapshot of 13 Nov 2026 (values
hard-coded from the assessment so the script is self-contained). Deterministic."""
import pathlib
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

OUT = pathlib.Path(__file__).resolve().parents[1] / "generated" / "ch11_hhi.pdf"
plt.rcParams.update({"font.size": 10.5, "axes.spines.top": False, "axes.spines.right": False})
DATA = [("GPS", 5000, 5000), ("Galileo", 5800, 5000), ("GLONASS", 8200, 10000), ("BeiDou", 10000, 10000),
        ("QZSS", 10000, 10000), ("NavIC", 10000, 10000), ("SBAS", 3800, 10000), ("Weather GEO", 2000, 2316),
        ("Weather LEO", 2350, 1701), ("EO disaster", 3000, 2190), ("Comms GEO", 3750, 10000),
        ("LEO broadband", 8134, 3388), ("Data relay", 3600, 3846), ("Crewed stations", 3250, 3469),
        ("Space-weather monitors", 5800, 3951)]
DATA.sort(key=lambda r: r[1])
y = np.arange(len(DATA))
fig, ax = plt.subplots(figsize=(6.2, 4.0))
ax.barh(y + 0.2, [r[1] for r in DATA], height=0.38, color="#0072B2", label="launch vehicles")
ax.barh(y - 0.2, [r[2] for r in DATA], height=0.38, color="#E69F00", hatch="////", edgecolor="white", lw=0,
        label="ground segment")
ax.axvline(1800, color="0.3", lw=1.0, ls="--")
ax.text(1850, len(DATA) - 0.4, "1,800", fontsize=8.5, color="0.3")
ax.set_yticks(y)
ax.set_yticklabels([r[0] for r in DATA], fontsize=9)
ax.set_xlabel("HHI (0-10,000)")
ax.set_xlim(0, 10500)
ax.legend(frameon=False, fontsize=9, loc="lower right")
fig.tight_layout()
fig.savefig(OUT, bbox_inches="tight", pad_inches=0.03)