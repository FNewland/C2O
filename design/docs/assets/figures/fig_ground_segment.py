"""Ground-segment block diagram (Chapter 17 §17.1.1): the five functional blocks
joined by a (vertical) data-network bus, the RF interface to the space segment and the product
interface to the user segment."""
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch, Ellipse
from oer_style import apply_style, COLORS, save

apply_style()
# Two columns of blocks on a vertical data-network bus; data units = inches,
# sized for the 4.42 in print column (block titles 9 pt, all other text 8.5 pt).
FS = 8.5
W = 5.3
XL0, XL1 = 0.12, 2.25          # left column
XB0, XB1 = 2.45, 2.75          # data-network bus
XR0, XR1 = 2.95, 5.18          # right column
R1H, R2H, R3H, GAP = 1.42, 1.22, 0.9, 0.16
YUSR = 0.0                     # bottom of the user-segment ellipse area
yb_bot = 0.82                  # boundary bottom
r3 = yb_bot + 0.12
r2 = r3 + R3H + GAP
r1 = r2 + R2H + GAP
yb_top = r1 + R1H + 0.12       # boundary top
H = yb_top + 0.98
fig = plt.figure(figsize=(W, H))
ax = fig.add_axes([0, 0, 1, 1])
ax.set_xlim(0, W)
ax.set_ylim(0, H)
ax.set_axis_off()
ax.grid(False)


def block(x0, x1, y0, h, title, lines, color=COLORS["accent"], fill="#ffffff"):
    ax.add_patch(FancyBboxPatch((x0, y0), x1 - x0, h, boxstyle="round,pad=0.0,rounding_size=0.06",
                                facecolor=fill, edgecolor=color, lw=1.4, zorder=3))
    t = ax.text((x0 + x1) / 2, y0 + h - 0.07, title, ha="center", va="top", fontsize=9,
                fontweight="bold", color=color, zorder=4, linespacing=1.05)
    nt = title.count("\n") + 1
    if lines:
        ax.text(x0 + 0.08, y0 + h - 0.12 - 0.17 * nt, "\n".join("• " + l for l in lines), ha="left",
                va="top", fontsize=FS, zorder=4, linespacing=1.2)


def arrow(p0, p1, color=COLORS["ink"], style="-|>", lw=1.3, ls="-"):
    ax.add_patch(FancyArrowPatch(p0, p1, arrowstyle=style, mutation_scale=10, color=color, lw=lw,
                                 linestyle=ls, zorder=2, shrinkA=0, shrinkB=0))


# ground-segment boundary
ax.add_patch(FancyBboxPatch((0.03, yb_bot), W - 0.06, yb_top - yb_bot,
                            boxstyle="round,pad=0.0,rounding_size=0.1",
                            facecolor="#fafafa", edgecolor=COLORS["grey"], lw=1.0, ls="--", zorder=1))
ax.text(XL0 + 0.02, r3 + 0.06, "GROUND SEGMENT", fontsize=9.5, fontweight="bold", color=COLORS["grey"],
        va="bottom", ha="left")

# blocks
block(XL0, XL1, r1, R1H, "Ground-station network",
      ["Antenna(s)", "RF front-end (LNA, PA)", "Modem / baseband", "Tracking (Doppler, pointing)",
       "Data capture", "Timing (GPS-disciplined)"], color=COLORS["accent_2"])
block(XR0, XR1, r1, R1H, "Mission control\nsystem (MCS)",
      ["Telemetry processing", "Telecommand generation", "Scheduling", "Monitoring, limit checks",
       "Anomaly management"])
block(XL0, XL1, r2, R2H, "Flight dynamics\nsystem (FDS)",
      ["Orbit determination", "Orbit prediction", "Manoeuvre planning", "Conjunction assessment"],
      color=COLORS["accent_4"])
block(XR0, XR1, r2, R2H, "Mission planning system",
      ["Pass scheduling", "Resource planning (power, data)", "Conflict resolution"],
      color=COLORS["accent_3"])
block(XR0, XR1, r3, R3H, "Data processing and archive",
      ["Level 0–2 processing", "Archive / catalogue", "Distribution to users"],
      color=COLORS["accent_5"])

# data network bus (vertical)
ax.add_patch(FancyBboxPatch((XB0, r3 + 0.1), XB1 - XB0, r1 + R1H - 0.1 - (r3 + 0.1),
                            boxstyle="round,pad=0.0,rounding_size=0.06",
                            facecolor=COLORS["band"], edgecolor=COLORS["accent"], lw=1.0, zorder=2))
ax.text((XB0 + XB1) / 2, (r3 + r1 + R1H) / 2, "Data network (LAN / VPN between sites)", ha="center",
        va="center", fontsize=FS, color=COLORS["accent"], zorder=4, rotation=90)
for y in (r1 + R1H / 2, r2 + R2H / 2):
    arrow((XL1, y), (XB0, y), style="<|-|>")
for y in (r1 + R1H / 2, r2 + R2H / 2, r3 + R3H / 2):
    arrow((XB1, y), (XR0, y), style="<|-|>")

# space segment (RF interface)
xg = (XL0 + XL1) / 2
ax.add_patch(Ellipse((xg, H - 0.25), 1.55, 0.46, facecolor=COLORS["band_2"], edgecolor=COLORS["accent_2"],
                     lw=1.2, zorder=3))
ax.text(xg, H - 0.25, "Space segment\n(spacecraft)", ha="center", va="center", fontsize=FS, zorder=4,
        linespacing=1.05)
arrow((xg, H - 0.48), (xg, r1 + R1H), style="<|-|>", color=COLORS["accent_2"], lw=1.5)
ax.text(xg + 0.1, (H - 0.48 + yb_top) / 2 - 0.02, "RF interface: telecommand up,\ntelemetry and payload data down",
        ha="left", va="center", fontsize=FS, color=COLORS["accent_2"], linespacing=1.1)

# user segment (product interface)
xu = (XR0 + XR1) / 2
ax.add_patch(Ellipse((xu, 0.25), 1.35, 0.46, facecolor="#f3f3f3", edgecolor=COLORS["accent_5"],
                     lw=1.2, zorder=3))
ax.text(xu, 0.25, "User\nsegment", ha="center", va="center", fontsize=FS, zorder=4, linespacing=1.05)
arrow((xu, r3), (xu, 0.48), color=COLORS["accent_5"], lw=1.5)
ax.text(xu + 0.08, 0.66, "products", ha="left", va="center", fontsize=FS, color=COLORS["accent_5"],
        zorder=4, bbox=dict(boxstyle="square,pad=0.05", facecolor="#fafafa", edgecolor="none"))
save(fig, Path(__file__).stem, pad=0.05)
