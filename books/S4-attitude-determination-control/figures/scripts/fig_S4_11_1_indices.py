"""Fig 11.1: APE, MPE and RPE read from a simulated FINE_POINT error history (body X)."""
import numpy as np
from _s4style import plt, data, save, C
b = data("ch11_budget.json")
E = np.array(b["fine4_E"]); x = E[:, 0]; t = np.arange(len(x))
fig, ax = plt.subplots(figsize=(7.4, 3.8))
ax.plot(t, x, color=C["accent"], lw=1.0, label="error about X, 1 s samples")
w0 = 445; W = 9
win = x[w0:w0 + W]; m = win.mean()
ax.axvspan(w0, w0 + W - 1, color=C["band_2"])
ax.hlines(m, w0 - 40, w0 + W + 40, color=C["accent_2"], lw=1.5)
ax.annotate("MPE: window mean", (w0 + W + 40, m), (w0 + 110, -48), fontsize=8, arrowprops=dict(arrowstyle="->", lw=0.8))
k = int(np.argmax(np.abs(win - m)))
ax.annotate("RPE: largest excursion\nfrom the window mean", (w0 + k, win[k]), (w0 + 150, 30), fontsize=8,
            arrowprops=dict(arrowstyle="->", lw=0.8))
j = int(np.argmax(np.abs(x)))
ax.annotate("APE: instantaneous\nerror", (j, x[j]), (j - 260 if j > 300 else j + 60, x[j] * 0.85), fontsize=8,
            arrowprops=dict(arrowstyle="->", lw=0.8))
ax.axhline(0, color=C["ink"], lw=0.5)
ax.set_xlabel("Time in FINE_POINT (s)"); ax.set_ylabel("Error about body X (arcsec)")
ax.set_xlim(0, len(x)); ax.legend(fontsize=8, loc="lower right")
save(fig, "fig_S4_11_1_indices")
