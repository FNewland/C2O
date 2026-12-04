#!/usr/bin/env python3
"""S6 Chapter 3, WE3.2: processor trade for EOSAT-1 (screen + weighted score + sensitivity).

Candidates: (A) COTS Cortex-M7 microcontroller board, (B) GR712RC LEON3FT,
(C) NOEL-V soft core in a radiation-tolerant flash FPGA.
Evidence for the scores is in the chapter text (Table 3.6), drawn from
[NASA-SOA-AVIONICS] Table 8-4, [GR712RC], [NOEL-V], [ESA-uP].
"""
from __future__ import annotations

import numpy as np

TID_REQ = 12.0   # krad(Si), E4: RDM 2 on the 6 krad upper mission dose (interim)
cands = ["A Cortex-M7 COTS", "B GR712RC", "C NOEL-V in flash FPGA"]
# Screen: TID evidence (krad) and whether it is test data
tid = {"A Cortex-M7 COTS": (30, "estimated, not tested (Table 8-4, Andes OBC)"),
       "B GR712RC": (300, "device data [GR712RC]"),
       "C NOEL-V in flash FPGA": (None, "depends on the FPGA chosen; GPL core excludes FT features [NOEL-V]")}
print(f"Screen: TID >= {TID_REQ} krad(Si) with RDM 2 (E4)")
for c in cands:
    v, note = tid[c]
    print(f"  {c:<24} {('%d krad' % v) if v else 'TBD':>9}  {note}"
          f"  RDM = {v/6:.0f}" if v else f"  {c:<24} {'TBD':>9}  {note}")

crit = ["Radiation (TID, SEL, SEU evidence)", "Throughput", "Power",
        "Software and toolchain fit", "Flight heritage", "Cost and lead time"]
w = np.array([0.25, 0.15, 0.15, 0.15, 0.15, 0.15])
S = np.array([[2, 5, 5, 4, 3, 5],
              [5, 3, 3, 5, 5, 2],
              [4, 3, 3, 4, 2, 3]], dtype=float)
tot = S @ w
for c, t in zip(cands, tot):
    print(f"Weighted score {c:<24} {t:.2f}")
best = cands[int(np.argmax(tot))]
print(f"Leader: {best}; lead over second {np.sort(tot)[-1]-np.sort(tot)[-2]:.2f}")

# radiation weight at which A and B tie (others scaled proportionally)
for x in np.linspace(0.0, 0.6, 6001):
    ww = w * (1 - x) / (1 - w[0]); ww[0] = x
    a, b = S[0] @ ww, S[1] @ ww
    if b >= a:
        print(f"B leads A when the radiation weight is >= {x:.3f}")
        break

# +/-20 % one at a time
flips = []
for i, c in enumerate(crit):
    for f in (0.8, 1.2):
        ww = w.copy(); ww[i] *= f; ww /= ww.sum()
        lead = cands[int(np.argmax(S @ ww))]
        if lead != best:
            flips.append((c, f, lead))
print(f"+/-20 % one at a time: leader changes in {len(flips)} of 12 cases: {flips}")
rng = np.random.default_rng(11)
W = rng.dirichlet(w * 50, 100_000)
wins = np.bincount(np.argmax(W @ S.T, axis=1), minlength=3) / len(W)
print("Dirichlet (conc. 50) win shares:", {c: f"{p*100:.1f} %" for c, p in zip(cands, wins)})
