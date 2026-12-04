"""Fig 9.2 -- NEdT versus integration time and bandwidth (T_sys 1500 K), with the
gain-fluctuation floor for dG/G = 1e-4 and the EOSAT-1 what-if dwell."""
from figstyle_ch09_12 import apply_style, save, load_json, C, GREY
import matplotlib.pyplot as plt

apply_style()
d = load_json("ch09_radiometer.json")
f = d["fig92"]; r = d["results"]
fig, ax = plt.subplots(figsize=(6.2, 3.8))
for i, (lab, y) in enumerate(f["grid"].items()):
    ax.loglog(f["taus"], y, color=C[i], lw=1.4, label=f"B = {lab.replace('GHz',' GHz')}")
ax.loglog(f["taus"], f["grid_dg1e4"], color=GREY, lw=1.2, ls="--", label="B = 2 GHz, $\\Delta G/G = 10^{-4}$")
ax.axvline(r["tau_s"], color=GREY, lw=0.8, ls=":")
ax.plot([r["tau_s"]], [r["NEDT_total_power_K"]], "o", color=C[2], ms=5)
ax.annotate(f"EOSAT-1 what-if\n$\\tau$ = {r['tau_s']*1e3:.1f} ms, {r['NEDT_total_power_K']:.2f} K",
            (r["tau_s"], r["NEDT_total_power_K"]), xytext=(0.0012, 0.12), fontsize=7.5,
            arrowprops=dict(arrowstyle="-", color=GREY, lw=0.7))
ax.set_xlabel("Integration time $\\tau$ (s)")
ax.set_ylabel("NE$\\Delta$T (K)")
ax.legend(fontsize=7.5, loc="lower left", bbox_to_anchor=(0.55, 0.62))
save(fig, "fig_P2_9_3_nedt")
