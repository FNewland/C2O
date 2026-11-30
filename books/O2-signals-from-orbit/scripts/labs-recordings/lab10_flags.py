"""Lab 10 figure 2: longest run of 0x7E flags in each detected burst and in each matched noise-only segment
(same lengths, identical chain). Runs the lab's own code (lab10_detect.py)."""
import os, runpy
from sr3_common import *
os.chdir(os.environ.get("SR3_TMP", "build/script_cache"))
G = runpy.run_path(os.path.join(OUT, "lab10_detect.py"))
apply_style()
sig, ctl = G["sig"], G["ctl"]
e = np.arange(-0.5, 9.5, 1)
fig, ax = plt.subplots(figsize=(W, 2.3), layout="constrained")
ax.hist(ctl, bins=e, color=LIGHT, edgecolor=GREY, lw=0.6, label=f"{len(ctl)} noise-only segments, same lengths, same chain")
ax.hist(sig, bins=e, histtype="stepfilled", color=MAG, alpha=0.75, edgecolor=MAG, lw=0.8, label=f"{len(sig)} detected bursts")
ax.set_xlim(-0.6, 8.6); ax.set_xticks(range(0, 9)); ax.set_ylim(0, 115)
ax.set_xlabel("longest run of 0x7E flags at 8-bit spacing"); ax.set_ylabel("count")
ax.set_title("Flags appear only where the energy detector fired")
ax.legend(loc="upper right", handlelength=1.4)
print("bursts: %d of %d with >= 3 flags, %d with >= 6; control max %d" % ((sig >= 3).sum(), len(sig), (sig >= 6).sum(), ctl.max()))
save(fig, "lab10_flags")
