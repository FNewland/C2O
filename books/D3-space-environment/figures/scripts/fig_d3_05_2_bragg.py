"""Figure 5.2: Bragg curve of a 50 MeV proton in aluminium: CSDA and with range straggling
(Gaussian, sigma = 1.2 % of the range [ESTIMATE])."""
import numpy as np
import matplotlib.pyplot as plt
from _style_ch05_08 import setup, save, load
setup()
ch05 = load("ch05", "ch05_range_energy.py")
x, E, S = ch05.bragg_curve(50.0, "Al", n=6000)
mm = x / 2.699 * 10
grid = np.linspace(-mm[-1] * 0.1, mm[-1] * 1.08, 3300)
Sg = np.interp(grid, mm, S, left=S[0], right=0)
sig = 0.012 * mm[-1]
k = np.exp(-0.5 * ((grid - grid.mean()) / sig) ** 2); k /= k.sum()
# straggling: convolve the per-proton profile with the end-point distribution
Ss = np.convolve(Sg, k[::-1], mode="same")
fig, ax = plt.subplots(figsize=(6.4, 4.0))
ax.plot(mm, S, label="CSDA (single proton)")
m = grid >= 0
ax.plot(grid[m], Ss[m], label="with range straggling (1.2 % of range)")
ax.set_ylim(0, 120)
ax.set_xlabel("Depth in aluminium (mm)"); ax.set_ylabel(r"Stopping power (MeV cm$^2$/g)")
ax.axvline(2.5, color="0.4", ls="--", lw=1); ax.text(2.7, 60, "EOSAT-1 wall", fontsize=9, color="0.3")
ax.legend(loc="upper left")
print("straggled peak/entry:", Ss[m].max() / S[0])
save(fig, "fig_d3_05_2_bragg.png")
