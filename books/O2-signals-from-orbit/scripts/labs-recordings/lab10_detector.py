"""Lab 10 figure 1: the band statistic z over the whole T-MicroSat-2 pass with the threshold set on 2-28 s, and the
measured null distribution of z on the noise-only stretch against N(0,1). Runs the lab's own code (lab10_detect.py)."""
import os, runpy
from sr3_common import *
os.chdir(os.environ.get("SR3_TMP", "build/script_cache"))
G = runpy.run_path(os.path.join(OUT, "lab10_detect.py"))
apply_style()
t, z, thr, quiet, det, a = G["t"], G["z"], G["thr"], G["quiet"], G["det"], G["a"]
fig, (a1, a2) = plt.subplots(2, 1, figsize=(W, 3.45), layout="constrained", gridspec_kw=dict(height_ratios=[1.25, 1]))
a1.axvspan(2, 28, color=COLORS["band"], lw=0, zorder=0)
a1.plot(t, z, color=GREY, lw=0.3, zorder=1)
a1.plot(t[det], z[det], ".", ms=2.0, color=MAG, mec="none", zorder=2, label=f"above threshold ({len(a)} events)")
a1.axhline(thr, color=TEAL, lw=1.0, label=f"threshold {thr:.2f}, set on 2–28 s (shaded)")
a1.set_yscale("symlog", linthresh=10, linscale=1.2); a1.set_ylim(-2, 1500)
a1.set_yticks([0, 5, 10, 100]); a1.set_yticklabels(["0", "5", "10", "100"])
a1.set_xlim(-5, 305); a1.set_xlabel("time into the recording (s)"); a1.set_ylabel("band statistic z")
a1.set_title("Energy detector, 20.48 ms frames, 12 kHz band", fontsize=8)
a1.legend(loc="upper center", ncol=2, fontsize=7, markerscale=3, handlelength=1.2, columnspacing=1.0, borderaxespad=0.1)
zq = z[quiet]
a2.hist(zq, bins=np.arange(-4, 8.01, 0.1), density=True, color=LIGHT, label="noise-only stretch, measured")
g = np.linspace(-4, 8, 400)
a2.plot(g, np.exp(-g**2/2)/np.sqrt(2*np.pi), color=INK, lw=1.0, ls="--", label="N(0, 1): one white cell")
a2.axvline(thr, color=TEAL, lw=1.0)
a2.text(thr+0.12, 0.55, f"threshold\n{thr:.2f}", color=TEAL, fontsize=7.5, va="top")
a2.set_xlim(-4, 8); a2.set_ylim(0, 0.68); a2.set_xlabel("z on the noise-only stretch (2–28 s)"); a2.set_ylabel("density")
a2.legend(loc="upper left", fontsize=7, handlelength=1.4, borderaxespad=0.1)
save(fig, "lab10_detector")
