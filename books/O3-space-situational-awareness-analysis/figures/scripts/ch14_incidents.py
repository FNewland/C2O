"""Fig. 14.2: (a) debris-producing incidents per year in Orrery's record with 90 % intervals and a
negative-binomial rate model with an exposure offset; (b) the F-N curve with its generalised
Pareto tail. Data: Orrery live snapshot, 13 Nov 2026 (curated incidents and the Secure World
Foundation ASAT sheet, CC BY-NC 4.0). Uses orrery.risk.incidents.analysis and
orrery.risk.core.forecast. Re-reads /tmp/w4live.db when present, else ch14_incidents_data.json."""
import json
import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.abspath(os.path.join(HERE, "..", "..", "..")))
CACHE = os.path.join(HERE, "ch14_incidents_data.json")
plt.rcParams.update({"font.size": 10.5, "axes.spines.top": False, "axes.spines.right": False, "pdf.fonttype": 42})
C = ["#0072B2", "#D55E00", "#009E73", "#CC79A7"]


def load():
    db = os.environ.get("W4_DB", "/tmp/w4live.db")
    if os.path.exists(db):
        from datetime import datetime, timezone
        os.environ["ORRERY_DB_URL"] = f"sqlite:///{db}"
        from orrery.store.schema import init_db
        from orrery.risk.incidents import analysis as an
        e = init_db()
        now = datetime(2026, 11, 13, tzinfo=timezone.utc)
        r = an.rates_by_year(e, classes=list(an.DEBRIS_CLASSES), now=now)
        f = an.fn_curve(e, cls=list(an.DEBRIS_CLASSES), now=now)
        d = {"rates": r, "fn": {k: f[k] for k in ("points", "tail", "recurrence", "years", "n")}}
        json.dump(d, open(CACHE, "w"), default=str)
        return d
    return json.load(open(CACHE))


d = load()
yrs = [y for y in d["rates"]["years"] if not y["partial"] and y["exposure"]]
Y = np.array([y["year"] for y in yrs])
n = np.array([y["count"] for y in yrs], float)
lo = np.array([y["lo"] for y in yrs])
hi = np.array([y["hi"] for y in yrs])
E = np.array([y["exposure"] for y in yrs], float) / 1000.0
from orrery.risk.core import forecast as F  # noqa: E402
X = (Y - 2000) / 10.0
fit_nb = F.fit_count_glm(n, E, X, family="negbin")
fit_p = F.fit_count_glm(n, E, X, family="poisson")
mu = E * np.exp(fit_nb.coef[0] + fit_nb.coef[1] * X)
print("NB coef", fit_nb.coef, "se", fit_nb.se, "alpha", fit_nb.alpha, "od", fit_nb.overdispersion)
print("Poisson coef", fit_p.coef, "se", fit_p.se, "pearson", fit_p.overdispersion)
print("rate per 1000 objects in 2000:", np.exp(fit_nb.coef[0]), "per decade factor", np.exp(fit_nb.coef[1]))
pred = F.predict_counts(fit_nb, [E[-1]], [[(2026 - 2000) / 10.0]], n_sims=4000, seed=1)
print("2026 predictive", pred["mean"], pred["p05"], pred["p95"], "E2025", E[-1])
print("dispersion", d["rates"]["dispersion"], d["rates"]["dispersion_p"], d["rates"]["method"])

fig, ax = plt.subplots(1, 2, figsize=(6.5, 2.9), constrained_layout=True, gridspec_kw={"width_ratios": [1.35, 1]})
ax[0].vlines(Y, lo, hi, color=C[0], lw=1.0, alpha=0.6, label="90 % interval (quasi-Poisson)")
ax[0].plot(Y, n, "o", color=C[0], ms=3, label="count")
ax[0].plot(Y, mu, color=C[1], lw=2, label="NB model, exposure offset")
ax[0].set_xlabel("year")
ax[0].set_ylabel("debris-producing incidents")
ax[0].legend(frameon=False, fontsize=8, loc="upper left")
pts = d["fn"]["points"]
x = np.array([p["x"] for p in pts])
r = np.array([p["rate"] for p in pts])
ax[1].step(x, r, where="post", color="0.2", lw=1.2, label="record (empirical)")
tail = d["fn"]["tail"]
if tail and tail.get("fitted"):
    cx = np.array([c["x"] for c in tail["curve"]])
    cr = np.array([c["rate"] for c in tail["curve"]])
    ax[1].plot(cx, cr, color=C[1], lw=2, ls="--", label=f"GPD tail ($\\xi$={tail['xi']:.2f})")
    ax[1].axvline(tail["threshold"], color="0.6", lw=0.8, ls=":")
for rec in d["fn"]["recurrence"]:
    if rec.get("period_lo") and rec.get("period_hi"):
        ax[1].vlines(rec["level"], 1 / rec["period_hi"], 1 / rec["period_lo"], color=C[2], lw=2.5)
ax[1].plot([], [], color=C[2], lw=2.5, label="90 % bootstrap range")
ax[1].set_xscale("log")
ax[1].set_yscale("log")
ax[1].set_xlabel("catalogued fragments $N$")
ax[1].set_ylabel("events per year with $\\geq N$")
ax[1].legend(frameon=False, fontsize=8, loc="lower left")
fig.savefig(os.path.join(HERE, "..", "generated", "ch14_incidents.pdf"), metadata={"CreationDate": None}, bbox_inches="tight", pad_inches=0.03)
for rec in d["fn"]["recurrence"]:
    print(rec.get("text"))
print(tail and {k: v for k, v in tail.items() if k != "curve"}, d["fn"]["years"], d["fn"]["n"])
