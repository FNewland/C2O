"""Fig 9.2: detumble time against B-dot gain."""
import numpy as np
from _s4style import plt, data, save, C
g = data("ch09_bdot_gain.json"); s = data("ch09_sim_bdot.json")["summary"]
ks = sorted(float(k) for k in g if not k.startswith("kopt"))
mean = [g[str(k) if str(k) in g else f"{k:.1f}"]["mean"] for k in ks]
def get(k): 
    for key in g:
        if not key.startswith("kopt") and abs(float(key) - k) < 1: return g[key]
mean = [get(k)["mean"] for k in ks]; lo = [get(k)["min"] for k in ks]; hi = [get(k)["max"] for k in ks]
fig, ax = plt.subplots(figsize=(7.0, 4.0))
ax.fill_between(ks, np.array(lo) / 60, np.array(hi) / 60, color=C["band"], label="Independent model, range of 8 initial conditions")
ax.plot(ks, np.array(mean) / 60, "o-", color=C["accent"], label="Independent model, mean")
for key, v in s.items():
    k = float(key)
    ax.errorbar([k], [v["mean"] / 60], yerr=[[(v["mean"] - v["min"]) / 60], [(v["max"] - v["mean"]) / 60]],
                fmt="s", color=C["accent_2"], capsize=3, label="Simulator, 6 runs" if key == "500000.0" else None)
for key, lab in (("kopt_0.18", "planar estimate, $I_{max}$"), ("kopt_0.06", "planar estimate, $I_{min}$")):
    ax.axvline(g[key], color=C["grey"], ls="--", lw=1)
    ax.text(g[key] * 1.05, 150, lab, rotation=90, fontsize=8, color=C["grey"], va="top")
ax.axvline(5e5, color=C["accent_3"], lw=1.2); ax.text(5.3e5, 6, "configured", rotation=90, fontsize=8, color=C["accent_3"])
ax.set_xscale("log"); ax.set_ylim(0, 160)
ax.set_xlabel("B-dot gain k (A m² per T/s)"); ax.set_ylabel("Time to DETUMBLE exit (min)")
ax.legend(fontsize=8, loc="upper center", bbox_to_anchor=(0.62, 1.0))
save(fig, "fig_S4_09_2_gain_sweep")
