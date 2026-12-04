#!/usr/bin/env python3
"""Figure 11.3: time to load a 524 288-octet image against MEM_LOAD data length, streamed
(COP-1 window open) and stop-and-wait on TM(1,1). Data: analysis/ch11_patch_uplink.py
(imported, so the curve is the script's own model)."""
import importlib.util, io, contextlib
import numpy as np
from _s7fig import plt, COLORS, save, ANALYSIS
spec = importlib.util.spec_from_file_location("c11", ANALYSIS / "ch11_patch_uplink.py")
m = importlib.util.module_from_spec(spec)
with contextlib.redirect_stdout(io.StringIO()):
    spec.loader.exec_module(m)
L = np.unique(np.geomspace(16, m.L_frame_max, 120).astype(int))
ts = [m.upload(m.IMG, int(l))[2] / 60 for l in L]
tw = [m.upload(m.IMG, int(l), "stopwait")[2] / 60 for l in L]
fig, ax = plt.subplots(figsize=(8.5, 4.4))
ax.loglog(L, tw, color=COLORS["accent_2"], label="stop-and-wait on TM(1,1)")
ax.loglog(L, ts, color=COLORS["accent"], label="streamed (COP-1 window open)")
ax.axhline(m.IMG * 8 / m.R_UP / 60, color=COLORS["grey"], ls="--", lw=1)
ax.text(18, m.IMG * 8 / m.R_UP / 60 * 0.8, "raw image at 4 kbit/s", fontsize=8, color=COLORS["grey"])
ax.axvline(512, color=COLORS["grey_light"], lw=1)
ax.text(530, 140, "EOSAT-1\nlimit 512", fontsize=8, color=COLORS["grey"])
ax.axhline(570 / 60, color=COLORS["accent_3"], ls=":", lw=1)
ax.text(18, 570 / 60 * 1.1, "longest pass, 9.5 min", fontsize=8, color=COLORS["accent_3"])
ax.set_xlabel("MEM_LOAD data length per telecommand (octets)")
ax.set_ylabel("time to load 512 KiB (min)")
ax.legend(loc="upper center")
save(fig, "fig_s7_11_3_segment")
