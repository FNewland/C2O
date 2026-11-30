"""Lab 12 figure 1: the symbol-rate line in the squared FM-discriminator output, one burst (103.85 s) and the power
average of all ordinary beacon bursts. Runs the lab's own code (lab12_clock_lab.py; needs bursts.npy)."""
import os, runpy
from sr3_common import *
tmp = os.environ.get("SR3_TMP", "build/script_cache"); os.chdir(tmp)
if not os.path.exists("bursts.npy"):
    runpy.run_path(os.path.join(OUT, "lab10_detect.py"))
G = runpy.run_path(os.path.join(OUT, "lab12_clock_lab.py"))
apply_style()
fr, P1, Pall, m, segs, one = G["fr"], G["P1"], G["Pall"], G["m"], G["segs"], G["one"]
k = (fr > 1000) & (fr < 13500)
fig, (a1, a2) = plt.subplots(2, 1, figsize=(W, 3.0), sharex=True, sharey=True, layout="constrained")
for ax, P, col, title in ((a1, P1, GREY, f"one burst ({len(one)/G['fs']*1e3:.0f} ms)"),
                          (a2, Pall, TEAL, f"{len(segs)} bursts averaged in power")):
    ax.plot(fr[k]/1e3, 10*np.log10(P[k]), color=col, lw=0.4, rasterized=True)
    j = np.flatnonzero(m)[P[m].argmax()]
    ax.annotate(f"{fr[j]:.1f} Hz, {10*np.log10(P[j]):.1f} dB", xy=(fr[j]/1e3, 10*np.log10(P[j])), xytext=(10.4, 17),
                fontsize=7.5, color=MAG, va="center", arrowprops=dict(arrowstyle="-", color=MAG, lw=0.6, shrinkB=1))
    ax.set_title(title, fontsize=8); ax.set_ylabel("dB re median")
a1.set_ylim(-25, 22); a2.set_xlim(1, 13.5)
a2.set_xlabel("frequency in the squared-discriminator spectrum (kHz)")
save(fig, "lab12_line")
