#!/usr/bin/env python3
"""Figure 14.4 -- solar-array-simulator programme for an EOSAT-1 day-in-the-life
test at 3-year EOL and the worst beta: maximum-power current per channel group
and the wing-channel voltages and temperature over one orbit.
Data: out/ch14_ditl_profile.json."""
from s3a_style import apply, save, plt, data, C
import numpy as np

apply()
d = data("ch14_ditl_profile.json")
t = np.array(d["t_s"]) / 60
pr = d["profiles"]
fig, (a, b) = plt.subplots(2, 1, figsize=(6.8, 5.2), sharex=True)
groups = [("4 wing strings", ["wing A1", "wing A2", "wing B1", "wing B2"], C[0]),
          ("+X and -X", ["+X", "-X"], C[1]), ("-Y", ["-Y"], C[2]), ("+Z", ["+Z"], C[3])]
base = np.zeros_like(t)
for lab, names, col in groups:
    p = np.sum([pr[n]["P"] for n in names], axis=0)
    a.fill_between(t, base, base + p, color=col, alpha=0.8, lw=0, label=lab, step="mid")
    base = base + p
a.axhline(47.05, color="black", lw=0.8, ls="--"); a.text(1, 49, "orbit average 47.0 W at the SAS terminals", fontsize=7.2)
a.set_ylim(0, 98); a.set_ylabel("SAS channel power (W)"); a.legend(fontsize=7.2, ncol=4, loc="upper right")
a.set_title("SAS programme, EOL, beta -30.7 deg, from eclipse exit", loc="left")
w = pr["wing A1"]
P = np.array(w["P"]); m = P > 0
b.plot(t[m], np.array(w["Voc"])[m], color=C[1], label="wing channel Voc")
b.plot(t[m], np.array(w["Vmp"])[m], color=C[0], label="wing channel Vmp")
b.set_ylabel("voltage (V)"); b.set_xlabel("time from eclipse exit (min)")
bb = b.twinx(); bb.plot(t, d["T_C"], color=C[6], lw=1, ls=":", label="wing temperature")
bb.set_ylabel("temperature (C)"); bb.grid(False)
h1, l1 = b.get_legend_handles_labels(); h2, l2 = bb.get_legend_handles_labels()
b.legend(h1 + h2, l1 + l2, fontsize=7.2, loc="upper right")
fig.tight_layout()
save(fig, "fig_s3_14_4_sas")
