"""Fig 9.5 -- synthetic separation-type shock: time history and its SRS (Q = 10) against the
interface specification used in E-05 (ch09_srs)."""
import numpy as np
from _style import C, analysis, plt, save

r = analysis("ch09_srs")["we94"]
fig, (a1, a2) = plt.subplots(1, 2, figsize=(7.2, 3.4), gridspec_kw={"width_ratios": [1, 1.3]})
t = np.array(r["t"]) * 1e3
a1.plot(t, r["a"], color=C[0], lw=0.5)
a1.set_xlabel("Time (ms)")
a1.set_ylabel("Acceleration (g)")
a1.set_xlim(0, 15)
a1.grid(True, color="#e5e5e5", lw=0.6)
f = np.array(r["f_check"])
s = np.array(r["spec_check"])
a2.loglog(f, s, color="#444444", lw=1.6, label="Interface SRS specification")
a2.fill_between(f, s / 10**(3 / 20), s * 10**(3 / 20), color="#e5e5e5", lw=0, label="±3 dB about specification")
a2.loglog(f, r["srs_check"], color=C[1], lw=1.6, label="SRS of synthetic record, Q = 10")
a2.set_xlabel("Natural frequency (Hz)")
a2.set_ylabel("Peak absolute acceleration (g)")
a2.set_xlim(100, 10000)
a2.set_ylim(10, 3000)
a2.legend(fontsize=7, loc="lower right")
a2.grid(True, which="major", color="#e5e5e5", lw=0.6)
fig.tight_layout()
save(fig, "fig_s1_09_5_srs")
