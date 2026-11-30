"""BOM hierarchy tree (spacecraft → subsystem → assembly → component → part) with
per-node roll-up columns: mass, power, cost, lowest TRL, longest lead time.
Illustrative values for a 3U CubeSat; roll-ups are computed from the leaves."""
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
from oer_style import apply_style, COLORS, save

apply_style()

# (level, item ID, description, qty, mass g, power W, cost kCAD, TRL, lead wk)
# Costs: illustrative, converted from EUR at 1.5782 CAD/EUR; power board and battery masses
# from the GomSpace P31u (100 g, 0.16 W) and BP4 (270 g) datasheets.
# Leaves carry unit values; parents are rolled up (quantity-weighted) below.
rows = [
    (0, "S/C-001",         "Spacecraft",                 1, None, None, None, None, None),
    (1, "STR-000",         "Structure",                  1, 350,  0.0, 12.6,  9,  8),
    (1, "EPS-000",         "Electrical power",           1, None, None, None, None, None),
    (2, "EPS-SA-000",      "Solar array assembly",       1, None, None, None, None, None),
    (3, "EPS-SA-001",      "Solar cell string",          3, None, None, None, None, None),
    (4, "EPS-SA-001-01",   "Azur 3G30C cell",            8, 2.5,  0.0,  0.32, 9,  8),
    (4, "EPS-SA-001-02",   "Bypass diode",               8, 0.1,  0.0,  0.02, 9,  2),
    (3, "EPS-SA-002",      "Substrate panel",            2, 45,   0.0,  1.26, 8, 10),
    (2, "EPS-BAT-000",     "Battery assembly",           1, 270,  0.5,  5.1,  9, 12),
    (2, "EPS-PCB-000",     "Power board",                1, 100,  0.16, 13.4, 9, 12),
    (1, "OBC-000",         "On-board computer",          1, 80,   1.2, 15.8,  9, 10),
    (1, "AOCS-000",        "Attitude control",           1, 430,  4.5, 66.3,  7, 20),
    (1, "TTC-000",         "Communications",             1, 180,  8.0, 32.4,  9, 14),
    (1, "PLD-000",         "Payload (imager)",           1, 600,  5.0, 91.5,  6, 26),
    (1, "HAR-000",         "Harness",                    1, 120,  0.0,  3.9,  9,  4),
]

# ---- roll-up: each node's totals = qty × (sum of children or its own unit values)
n = len(rows)
tot = [None] * n  # per-node *per-unit* totals (mass, power, cost, minTRL, maxLead)


def children(i):
    lvl = rows[i][0]
    j = i + 1
    while j < n and rows[j][0] > lvl:
        if rows[j][0] == lvl + 1:
            yield j
        j += 1


def rollup(i):
    lvl, _id, _d, qty, m, p, c, trl, lead = rows[i]
    kids = list(children(i))
    if not kids:
        tot[i] = (m, p, c, trl, lead)
        return tot[i]
    M = P = C = 0.0
    TRL, LEAD = 9, 0
    for k in kids:
        km, kp, kc, kt, kl = rollup(k)
        q = rows[k][3]
        M += q * km
        P += q * kp
        C += q * kc
        TRL = min(TRL, kt)
        LEAD = max(LEAD, kl)
    tot[i] = (M, P, C, TRL, LEAD)
    return tot[i]


rollup(0)
is_leaf = [not list(children(i)) for i in range(n)]

# ---- drawing (data units = inches; sized for the 4.42 in print column, all text 8.5 pt)
FS = 8.5
RP = 0.235                       # row pitch (in)
W = 5.62
H = 0.62 + RP * n + 0.5 + 0.55   # bottom note, rows, header, top note
fig = plt.figure(figsize=(W, H))
ax = fig.add_axes([0, 0, 1, 1])
ax.set_axis_off()
ax.set_xlim(0, W)
ax.set_ylim(0, H)
ax.grid(False)

x_ind = 0.05      # left margin
dx = 0.14         # indent per level
x_desc = 1.66     # description column start
cols = [("Qty", 3.34), ("Mass\n(g)", 3.8), ("Power\n(W)", 4.27),
        ("Cost\n(kCAD)", 4.8), ("TRL\n(min)", 5.17), ("Lead\n(wk)", 5.6)]
level_colors = [COLORS["accent"], COLORS["accent_6"], COLORS["accent_3"],
                COLORS["accent_5"], COLORS["grey"]]

y0 = 0.62                        # centre of the last row sits at y0 + RP/2
def row_y(i):
    return y0 + RP * (n - 1 - i) + RP / 2

# header
y_rule = y0 + RP * n + 0.04
yh = y_rule + 0.2
ax.text(x_ind, yh, "Item ID", fontsize=FS, fontweight="bold", va="center")
ax.text(x_desc, yh, "Description", fontsize=FS, fontweight="bold", va="center")
for name, xc in cols:
    ax.text(xc, yh, name, fontsize=FS, fontweight="bold", va="center", ha="right",
            linespacing=1.0)
ax.plot([0, W], [y_rule, y_rule], color=COLORS["ink"], lw=0.8)
ax.text(x_ind, H - 0.03, "Indent = BOM level (0 spacecraft, 1 subsystem, 2 assembly,\n"
        "3 component, 4 part). Bold rows are roll-ups of the rows beneath them.",
        fontsize=FS, style="italic", color=COLORS["grey"], va="top", linespacing=1.15)

for i, (lvl, iid, desc, qty, *_) in enumerate(rows):
    y = row_y(i)
    bold = not is_leaf[i]
    if lvl == 0:
        ax.add_patch(Rectangle((0, y - RP / 2), W, RP, facecolor=COLORS["band"],
                               edgecolor="none", zorder=0))
    elif i % 2 == 0:
        ax.add_patch(Rectangle((0, y - RP / 2), W, RP, facecolor="#f6f6f6",
                               edgecolor="none", zorder=0))
    x = x_ind + dx * lvl
    # tree connector lines
    if lvl > 0:
        px = x_ind + dx * (lvl - 1) + 0.04
        ax.plot([px, x - 0.025], [y, y], color=COLORS["grey_light"], lw=0.9, zorder=1)
        # vertical line up to parent row
        j = i - 1
        while rows[j][0] >= lvl:
            j -= 1
        ax.plot([px, px], [y, row_y(j) - RP * 0.42], color=COLORS["grey_light"], lw=0.9, zorder=1)
    ax.text(x, y, iid, fontsize=FS, va="center", family="DejaVu Sans Mono",
            color=level_colors[lvl], fontweight="bold" if bold else "normal")
    ax.text(x_desc, y, desc, fontsize=FS, va="center",
            fontweight="bold" if bold else "normal")
    M, P, C, T, L = tot[i]
    vals = [f"{qty}", f"{M:.0f}" if M >= 10 else f"{M:.1f}", f"{P:.1f}", f"{C:.2f}" if C < 1 else f"{C:.1f}",
            f"{T}", f"{L}"]
    for (name, xc), v in zip(cols, vals):
        ax.text(xc, y, v, fontsize=FS, va="center", ha="right",
                fontweight="bold" if bold else "normal")

# footnote on roll-up rules
ax.text(x_ind, 0.03, "Roll-up rules: mass, power and cost are quantity-weighted sums of the\n"
        "children; TRL is the minimum and lead time the maximum over the children.\n"
        "Leaf values are per unit (illustrative).",
        fontsize=FS, style="italic", color=COLORS["grey"], va="bottom", linespacing=1.15)

save(fig, Path(__file__).stem, pad=0.05)
