#!/usr/bin/env python3
"""Fig 13.1 -- what an ICEYE-class SAR asks of the bus against what EOSAT-1 provides
(data: analysis/ch13_sar_feasibility.json; ICEYE values from EOP-ICEYE)."""
import json
import p2style as S
import matplotlib.pyplot as plt

S.apply()
d = json.load(open(S.ANALYSIS / "ch13_sar_feasibility.json"))
rows = [
    ("Spacecraft mass (kg)", 85.0, 12.378, "ICEYE ~85 kg", "EOSAT-1 wet 12.378 kg"),
    ("Antenna area (m²)", d["A_ant_m2"], d["face_max_m2"], "3.2 × 0.4 m array", "largest 6U face"),
    ("Peak DC power (kW)", d["P_dc_peak_W"] / 1e3, d["P_max_transfer_start_W"] / 1e3,
     "4 kW RF at 30 %", "battery max. transfer"),
    ("Take power, 60 s (kW)", d["P_take_W"] / 1e3, d["P_take_max_for_uv_W"] / 1e3,
     "15 % duty + 50 W", "max. with bus ≥ 28.4 V"),
    ("Energy per take (Wh)", d["E_take_Wh"], d["usable_to_uv_Wh"], "60 s take", "stored above 28.4 V"),
    ("One 10 s scene (GB)", d["scene_baq_GB"], 196.4 / 1e3, "BAQ 4 bit", "HIGH capacity per day"),
]
fig, ax = plt.subplots(figsize=(7.2, 3.8))
for k, (lab, need, have, nl, hl) in enumerate(rows):
    r = need / have
    c = S.COL["orange"] if r > 1 else S.COL["green"]
    ax.barh(k, r, color=c, height=0.55, left=0)
    ax.text(max(r, 1) * 1.12, k, f"{r:.2g}×   ({nl} / {hl})", va="center", fontsize=7.6)
ax.axvline(1.0, color=S.COL["ink"], lw=1.0)
ax.set_xscale("log")
ax.set_xlim(0.3, 300)
ax.set_yticks(range(len(rows)))
ax.set_yticklabels([r[0] for r in rows])
ax.invert_yaxis()
ax.set_xlabel("Ratio of SAR need to EOSAT-1 resource (log scale; > 1 does not fit)")
ax.grid(axis="y", visible=False)
fig.tight_layout()
S.save(fig, "fig_P2_13_1_needs_vs_bus")
