"""Ch07: why the avoidance residual cannot be measured from public-orbit Pc. Share of the
summed Pc of Orrery's non-diluted Starlink conjunctions that lies below a manoeuvre
threshold, against the threshold. Data: Orrery live snapshot, 13 Nov 2026 (ch07_live.json).
Run from book/: python figures/scripts/ch07_residual.py"""
import json, pathlib
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
plt.rcParams.update({"font.size": 11})  # the book page is 4.4 in wide; figures are drawn ~6.3 in and scaled down

HERE = pathlib.Path(__file__).resolve().parent
OUT = HERE.parent / "generated" / "ch07_residual.pdf"
x = 10 ** np.array(json.load(open(HERE / "ch07_live.json"))["starlink_nondiluted_pc_log10"])
th = np.logspace(-10, -3, 300)
share = np.array([x[x < t].sum() for t in th]) / x.sum()
fig, axs = plt.subplots(1, 2, figsize=(6.5, 2.9))
axs[0].hist(np.log10(x), bins=np.arange(-12, -3, 0.25), color="#0072B2", edgecolor="k", lw=0.3)
axs[0].set_xlabel("$\\log_{10} P_c$ (public orbits)")
axs[0].set_ylabel("Events")
axs[1].semilogx(th, share, "k-", lw=1.5)
for t, ls, lab in [(3e-7, ":", "$3\\times10^{-7}$"), (1e-4, "--", "$10^{-4}$")]:
    for ax in axs:
        ax.axvline(np.log10(t) if ax is axs[0] else t, color="#D55E00", ls=ls, lw=1)
    axs[1].text(t * 1.3, 0.1, lab, fontsize=9, color="#D55E00")
axs[1].set_xlabel("Manoeuvre threshold")
axs[1].set_ylabel("Share of $\\Sigma P_c$ below threshold")
axs[1].set_ylim(0, 1.02)
fig.tight_layout()
fig.savefig(OUT, bbox_inches="tight", pad_inches=0.03)
print("wrote", OUT, len(x), share[np.searchsorted(th, 3e-7)])
