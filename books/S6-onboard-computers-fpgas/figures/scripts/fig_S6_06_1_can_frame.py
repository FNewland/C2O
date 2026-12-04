#!/usr/bin/env python3
"""Fig 6.1 -- bit-level CAN standard data frame (ID 0x020, one data byte 0x00) with the stuff bits
the transmitter inserts, computed with the CRC-15 and stuffing rule of analysis/ch06_can_load.py."""
from s6_ch05_08_style import apply, save, C
import matplotlib.pyplot as plt
from ch06_can_load import crc15

apply()
ident, data = 0x020, [0x00]
fields = [("SOF", [0])]
fields.append(("Identifier", [(ident >> (10 - i)) & 1 for i in range(11)]))
fields.append(("RTR IDE r0", [0, 0, 0]))
fields.append(("DLC", [(len(data) >> (3 - i)) & 1 for i in range(4)]))
fields.append(("Data", [(b >> (7 - i)) & 1 for b in data for i in range(8)]))
pre = [b for _, f in fields for b in f]
fields.append(("CRC", crc15(pre)))
seq, kind, lab = [], [], []
run, last = 0, None
for name, f in fields:
    first = True
    for b in f:
        seq.append(b); kind.append(0); lab.append(name if first else ""); first = False
        run = run + 1 if b == last else 1; last = b
        if run == 5:
            seq.append(1 - b); kind.append(1); lab.append(""); last = 1 - b; run = 1
tail = [("CRC del", [1]), ("ACK", [0, 1]), ("EOF", [1] * 7), ("IFS", [1] * 3)]
for name, f in tail:
    first = True
    for b in f:
        seq.append(b); kind.append(2); lab.append(name if first else ""); first = False
n = len(seq)
fig, ax = plt.subplots(figsize=(7.2, 2.6))
x = []; y = []
for i, b in enumerate(seq):
    x += [i, i + 1]; y += [b, b]
ax.plot(x, y, color=C["ink"], lw=1.2, drawstyle="steps-post")
for i, k in enumerate(kind):
    if k == 1: ax.axvspan(i, i + 1, color=C["orange"], alpha=0.6, lw=0)
    if k == 2: ax.axvspan(i, i + 1, color=C["band"], lw=0)
k = 0
for i, t in enumerate(lab):
    if t:
        ax.axvline(i, color=C["grey"], lw=0.5, ymin=0.05, ymax=0.85)
        ax.text(i + 0.2, (1.3, 1.5, 1.7)[k % 3], t, fontsize=7, rotation=0); k += 1
nst = sum(1 for k in kind if k == 1)
ax.set_ylim(-0.3, 1.9); ax.set_xlim(0, n)
ax.set_yticks([0, 1]); ax.set_yticklabels(["dominant 0", "recessive 1"])
ax.set_xlabel(f"Bit time ({n} bits on the wire, {nst} stuff bits shaded; tail fields not stuffed)")
ax.spines["left"].set_visible(False)
print("frame bits", n, "stuff", nst)
save(fig, "fig_S6_06_1_can_frame")
