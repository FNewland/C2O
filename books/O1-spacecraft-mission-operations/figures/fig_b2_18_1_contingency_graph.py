"""Figure 18.1 — The contingency set as a graph (Chapter 18 §18.2, Table 18.1).
Nodes, groups, formats (spread / quick / pointer) and edges ("sends you to") are
parsed from Table 18.1 in chapters/18_contingency_cards.md at run time, so the
figure follows the table. Emphasised chains are three that exist in the table."""
import math
import re
from b2_common import *

NAME = "fig_b2_18_1_contingency_graph"
src = (OPS / "chapters" / "18_contingency_cards.md").read_text(encoding="utf-8")
tab = src[src.index("**Table 18.1**"):]
tab = tab[:tab.index("*[Source")]
nodes, edges, group_of = {}, [], {}
group = None
for row in tab.splitlines():
    if not row.startswith("| ") or row.startswith("| Group") or row.startswith("|---"):
        continue
    c = [x.strip() for x in row.strip().strip("|").split("|")]
    if c[0]:
        group = re.sub(r"\s*\(§[\d.]+\)", "", c[0])
    cid, fmt = c[1], c[4]
    nodes[cid] = fmt
    group_of[cid] = group
    for t in re.findall(r"(?:CTG|EMG)-\d{3}", c[5]):
        edges.append((cid, t))
groups = list(dict.fromkeys(group_of.values()))
EMG = sorted({t for _, t in edges if t.startswith("EMG")} | {f"EMG-00{i}" for i in range(1, 7)})
CHAINS = [("CTG-020", "CTG-003"), ("CTG-003", "EMG-004"), ("CTG-010", "CTG-021"), ("CTG-021", "EMG-003"),
          ("CTG-002", "CTG-007"), ("CTG-007", "EMG-005")]
assert all(e in edges for e in CHAINS), [e for e in CHAINS if e not in edges]
gcol = {groups[0]: ORANGE, groups[1]: BLUE, groups[2]: PURPLE, groups[3]: TEAL, groups[4]: GOLD,
        groups[5]: GREY}
short = {"Power and thermal": "Power,\nthermal", "Attitude": "Attitude", "Communications": "Comms",
         "Data handling": "Data\nhandling", "Payload and propulsion": "Payload,\npropulsion",
         "Retired pointers": "Retired\npointers"}

rh = 0.62
H = 0.35 + rh * len(groups) + 0.42
fig, ax = canvas(H)
P = {}
x0, dx = 0.96, 0.46
for gi, g in enumerate(groups):
    y = H - 0.40 - gi * rh
    ids = [n for n in nodes if group_of[n] == g]
    ax.add_patch(Rectangle((0.04, y - rh / 2 + 0.04), 4.40, rh - 0.08, facecolor=gcol[g], alpha=0.08,
                           edgecolor="none", zorder=0.2))
    label(ax, 0.08, y, short.get(g, g), fs=FS_SMALL, ha="left", color=gcol[g], weight="bold", ls=1.0)
    for k, n in enumerate(ids):
        P[n] = (x0 + k * dx, y)
ex = 4.95
for i, e in enumerate(EMG):
    P[e] = (ex, H - 0.72 - i * (rh * (len(groups) - 1) - 0.27) / (len(EMG) - 1))


def node_size(n):
    f = nodes.get(n, "")
    return (0.44, 0.40) if f == "Spread" else (0.41, 0.37)


def clip(a, b):
    """Shorten segment a->b to the node boundaries."""
    (xa, ya), (xb, yb) = P[a], P[b]
    out = []
    for (x, y), (ox, oy), n in (((xa, ya), (xb, yb), a), ((xb, yb), (xa, ya), b)):
        w, h = node_size(n) if not n.startswith("EMG") else (0.46, 0.34)
        dxv, dyv = ox - x, oy - y
        s = min((w / 2) / abs(dxv) if dxv else 1e9, (h / 2) / abs(dyv) if dyv else 1e9)
        out.append((x + dxv * s, y + dyv * s))
    return out


for a, b in edges:
    if a not in P or b not in P:
        continue
    p0, p1 = clip(a, b)
    same_row = abs(P[a][1] - P[b][1]) < 1e-6
    emph = (a, b) in CHAINS
    to_emg = b.startswith("EMG")
    col = SEV_R_EDGE if to_emg else (INK if emph else "#9a9a9a")
    lw = 2.0 if emph else (0.9 if to_emg else 0.6)
    arrow(ax, p0, p1, color=col, lw=lw, ms=5 if not emph else 7, rad=-0.45 if same_row else 0.0,
          dashed=nodes.get(a) == "Pointer", z=1.6 if emph else 1.2)
for n, (x, y) in P.items():
    if n.startswith("EMG"):
        ax.add_patch(RegularPolygon((x, y), 8, radius=0.20, orientation=math.pi / 8, facecolor=SEV_R,
                                    edgecolor=SEV_R_EDGE, lw=1.2, zorder=3))
        label(ax, x, y, n.replace("-", "\n"), fs=FS_SMALL, weight="bold", ls=0.95, z=4)
        continue
    w, h = node_size(n)
    f = nodes[n]
    box(ax, x - w / 2, y - h / 2, w, h, n.replace("-", "\n"), face="white", edge=gcol[group_of[n]],
        lw=1.4 if f == "Spread" else 0.9, dashed=f == "Pointer", fs=FS_SMALL,
        weight="bold" if f == "Spread" else "normal")
label(ax, ex, H - 0.06, "Emergency\ncards", fs=FS_SMALL, weight="bold", color=SEV_R_EDGE, va="top", ls=1.0)
label(ax, 0.06, 0.20, "Bold box: spread; plain box: quick card; dashed: retired pointer.\n"
      "Thick arrows: three chains; red arrows: edges into the emergency (EMG) cards.", fs=FS_SMALL, ha="left",
      va="center", italic=True, color=GREY, ls=1.1)
save(fig, NAME)
