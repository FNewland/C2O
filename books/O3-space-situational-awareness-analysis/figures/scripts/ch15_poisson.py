"""Fig. 15.2: probability of at least one event in a year, P = 1 - exp(-lambda), for a known rate
and for an uncertain rate (lognormal with the same mean, sigma = 0.5 and 1.0): uncertainty about
the rate lowers P(at least one) for a given mean (Jensen). Analytic / numerical."""
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
plt.rcParams.update({"font.size": 10.5, "axes.spines.top": False, "axes.spines.right": False, "pdf.fonttype": 42})
C = ["#0072B2", "#D55E00", "#009E73"]
m = np.geomspace(0.01, 20, 300)
z = np.linspace(-6, 6, 4001)
w = np.exp(-z ** 2 / 2)
w /= w.sum()
fig, ax = plt.subplots(figsize=(6.5, 2.7), constrained_layout=True)
ax.plot(m, 1 - np.exp(-m), color=C[0], lw=2, label="rate known")
for sig, col, ls in ((0.5, C[1], "--"), (1.0, C[2], "-.")):
    lam = m[:, None] * np.exp(sig * z[None, :] - sig ** 2 / 2)
    p = (w[None, :] * (1 - np.exp(-lam))).sum(1)
    ax.plot(m, p, color=col, lw=2, ls=ls, label=f"rate lognormal, $\\sigma$ = {sig}")
for x, lab in ((1.16, "1.16/yr"),):
    ax.axvline(x, color="0.6", lw=0.8, ls=":")
    ax.text(x * 1.05, 0.05, lab, fontsize=8.5, color="0.3")
ax.set_xscale("log")
ax.set_xlabel("expected events per year (mean of the rate)")
ax.set_ylabel("P(at least one in a year)")
ax.legend(frameon=False, fontsize=8.5, loc="upper left")
fig.savefig(os.path.join(HERE, "..", "generated", "ch15_poisson.pdf"), metadata={"CreationDate": None}, bbox_inches="tight", pad_inches=0.03)