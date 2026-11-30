"""Ch04: growth of GP position error with propagation span, measured against CelesTrak
SupGP (operator-derived) for the same objects, LEO only: binned robust 1-sigma radial,
along-track and cross-track residuals, Orrery's literature error model and the refit
(orrery calibrate-errors, orrery.analytics.error_calibration).

Data: Orrery live snapshot, 13 Nov 2026 (aggregate bin statistics only; no element sets are
reproduced). With the snapshot database present (ORRERY_BOOK_LIVE_DB, default
/tmp/w1/live.db; opened read-only) the bins are rebuilt (about 30 s) and cached in
ch04_error_growth.json; otherwise the cache is used. Deterministic.
Run from book/: python figures/scripts/ch04_error_growth.py
"""
import json, os, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker

HERE = pathlib.Path(__file__).resolve().parent
OUT = HERE.parent / "generated" / "ch04_error_growth.pdf"
CACHE = HERE / "ch04_error_growth.json"
DB = os.environ.get("ORRERY_BOOK_LIVE_DB", "/tmp/w1/live.db")


def build():
    os.environ["ORRERY_ERROR_FIT"] = "literature"
    from sqlalchemy import create_engine
    from orrery.analytics import error_calibration as ec
    from orrery.state import errors
    eng = create_engine(f"sqlite:///file:{DB}?mode=ro&uri=true", future=True)
    gp, sup = ec.load_states(eng)
    samples = ec.pair_samples(gp, sup)
    out = {"inputs": {"gp_states": len(gp), "supgp_states": len(sup), "samples": len(samples),
                      "objects": len({s["norad_id"] for s in samples})}, "regimes": {}}
    for reg in ("LEO", "MEO"):
        ss = [s for s in samples if s["regime"] == reg]
        if len(ss) < 100:
            continue
        fit = ec.fit_regime(ss, reg)
        dt = np.array([s["dt_days"] for s in ss])
        res = np.array([s["res"] for s in ss])
        boost = np.array([ec._boost(reg, s.get("perigee_km")) for s in ss])
        res[:, 1] = res[:, 1] / boost
        age = np.array([s["ref_age_days"] for s in ss])
        ref = errors.sigma_rtn(errors.REGIMES.index(reg), errors.SOURCE_CLASSES.index("supgp"), age,
                               table=errors.literature_array()) ** 2
        bins = {}
        for k, comp in enumerate("RTN"):
            c, s, n = ec.binned_sigma(dt, res[:, k], ref_var=ref[:, k])
            bins[comp] = {"dt": c.tolist(), "sigma": s.tolist(), "n": n.tolist()}
        out["regimes"][reg] = {"fit": fit, "bins": bins,
                               "share_boosted": float((boost > 1).mean())}
    return out


if os.path.exists(DB):
    data = build()
    CACHE.write_text(json.dumps(data, indent=0, default=float))
else:
    data = json.loads(CACHE.read_text())


def model(c, dt, k):
    r0, t0, n0, r1, t1, n1, t2 = c
    if k == 0:
        return np.sqrt(r0**2 + (r1 * dt) ** 2)
    if k == 1:
        return np.sqrt(t0**2 + (t1 * dt) ** 2 + (t2 * dt**2) ** 2)
    return np.sqrt(n0**2 + (n1 * dt) ** 2)


plt.rcParams.update({"font.size": 10.5, "axes.spines.top": False, "axes.spines.right": False})
fig, axs = plt.subplots(1, 3, figsize=(6.5, 2.6), sharex=True)
leo = data["regimes"]["LEO"]
x = np.linspace(0, 7, 200)
for k, (comp, name) in enumerate(zip("RTN", ["Radial", "Along-track", "Cross-track"])):
    ax = axs[k]
    b = leo["bins"][comp]
    ax.plot(b["dt"], b["sigma"], "o", color="black", ms=3.5, label="Measured (binned)")
    ax.plot(x, model(leo["fit"]["literature"], x, k), color="#0072B2", ls="--", lw=1.4,
            label="Literature model")
    ax.plot(x, model(leo["fit"]["coeffs"], x, k), color="#D55E00", ls="-", lw=1.4, label="Refit")
    ax.set_yscale("log")
    ax.yaxis.set_major_locator(matplotlib.ticker.LogLocator(subs=(1.0, 2.0, 5.0)))
    ax.yaxis.set_major_formatter(matplotlib.ticker.FormatStrFormatter("%g"))
    ax.yaxis.set_minor_formatter(matplotlib.ticker.NullFormatter())
    xmax = max(b["dt"])
    ax.axvspan(xmax, 7, color="0.5", alpha=0.10, lw=0)
    ax.text(0.97, 0.04, "extrapolated", transform=ax.transAxes, ha="right", fontsize=7.5, color="0.35")
    ax.text(0.03, 0.97 if k else 0.62, f"({'abc'[k]}) {name}", transform=ax.transAxes, va="top", fontsize=9)
    ax.set_xlabel("Days from GP epoch")
    ax.grid(True, which="both", color="0.93", lw=0.5)
axs[0].set_ylabel(r"1$\sigma$ position error (km)")
axs[0].legend(frameon=False, fontsize=8.5, loc="upper left", bbox_to_anchor=(0.0, -0.32), ncol=3)
fig.tight_layout()
fig.savefig(OUT, bbox_inches="tight", pad_inches=0.03)
print("wrote", OUT, json.dumps(data["inputs"]))
for reg, d in data["regimes"].items():
    print(reg, "fit", d["fit"]["coeffs"], "lit", d["fit"]["literature"], d["fit"]["n_samples"],
          d["fit"]["n_objects"], "boosted", round(d["share_boosted"], 3))
    for comp in "RTN":
        print("  ", comp, [round(v, 2) for v in d["bins"][comp]["dt"]], [round(v, 2) for v in d["bins"][comp]["sigma"]])
