"""Figure 13.3: cross section of the 8-layer OBC board stack-up proposed in Section 13.4
[ASSUMPTION: layer assignment and thicknesses are a representative design, not a data sheet]."""
from s6_ch12_14_style import apply, save, C
import matplotlib.pyplot as plt
apply()
layers = [("L1 signal + components (GR712RC, SDRAM)", "cu", 0.035), ("prepreg", "d", 0.10),
          ("L2 ground plane (solid)", "cu", 0.035), ("core", "d", 0.20),
          ("L3 signal (SDRAM bus, length-matched)", "cu", 0.018), ("prepreg", "d", 0.15),
          ("L4 power: 3.3 V / 1.8 V split", "cu", 0.035), ("core", "d", 0.20),
          ("L5 ground plane (solid)", "cu", 0.035), ("prepreg", "d", 0.15),
          ("L6 signal (CAN, RS-422, low speed)", "cu", 0.018), ("core", "d", 0.20),
          ("L7 ground / thermal plane to corner pads", "cu", 0.070), ("prepreg", "d", 0.10),
          ("L8 signal + components", "cu", 0.035)]
fig, ax = plt.subplots(figsize=(7.0, 3.8)); ax.axis("off")
y = 0.0
for name, kind, t in reversed(layers):
    h = t * 10
    ax.add_patch(plt.Rectangle((0, y), 4, h, fc=C["orange"] if kind == "cu" else "#f3ead2",
                               ec=C["ink"], lw=0.4))
    if kind == "cu":
        ax.text(4.2, y + h / 2, name, va="center", fontsize=6.8)
    y += h
tot = sum(t for _, _, t in layers)
# thermal vias under the processor
for x in (1.2, 1.4, 1.6, 1.8, 2.0):
    ax.add_patch(plt.Rectangle((x, 0), 0.06, y, fc=C["grey"], ec="none"))
ax.add_patch(plt.Rectangle((1.0, y), 1.2, 0.35, fc=C["ink"]))
ax.text(1.6, y + 0.55, "CQFP-240 processor", ha="center", fontsize=6.8)
ax.text(1.6, -0.35, "thermal vias to L2, L5, L7", ha="center", fontsize=6.5, color=C["grey"])
ax.text(0, y + 1.0, f"8 copper layers, about {tot:.2f} mm finished (not to scale vertically)", fontsize=7.5)
ax.set_xlim(-0.2, 9.5); ax.set_ylim(-0.6, y + 1.3)
save(fig, "fig_S6_13_3_stackup")
