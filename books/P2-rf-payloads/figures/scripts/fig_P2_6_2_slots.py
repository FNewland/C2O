#!/usr/bin/env python3
"""Fig 6.2 -- AIS slot structure and why satellite reception breaks SOTDMA (drawn from ITU-R M.1371 values;
delays from ch06_ais.json)."""
import json
import p2style as S
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

S.apply()
A = json.load(open(S.ANALYSIS / "ch06_ais.json"))["A_timing"]
fig, (a1, a2) = plt.subplots(2, 1, figsize=(7.2, 4.3), gridspec_kw={"height_ratios": [1, 1.4]})
fields = [("Ramp", 8, S.COL["grey_l"]), ("Training\n24", 24, S.COL["band"]), ("Flag", 8, S.COL["gold"]),
          ("Data (message 1: 168 bits)", 168, S.COL["blue"]), ("CRC\n16", 16, S.COL["green"]),
          ("Flag", 8, S.COL["gold"]), ("Buffer\n24", 24, "white")]
x = 0
for name, n, c in fields:
    a1.add_patch(Rectangle((x, 0), n, 1, fc=c, ec=S.COL["ink"], lw=0.7, alpha=0.6 if c not in ("white",) else 1))
    a1.text(x + n / 2, 0.5, name, ha="center", va="center", fontsize=7, color="white" if c == S.COL["blue"] else S.COL["ink"])
    x += n
a1.set_xlim(-2, 258)
a1.set_ylim(-0.6, 1.4)
a1.set_yticks([])
a1.set_xlabel("Bit position in one 256-bit slot (26.67 ms at 9600 bit/s)")
a1.grid(False)
for sp in ("left",):
    a1.spines[sp].set_visible(False)
# lower: three ships in adjacent slots seen from orbit
tx = A["t_tx_ms"]
slot = A["slot_ms"]
ships = [("Ship near nadir, slot k", 0, A["delay_nadir_ms"], S.COL["blue"]),
         ("Ship at horizon, slot k", 0, A["delay_horizon_ms"], S.COL["orange"]),
         ("Ship near nadir, slot k+1", 1, A["delay_nadir_ms"], S.COL["green"])]
for i, (lab, k, d, c) in enumerate(ships):
    a2.add_patch(Rectangle((k * slot + d, 2 - i), tx, 0.6, fc=c, alpha=0.55, ec=c))
    a2.text(k * slot + d + tx + 0.6, 2 - i + 0.3, f"{lab} (delay {d:.1f} ms)", va="center", fontsize=7.2)
for k in range(0, 3):
    a2.axvline(k * slot, color=S.COL["grey"], lw=0.8, ls=":")
a2.text(slot / 2, 2.85, "slot k", ha="center", fontsize=7.5)
a2.text(1.5 * slot, 2.85, "slot k+1", ha="center", fontsize=7.5)
a2.set_xlim(-1, 2.9 * slot)
a2.set_ylim(-0.3, 3.1)
a2.set_yticks([])
a2.set_xlabel("Arrival time at EOSAT-1 (ms from the start of slot k)")
a2.grid(False)
a2.spines["left"].set_visible(False)
fig.tight_layout()
S.save(fig, "fig_P2_6_2_slots")
