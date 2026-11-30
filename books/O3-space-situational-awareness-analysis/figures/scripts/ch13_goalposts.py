"""Fig. 13.1: linear and log goalpost scoring of two Orrery indicators (analytic).
Goalposts are those Orrery used on the live snapshot of 13 Nov 2026."""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

plt.rcParams.update({"font.size": 10.5, "axes.spines.top": False, "axes.spines.right": False,
                     "pdf.fonttype": 42, "svg.hashsalt": "book"})
C = ["#0072B2", "#D55E00", "#009E73", "#CC79A7"]


def gp(x, good, bad, log=False):
    x = np.asarray(x, float)
    if log:
        x, good, bad = np.log10(x), np.log10(good), np.log10(bad)
    return 10 * np.clip((x - good) / (bad - good), 0, 1)


fig, ax = plt.subplots(1, 2, figsize=(6.5, 2.7), constrained_layout=True)
# (a) collision rate, good = 2014 reconstruction, bad = 10x
g, b = 0.199, 1.99
x = np.geomspace(0.05, 5, 400)
ax[0].plot(x, gp(x, g, b, True), color=C[0], lw=2, label="log goalposts")
ax[0].plot(x, gp(x, g, b, False), color=C[1], lw=2, ls="--", label="linear goalposts")
v = 1.60
ax[0].plot([v], [gp(v, g, b, True)], "o", color=C[0], ms=6)
ax[0].plot([v], [gp(v, g, b, False)], "s", color=C[1], ms=6)
ax[0].annotate(f"now {v:.2f}/yr\nlog 9.0, linear 7.8", (v, 8.4), xytext=(0.06, 6.2), fontsize=9,
               arrowprops=dict(arrowstyle="-", color="0.4"))
for t, lab in ((g, "good\n(2014)"), (b, "bad\n(10x)")):
    ax[0].axvline(t, color="0.6", lw=0.8, ls=":")
    ax[0].text(t, 10.4, lab, ha="center", va="bottom", fontsize=8, color="0.3")
ax[0].set_xscale("log")
ax[0].set_xlabel("expected collisions per year")
ax[0].set_ylabel("score (0-10, higher = worse)")
ax[0].set_ylim(-0.3, 12)
ax[0].legend(frameon=False, loc="lower right", fontsize=8.5)
ax[0].set_title("(a) collision rate", fontsize=10.5, loc="left")
# (b) CRASH clock, higher is better: good = 2018 reconstruction, bad = /30
g, b = 19752.0, 19752.0 / 30
x = np.geomspace(1, 2e5, 400)
ax[1].plot(x, gp(x, g, b, True), color=C[0], lw=2)
ax[1].fill_betweenx([0, 10], 1, b, color="0.85", lw=0)
ax[1].text(25, 5, "clipped:\nevery value\nscores 10", fontsize=8.5, ha="center", color="0.25")
ax[1].plot([8.95], [10], "o", color=C[0], ms=6)
ax[1].annotate("now 9.0 days", (8.95, 10), xytext=(3, 7.5), fontsize=9,
               arrowprops=dict(arrowstyle="-", color="0.4"))
for t, lab in ((g, "good\n(2018)"), (b, "bad\n(/30)")):
    ax[1].axvline(t, color="0.6", lw=0.8, ls=":")
    ax[1].text(t, 10.4, lab, ha="center", va="bottom", fontsize=8, color="0.3")
ax[1].set_xscale("log")
ax[1].set_ylim(-0.3, 12)
ax[1].set_xlabel("CRASH clock (days)")
ax[1].set_title("(b) CRASH clock (higher is better)", fontsize=10.5, loc="left")
fig.savefig("figures/generated/ch13_goalposts.pdf", metadata={"CreationDate": None}, bbox_inches="tight", pad_inches=0.03)