#!/usr/bin/env python3
"""Fig 5.1 -- bandpass sampling of the 156-163 MHz maritime VHF band (data: ch05_adc_sdr.json)."""
import json
import numpy as np
import p2style as S
import matplotlib.pyplot as plt

S.apply()
d = json.load(open(S.ANALYSIS / "ch05_adc_sdr.json"))["C_bandpass"]
fs = d["fs_chosen_hz"] / 1e6
fl, fh = [x / 1e6 for x in d["band_hz"]]
fig, (a1, a2) = plt.subplots(2, 1, figsize=(7.0, 4.6), gridspec_kw={"height_ratios": [1, 1]})
# top: analogue spectrum with Nyquist zones
for k in range(0, 9):
    a1.axvspan(k * fs / 2, (k + 1) * fs / 2, color=S.COL["band"] if k % 2 == 0 else "white", lw=0)
    a1.text((k + 0.5) * fs / 2, 1.08, f"{k + 1}", ha="center", fontsize=7, color=S.COL["grey"])
a1.fill_between([fl, fh], 0, 1, color=S.COL["blue"], alpha=0.25, lw=0)
for f, lab, ha, dx in ((156.775, "ch 75/76", "right", -1.5), (161.975, "AIS 1/2", "left", 1.5)):
    a1.vlines(f, 0, 0.75, color=S.COL["orange"])
    a1.text(f + dx, 0.62, lab, ha=ha, fontsize=7.5)
a1.set_xlim(0, 175)
a1.set_ylim(0, 1.2)
a1.set_yticks([])
a1.set_xlabel("Frequency at the antenna (MHz); shaded bands are Nyquist zones of $f_s$ = %.2f MHz" % fs)
a1.grid(False)
# bottom: first Nyquist zone after sampling
for f, lab in ((d["alias_ch75_hz"], "ch 75"), (d["alias_ch76_hz"], "ch 76"), (d["alias_ais1_hz"], "AIS 1"), (d["alias_ais2_hz"], "AIS 2")):
    a2.vlines(f / 1e6, 0, 0.85, color=S.COL["orange"])
    a2.text(f / 1e6, 0.9 + (0.12 if lab in ("ch 76", "AIS 2") else 0), lab, ha="center", fontsize=7.5)
lo = fs * 8 - fh   # zone 9? compute folded band edges
edges = sorted([abs(((fl * 1e6) % (fs * 1e6)) - (fs * 1e6 if (fl * 1e6) % (fs * 1e6) > fs * 5e5 else 0)) / 1e6,
                abs(((fh * 1e6) % (fs * 1e6)) - (fs * 1e6 if (fh * 1e6) % (fs * 1e6) > fs * 5e5 else 0)) / 1e6])
a2.fill_between(edges, 0, 1, color=S.COL["blue"], alpha=0.25, lw=0)
a2.set_xlim(0, fs / 2)
a2.set_ylim(0, 1.2)
a2.set_yticks([])
a2.set_xlabel("Frequency after sampling, first Nyquist zone (MHz); band is spectrally inverted")
a2.grid(False)
fig.tight_layout()
S.save(fig, "fig_P2_5_1_bandpass")
