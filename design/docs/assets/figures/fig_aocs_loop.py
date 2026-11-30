"""AOCS closed-loop block diagram (Ch 10 §10.1).

Reference attitude → error → controller → actuators → spacecraft dynamics
(Euler's equation, with the disturbance torques of §10.2 injected at the
plant) → sensors → attitude estimator (Kalman filter) → fed back to the
summing junction.
"""
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch, Circle
from oer_style import apply_style, COLORS, save

apply_style()

# Canvas in inches (1 data unit = 1 in), sized for the 4.42 in print column at
# ~0.82 scale: box titles 9.5 pt, everything else 8.5 pt.
W, H = 5.3, 4.85
fig = plt.figure(figsize=(W, H))
ax = fig.add_axes([0, 0, 1, 1])
ax.set_xlim(0, W)
ax.set_ylim(0, H)
ax.axis("off")
FT, FS = 9.5, 8.5      # title / small text sizes (pt)


def block(x, y, w, h, title, sub, col, filled=True):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02",
                                facecolor=col if filled else "white", edgecolor=col,
                                linewidth=1.3, zorder=2))
    tc = "white" if filled else COLORS["ink"]
    ax.text(x + w / 2, y + h - 0.09, title, ha="center", va="top", fontsize=FT,
            fontweight="bold", color=tc, zorder=3, linespacing=1.05)
    ax.text(x + w / 2, y + 0.09, sub, ha="center", va="bottom", fontsize=FS,
            color=tc, style="italic", zorder=3, linespacing=1.1)


def arrow(p, q, label=None, lx=0, ly=0.12, color=COLORS["ink"], ha="center", va="center"):
    ax.add_patch(FancyArrowPatch(p, q, arrowstyle="-|>", mutation_scale=11, color=color,
                                 linewidth=1.3, zorder=4, shrinkA=0, shrinkB=0))
    if label:
        ax.text((p[0] + q[0]) / 2 + lx, (p[1] + q[1]) / 2 + ly, label, ha=ha, va=va,
                fontsize=FS, color=color, zorder=5, linespacing=1.05)


def wire(points, color=COLORS["ink"]):
    xs, ys = zip(*points)
    ax.plot(xs, ys, color=color, lw=1.3, zorder=4, solid_joinstyle="miter")


# forward path
yF, h = 2.25, 1.0
sj = (0.4, yF + h / 2)  # summing junction
r = 0.13
ax.add_patch(Circle(sj, r, facecolor="white", edgecolor=COLORS["ink"], lw=1.3, zorder=3))
ax.text(sj[0], sj[1], "Σ", ha="center", va="center", fontsize=9, zorder=4)
ax.text(sj[0] - 0.2, sj[1] + 0.13, "+", ha="center", va="center", fontsize=9, zorder=4)
ax.text(sj[0] - 0.15, sj[1] - 0.22, "−", ha="center", va="center", fontsize=9, zorder=4)

block(1.0, yF, 1.15, h, "Controller", "control law\n(PD / PID)", COLORS["accent"])
block(2.37, yF, 1.29, h, "Actuators", "wheels,\nmagnetorquers,\nthrusters", COLORS["accent"])
block(3.95, yF, 1.05, h, "Spacecraft\ndynamics",
      "$I\\dot{\\omega} + \\omega \\times I\\omega$\n$= T_{ext} + T_{ctrl}$", COLORS["ink"])

# reference input
arrow((0.0, sj[1]), (sj[0] - r, sj[1]))
ax.text(0.02, yF + h + 0.08, "reference\nattitude $q_{ref}$", ha="left", va="bottom",
        fontsize=FS, linespacing=1.05)
arrow((sj[0] + r, sj[1]), (1.0, sj[1]), "error", lx=0, ly=0.1, va="bottom")
arrow((2.15, sj[1]), (2.37, sj[1]))
ax.text(2.26, yF + h + 0.08, "torque\ndemand", ha="center", va="bottom", fontsize=FS,
        linespacing=1.05)
arrow((3.66, sj[1]), (3.95, sj[1]), "$T_{ctrl}$", ly=0.08, va="bottom")

# disturbance torques injected at the plant
block(2.45, 3.85, 2.8, 0.82, "Disturbance torques $T_{ext}$",
      "gravity gradient, drag, SRP,\nresidual magnetic dipole (§10.2)", COLORS["accent_2"], filled=False)
arrow((4.48, 3.85), (4.48, yF + h + 0.02), color=COLORS["accent_2"])

# output: true attitude
out = (5.18, sj[1])
wire([(5.0, sj[1]), (out[0], sj[1])])
ax.add_patch(Circle(out, 0.035, color=COLORS["ink"], zorder=5))

# feedback path
yB, hB = 0.8, 0.95
block(3.6, yB, 1.4, hB, "Sensors", "star tracker,\nSun sensors,\nmagnetometer, gyros", COLORS["accent_3"])
block(0.75, yB, 1.75, hB, "Attitude estimator", "Kalman filter fuses the\nmeasurements into $\\hat{q}, \\hat{\\omega}$",
      COLORS["accent_3"])
wire([(out[0], sj[1]), (out[0], yB + hB / 2), (5.05, yB + hB / 2)])
ax.add_patch(FancyArrowPatch((5.06, yB + hB / 2), (5.0, yB + hB / 2), arrowstyle="-|>",
                             mutation_scale=11, color=COLORS["ink"], lw=1.3, zorder=4))
ax.text(out[0] - 0.07, (yF + yB + hB) / 2, "true\nattitude\n$q, \\omega$", ha="right", va="center",
        fontsize=FS, linespacing=1.05)
arrow((3.6, yB + hB / 2), (2.5, yB + hB / 2), "measurements", ly=0.08, va="bottom")
wire([(0.75, yB + hB / 2), (sj[0], yB + hB / 2)])
arrow((sj[0], yB + hB / 2), (sj[0], sj[1] - r))
ax.text(sj[0] + 0.1, (yF + yB + hB) / 2, "estimated\nattitude $\\hat{q}$", ha="left", va="center",
        fontsize=FS, linespacing=1.05)

# sensor noise injected at the sensors (from below)
ax.annotate("sensor noise, bias, misalignment", xy=(4.3, yB - 0.02), xytext=(5.25, 0.42),
            ha="right", va="bottom", fontsize=FS, color=COLORS["grey"],
            arrowprops=dict(arrowstyle="-|>", color=COLORS["grey"], lw=1.0, mutation_scale=10,
                            relpos=(0.78, 1.0)))

ax.text(0.02, 0.02, "The loop runs in the flight software; the same structure applies\nto every "
        "sensor/actuator architecture in this chapter.", fontsize=FS, style="italic",
        color=COLORS["grey"], va="bottom", linespacing=1.15)

save(fig, Path(__file__).stem, pad=0.05)
