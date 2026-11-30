"""appD_canvas_frameclock: CANVAS, recording time against the spacecraft's own timestamps (six beacons), and the
loss per interval. Data: `python -m satlink.cli.integrity canvas_chan100k.cf32 --fs 1e5 --decode canvas --json-out`
(run here on 28 Nov 2026 from the repo snapshot; output cached in ../tmp/canvas_int.json)."""
import os, subprocess
from _sr1 import *
import numpy as np
cache = os.path.join(OUT, "..", "tmp", "canvas_int.json")
if not os.path.exists(cache):
    subprocess.run(["python3", "-m", "satlink.cli.integrity", DATA + "/recordings/canvas_chan100k.cf32", "--fs", "1e5",
                    "--decode", "canvas", "--json-out", cache, "--quiet"], env=dict(os.environ, PYTHONPATH=REPO), check=True)
m = json.load(open(cache))["methods"][0]
tr = np.array([p["t_rec"] for p in m["points"]]); ts = np.array([p["t_sat"] for p in m["points"]]); ts -= ts[0]
slope = m["rec_s_per_sat_s"]; b0 = np.mean(tr - slope * ts)
fig, (a, b) = plt.subplots(1, 2, figsize=(W, 2.55), gridspec_kw=dict(width_ratios=[1.05, 1]))
xx = np.array([-5, 125])
a.plot(xx, tr[0] + xx, "--", color=GREY, lw=1.0, label="keeps time (slope 1)")
a.plot(xx, b0 + slope * xx, "-", color=TEAL, lw=1.2, label="fit, slope %.4f" % slope)
a.plot(ts, tr, "o", color=MAG, ms=4, label="beacon timestamps")
a.set_xlabel("spacecraft clock, s after first beacon", fontsize=7.5); a.set_ylabel("time in recording (s)")
a.legend(loc="lower right", fontsize=7, handlelength=1.6, borderaxespad=0.1)
a.set_xlim(-8, 128); a.set_ylim(40, 185)
iv = m["intervals"]
for d in iv:
    t0, t1 = d["t_rec"]
    b.bar(0.5 * (t0 + t1), d["missing_pct"], width=(t1 - t0) * 0.92, color=TEAL)
    if t1 - t0 > 20:
        b.text(0.5 * (t0 + t1), d["missing_pct"] - 0.35, "%.1f" % d["missing_pct"], ha="center", va="top", fontsize=7.2, color="white")
b.text(0.5 * (iv[3]["t_rec"][0] + iv[4]["t_rec"][1]), 9.0, "%.1f, %.1f" % (iv[3]["missing_pct"], iv[4]["missing_pct"]),
       ha="center", fontsize=7.2)
b.axhline(m["missing_pct"], color=MAG, lw=0.8, ls=":")
b.text(48, m["missing_pct"] + 1.15, "whole pass: %.2f %%" % m["missing_pct"], color=MAG, fontsize=7.2)
b.set_ylim(0, 11); b.set_xlim(45, 165)
b.set_xlabel("recording time (s)"); b.set_ylabel("real time missing in interval (%)", fontsize=7.5)
b.grid(axis="x", visible=False)
fig.tight_layout(w_pad=0.8)
save(fig, "appD_canvas_frameclock")
print(slope, m["missing_pct"], m["unc_pct"], [d["missing_pct"] for d in iv], m["sat_s_per_rec_s"])
