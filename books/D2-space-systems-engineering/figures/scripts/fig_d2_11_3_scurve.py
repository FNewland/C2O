#!/usr/bin/env python3
"""Figure 11.3: EOSAT-1 cost S-curves, independent elements (H4) and common correlation 0.3
(re-drawn with the sampler of ch11_cpm.py, same seed and draws)."""
import json, pathlib, sys
import numpy as np
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[3] / "tools" / "c2o_core" / "src"))
from c2o_core.plotting import apply_style, save, COLORS, SERIES, plt  # noqa: E402
apply_style()
AN = HERE.parents[1] / "analysis"
import math, yaml  # noqa: E402
from scipy import stats  # noqa: E402
ext = yaml.safe_load(open(AN / "d2_extensions.yaml"))
r = json.load(open(AN / "ch11_results.json"))["11C"]
items = list(ext["bottom_up"].items()); N = ext["mc_draws"]
def run(rho):
    rng = np.random.default_rng(ext["mc_seed"]); k = len(items)
    C = np.full((k, k), rho); np.fill_diagonal(C, 1)
    Z = rng.standard_normal((N, k)) @ np.linalg.cholesky(C).T; U = stats.norm.cdf(Z); tot = np.zeros(N)
    for j, (n, (est, dist, s, _)) in enumerate(items):
        u, z = U[:, j], Z[:, j]
        if dist == "normal": x = est + s * est * z
        elif dist == "lognormal":
            q = math.log((1 + math.sqrt(1 + 4 * s * s)) / 2); x = est * np.exp(math.sqrt(q) * z)
        elif dist == "triangular":
            h = s * math.sqrt(6) * est; lo = est - h
            x = np.where(u < 0.5, lo + np.sqrt(u * 2 * h * h), est + h - np.sqrt((1 - u) * 2 * h * h))
        else:
            h = s * math.sqrt(3) * est; x = est - h + 2 * h * u
        tot += x
    return np.sort(tot)
fig, ax = plt.subplots(figsize=(7.5, 4.3))
y = np.arange(1, N + 1) / N
for rho, c, lab in ((0.0, COLORS["accent"], "independent elements"), (0.3, COLORS["accent_2"], "pairwise correlation 0.3")):
    t = run(rho); ax.plot(t, y, color=c, label=lab)
    key = "independent" if rho == 0 else "rho03"
    for p, pp in (("p50", 0.5), ("p80", 0.8)):
        ax.plot(r[key][p], pp, "o", color=c, ms=5)
        ax.text(r[key][p] + 15, pp - 0.05, f"{p.upper()} {r[key][p]:.0f}", color=c, fontsize=8)
ax.axvline(sum(v[0] for v in ext["bottom_up"].values()), color=COLORS["grey"], ls=":", lw=1)
ax.text(2112, 0.95, "point estimate", color=COLORS["grey"], fontsize=8)
ax.set_xlabel("Total project cost (kCAD 2025)"); ax.set_ylabel("Probability of not exceeding")
ax.set_xlim(1600, 2900); ax.set_ylim(0, 1); ax.legend(loc="lower right")
save(fig, "fig_d2_11_3_scurve", HERE.parent / "out", strict=False)
