"""Lab 6 step 7: measured burst C/N0 against SGP4 elevation for the 401.025 MHz (T-MicroSat-2) and 437.25 MHz
(CANVAS) passes, with the step 1 budget (1 W, 0 dBi, Tsys 1932 K, 600 km). Uses lab06_check.py / lab06_link_budget.py
(reconstructions of the lost lab scripts) in this folder."""
from sr3_common import *
from lab06_check import run
from lab06_link_budget import budget
apply_style()
fig, axs = plt.subplots(1, 2, figsize=(W, 2.5), sharey=True, layout="constrained")
eg = np.linspace(5, 90, 200)
for ax, key, f, title in ((axs[0], "tms", 401.025e6, "401.025 MHz (T-MicroSat-2)"), (axs[1], "canvas", 437.25e6, "437.25 MHz (CANVAS)")):
    R = run(key)
    on = R["on"]
    ax.plot(eg, budget(eg, f=f)["cn0"], color=ORANGE, lw=1.2, label="budget, step 1")
    ax.plot(R["el"][on], R["CN0"][on], "o", ms=2.6, color=TEAL, mec="none", label="measured bursts")
    ax.set_title(title, fontsize=8); ax.set_xlabel("elevation of the burst (°)")
    ax.set_xlim(0, 92); ax.set_xticks([0, 30, 60, 90])
axs[0].set_ylim(30, 60); axs[0].set_ylabel("$C/N_0$ (dB-Hz)")
axs[0].legend(loc="lower right", handlelength=1.5)
save(fig, "lab06_cn0_vs_elevation")
