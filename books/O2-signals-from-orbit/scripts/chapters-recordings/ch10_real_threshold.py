"""ch10_real_threshold: Worked example 10.2. Left: measured null distribution of the 12 kHz band statistic on
2-28 s against a naive N(0,1); the 0.998 quantile is the threshold. Right: the statistic over 24-44 s.
Pipeline as printed in Lab 10, steps 1-4 (lab10_pipeline.py)."""
from sfo_data import *
from lab10_pipeline import run
import matplotlib.pyplot as plt
from scipy.stats import norm
apply_style()
d = run(); t, z = d["t"], d["z"]
quiet = (t > 2) & (t < 28)
thr = np.quantile(z[quiet], 1 - 2e-3)
first = (t > 2) & (t < 32)
print("frames %d, mean %.2f sd %.2f, thr %.2f, peak in 2-32 s %.1f at %.2f s"
      % (quiet.sum(), z[quiet].mean(), z[quiet].std(), thr, z[first].max(), t[first][z[first].argmax()]))
fig, (a, b) = plt.subplots(1, 2, figsize=(4.43, 2.45))
a.hist(z[quiet], bins=np.arange(-1, 10.01, 0.1), density=True, color=LIGHT, label="measured")
u = np.linspace(-4, 10, 400)
a.plot(u, norm.pdf(u), color=INK, lw=1.0, label="N(0, 1)")
a.axvline(thr, color=TEAL, lw=1.2)
a.text(thr + 0.3, 0.40, "threshold\nz = %.2f" % thr, color=TEAL, fontsize=7.5, va="top")
a.set_xlim(-4, 10); a.set_ylim(0, 0.95)
a.set_xlabel("band statistic z"); a.set_ylabel("density")
a.set_title("Null measured on 2–28 s")
a.legend(loc="upper left", handlelength=1.2, borderaxespad=0.1)
k = (t >= 24) & (t <= 44)
b.plot(t[k], z[k], color=GREY, lw=0.5)
hi = k & (z > thr)
b.plot(t[hi], z[hi], "o", ms=2.0, color=MAG, mec="none", label="above threshold")
b.axhline(thr, color=TEAL, lw=1.0)
b.set_yscale("symlog", linthresh=10, linscale=1.0)
b.set_ylim(-1, 300); b.set_yticks([0, 5, 10, 100]); b.set_yticklabels(["0", "5", "10", "100"])
b.set_xlim(23.5, 44.5)
i28 = np.argmax(np.where((t > 28) & (t < 29.5), z, -9))
b.annotate("0.23 s burst in\nthe 'quiet' stretch", xy=(t[i28], z[i28]), xytext=(25, 140), fontsize=7.5,
           arrowprops=dict(arrowstyle="-", lw=0.6, color=INK))
b.set_xlabel("time into the recording (s)"); b.set_ylabel("z")
b.set_title("Applied to 24–44 s")
fig.tight_layout(w_pad=1.0)
save(fig, "ch10_real_threshold")
