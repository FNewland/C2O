#!/usr/bin/env python3
"""Fig 10.2 -- EOSAT-1 bus voltage envelope: battery OCV range, protection ladder, bus cap and OV flag,
and the voltages two derated parts may see. Inputs: eps.yaml, simulation.yaml (eps.bus_protection)."""
import yaml
import matplotlib.pyplot as plt
import style_ch09_12 as S
S.apply()
cfg = S.ROOT / "sim/configs/eosat1"
eps = yaml.safe_load((cfg / "subsystems/eps.yaml").read_text())
sim = yaml.safe_load((cfg / "simulation.yaml").read_text())["eps"]
bp = sim["bus_protection"]; b = eps["battery"]
fig, ax = plt.subplots(figsize=(7.0, 4.4))
ax.axhspan(b["soc_0_v"], b["soc_100_v"], xmin=0.0, xmax=0.10, color=S.BAND)
ax.text(0.05, 29.0, "battery\nOCV\nrange", ha="center", va="center", fontsize=7.5, transform=ax.get_yaxis_transform())
# (value, label, colour, style, label y)
levels = [(37.8, "63 V MLCC × 0.60 = 37.8 V allowed", S.GREEN, "-", 37.8),
          (bp["ov_v"], f"OV flag {bp['ov_v']:.1f} V: derating input", S.ORANGE, "-", 34.45),
          (b["soc_100_v"], f"full-charge OCV {b['soc_100_v']:.1f} V", S.GREY, "-", 33.75),
          (33.4, "bus cap 33.4 V (code constant)", S.GREY, ":", 33.05),
          (b["voltage_nom"], "INA226-Q1: 36 V × 0.8 = 28.8 V allowed (fails)", S.GREEN, "-", 29.35),
          (b["voltage_nom"], f"nominal {b['voltage_nom']:.1f} V", S.INK, "-", 28.75),
          (bp["uv_v"], f"uv_v {bp['uv_v']:.1f} V: first shed (payload)", S.BLUE, "--", 28.15),
          (bp["eps_safe_v"], f"eps_safe_v {bp['eps_safe_v']:.1f} V", S.BLUE, "--", 27.55),
          (bp["aocs_safe_v"], f"aocs_safe_v {bp['aocs_safe_v']:.1f} V", S.BLUE, "--", 26.45),
          (bp["cascade_v"], f"cascade_v {bp['cascade_v']:.1f} V (0.2 V below)", S.PURPLE, "--", 25.6),
          (b["soc_0_v"], f"empty OCV {b['soc_0_v']:.1f} V", S.GREY, "-", 24.0)]
for v, lab, c, ls, ly in levels:
    ax.plot([0.12, 0.55], [v, v], color=c, ls=ls, lw=1.5 if c == S.GREEN else 1.2, transform=ax.get_yaxis_transform())
    ax.plot([0.55, 0.58], [v, ly], color=c, lw=0.6, transform=ax.get_yaxis_transform())
    ax.text(0.59, ly, lab, va="center", fontsize=7.4, color=c, transform=ax.get_yaxis_transform())
ax.set_ylim(23, 39); ax.set_xlim(0, 1); ax.set_xticks([]); ax.spines["bottom"].set_visible(False)
ax.set_ylabel("Bus voltage (V)")
S.save(fig, "fig_d4_10_2_bus_envelope")
