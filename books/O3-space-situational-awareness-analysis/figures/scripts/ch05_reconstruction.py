"""Ch05: survivor reconstruction of past years: share of the objects then in orbit that
still have a stored orbit (coverage), and the all-pairs collision rate raw and
coverage-corrected (1/coverage^2 and the geometric mean Orrery stores). Data: Orrery live
snapshot, 13 Nov 2026 (ch05_live.json). Run from book/: python figures/scripts/ch05_reconstruction.py"""
import json, pathlib
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
plt.rcParams.update({"font.size": 11})  # the book page is 4.4 in wide; figures are drawn ~6.3 in and scaled down

HERE = pathlib.Path(__file__).resolve().parent
OUT = HERE.parent / "generated" / "ch05_reconstruction.pdf"
r = json.load(open(HERE / "ch05_live.json"))["reconstruction"]
y = np.array([x["year"] for x in r])
cov = np.array([x["coverage"] for x in r])
raw = np.array([x["rate_all_pairs"] for x in r])
cor = raw / cov ** 2
fig, axs = plt.subplots(1, 2, figsize=(6.5, 2.9))
axs[0].plot(y, cov, "ko-", ms=3)
axs[0].set_ylim(0, 1)
axs[0].set_xlabel("Year (1 July)")
axs[0].set_ylabel("Coverage (stored orbit / in orbit)")
axs[1].semilogy(y, raw, color="#0072B2", marker="o", ms=3, label="raw (lower bound)")
axs[1].semilogy(y, cor, color="#D55E00", ls="--", marker="s", ms=3, label="raw / coverage$^2$")
axs[1].semilogy(y, np.sqrt(raw * cor), color="k", ls=":", label="geometric mean (stored)")
axs[1].set_xlabel("Year (1 July)")
axs[1].set_ylabel("Collisions per year, all pairs")
axs[1].legend(frameon=False, fontsize=8)
fig.tight_layout()
fig.savefig(OUT, bbox_inches="tight", pad_inches=0.03)
print("wrote", OUT)
