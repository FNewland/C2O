"""Ch11: why planned retirements must be right-censored. A synthetic fleet (seed 11) with
true Weibull k = 2.0, lambda = 18 y; members alive at a planned retirement age of 12-16 y
are retired. Fitted with orrery.risk.core.forecast.weibull_survival_fit (censored ML)
three ways. Synthetic data; deterministic."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from orrery.risk.core import forecast as fc

OUT = pathlib.Path(__file__).resolve().parents[1] / "generated" / "ch11_weibull_censoring.pdf"
plt.rcParams.update({"font.size": 10.5, "axes.spines.top": False, "axes.spines.right": False})
rng = np.random.default_rng(11)
K, LAM, N, NOW = 2.0, 18.0, 80, 2026.0
launch = rng.uniform(1996, 2025, N)
life = LAM * rng.weibull(K, N)
retire_age = rng.uniform(12, 16, N)
age_now = NOW - launch
end = np.minimum.reduce([life, retire_age, age_now])
failed = (life <= retire_age) & (life <= age_now)
retired = (retire_age < life) & (retire_age <= age_now)
fits = {
    "censored (Orrery)": fc.weibull_survival_fit(end, failed),
    "retirements as failures": fc.weibull_survival_fit(end, failed | retired),
    "failures only, no censoring": fc.weibull_survival_fit(end[failed], np.ones(failed.sum(), bool)),
}
t = np.linspace(0, 40, 300)
fig, ax = plt.subplots(figsize=(6.0, 3.5))
ax.plot(t, fc.weibull_survival(t, K, LAM), color="0.4", lw=3.0, alpha=0.5, label=rf"true ($k={K:g}$, $\lambda={LAM:g}$ y)")
for (lab, (k, lam)), col, ls in zip(fits.items(), ("#0072B2", "#D55E00", "#009E73"), ("-", "--", ":")):
    ax.plot(t, fc.weibull_survival(t, k, lam), color=col, ls=ls, lw=1.6, label=rf"{lab}: $k={k:.2f}$, $\lambda={lam:.1f}$ y")
ax.set_xlabel("Age (years)")
ax.set_ylabel(r"Survival $S(t)$")
ax.set_ylim(0, 1.02)
ax.grid(True, color="0.9", lw=0.5)
ax.legend(frameon=False, fontsize=8.5, loc="upper right")
ax.text(0.5, 0.05, f"{N} members: {failed.sum()} failures, {retired.sum()} planned retirements, "
        f"{N - failed.sum() - retired.sum()} still working", fontsize=8.5, color="0.3")
fig.tight_layout()
fig.savefig(OUT, bbox_inches="tight", pad_inches=0.03)
if __name__ == "__main__":
    for k, v in fits.items():
        print(k, v)
