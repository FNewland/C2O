"""Fig 9.3: dump time (20 to 5 mN m s) against desaturation gain k/2n."""
import math
import numpy as np
from _s4style import plt, data, save, C
d = data("ch09_desat.json"); sim = data("ch09_sim_dump.json")
n2 = 2 * 1.1037e-3
ks = sorted(float(k) for k in d["sweep"])
t5 = [d["sweep"][k]["t5_mean"] for k in sorted(d["sweep"], key=float)]
t5x = [d["sweep"][k]["t5_max"] for k in sorted(d["sweep"], key=float)]
x = np.array(ks) / n2
fig, ax = plt.subplots(figsize=(7.0, 4.0))
ok = [i for i, v in enumerate(t5) if v is not None]
ax.plot(x[ok], np.array(t5)[ok] / 60, "o-", color=C["accent"], label="Independent 3-D model, mean of 12 cases")
ax.plot(x[ok], np.array(t5x)[ok] / 60, "v", color=C["accent"], ms=4, label="same, slowest case")
kk = np.logspace(-4, 0.5, 300)
wB = n2
def rate(k): return k / 2 if k <= 2 * wB else (k / 2) * (1 - math.sqrt(1 - (2 * wB / k) ** 2))
ax.plot(kk / n2, [math.log(4) / rate(k) / 60 for k in kk], color=C["grey"], ls="--", label="Planar closed form")
ax.plot(kk / n2, 2 * math.log(4) / kk / 60, color=C["grey_light"], lw=1, label="free-running asymptote 2 ln4 / k")
ax.plot(kk / n2, kk * math.log(4) / wB ** 2 / 60, color=C["grey_light"], lw=1, ls=":", label=r"locked asymptote k ln4 / $\omega_B^2$")
ax.axhline(0.020 / (1.6 * 30e-6) / 60, color=C["accent_4"], lw=1)
ax.text(0.12, 0.020 / (1.6 * 30e-6) / 60 * 0.82, "rod torque limit, 417 s at 30 µT", fontsize=8, color=C["accent_4"])
for key, mk in (("B", "s"), ("C", "D")):
    r = sim[key]
    ax.plot(r["k"] / n2, r["t5"] / 60, mk, color=C["accent_2"], ms=7, label=f"Simulator, k = {r['k']} s$^{{-1}}$")
ax.axvline(0.002 / n2, color=C["accent_3"], lw=1.2); ax.text(0.002 / n2 * 1.05, 140, "configured", rotation=90, fontsize=8, color=C["accent_3"])
ax.set_xscale("log"); ax.set_ylim(0, 160); ax.set_xlim(0.08, 30)
ax.set_xlabel("Desaturation gain k / 2n"); ax.set_ylabel("Time from 20 to 5 mN m s (min)")
ax.legend(fontsize=7.5, loc="upper center", ncol=2)
save(fig, "fig_S4_09_3_desat_gain")
