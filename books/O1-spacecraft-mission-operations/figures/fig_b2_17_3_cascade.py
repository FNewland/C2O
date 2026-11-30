"""Figure 17.3 — An illustrative EOSAT-1 cascade (Chapter 17 §17.8.1). Timeline
not to scale. Thresholds from Table 17.6 (simulation.yaml eps.load_shed.levels_v,
eps.bus_protection); 32 % SoC and the card sequence (CTG-019, then power
contingency CTG-001, then CTG-009) from §17.8.1. Illustrative scenario."""
from b2_common import *

NAME = "fig_b2_17_3_cascade"
sim = load_yaml("simulation.yaml")["eps"]
lv, bp = sim["load_shed"]["levels_v"], sim["bus_protection"]
H = 4.25
fig, ax = canvas(H)
x0, x1 = 1.10, 5.20
tracks = [("Cause", 3.60), ("Spacecraft\nresponse", 2.35), ("What the\nground sees", 0.85)]
for t, y in tracks:
    r_ = Rectangle((0.04, y - 0.55), W - 0.08, 1.10, facecolor="#f5f6f8", edgecolor="none", zorder=0.3)
    r_._no_contain = True
    ax.add_patch(r_)
    label(ax, 0.10, y, t, fs=FS_SMALL, weight="bold", ha="left", ls=1.0)
# time arrow
arrow(ax, (x0, 0.16), (x1, 0.16), color=GREY, lw=1.0)
label(ax, x0 - 0.05, 0.16, "time, hours\n(not to scale)", fs=FS_SMALL, ha="right", va="center", color=GREY,
      italic=True, ls=1.0)
# cause
c = cbox(ax, 1.75, 3.60, "solar string open:\narray current on one\nwing about half;\nunnoticed in a gap",
         face="white", edge=SEV_R_EDGE)
# spacecraft response events (x positions illustrative)
ev = [(1.95, f"payload line\nshed, {bp['uv_v']} V"), (2.88, f"cooler shed,\n{lv['fpa_cooler']} V"),
      (3.81, f"EPS safe\nmode, {bp['eps_safe_v']} V"), (4.74, f"S-band trans-\nmitter line\nshed, {lv['ttc_tx']} V")]
ys = 2.35
label(ax, 1.62, ys + 0.30, "SoC falls over two eclipses", fs=FS_SMALL, italic=True, color=GREY)
B_ = []
for x, t in ev:
    B_.append(cbox(ax, x, ys - 0.10, t, face="white", edge=ORANGE, w=0.80))
arrow(ax, c.Bm, (B_[0].l, B_[0].cy), color=SEV_R_EDGE, lw=1.0)
for a, b in zip(B_, B_[1:]):
    arrow(ax, a.R, b.L, color=ORANGE, lw=1.0)
# beacon continues
line(ax, [x0, x1], [1.76, 1.76], color=PURPLE, lw=1.4, ls=(0, (1, 1.6)))
label(ax, x0 + 0.05, 1.70, "UHF beacon keeps reporting throughout", fs=FS_SMALL, ha="left", va="top",
      color=PURPLE)
# ground view
g = [(1.78, "AOS: no S-band\ncarrier; CTG-019\nstarted", INK),
     (3.18, "beacon via a second\nstation: SoC 32 %,\napplication running", PURPLE),
     (4.58, "FD reclassifies:\npower contingency;\nCTG-001, CTG-009", SEV_R_EDGE)]
G = []
for x, t, col in g:
    G.append(cbox(ax, x, 1.00, t, face="white", edge=col, w=1.22))
for a, b in zip(G, G[1:]):
    arrow(ax, a.R, b.L, color=INK, lw=1.0)
arrow(ax, B_[3].Bm, (G[0].cx + 0.20, G[0].t), color=SEV_R_EDGE, lw=1.0)
label(ax, 3.18, 0.50, "the first alarm the team sees is the last link of the chain", fs=FS_SMALL, italic=True,
      color=SEV_R_EDGE, ha="center", bg="#f5f6f8")
label(ax, W - 0.08, H - 0.06, "Illustrative scenario", fs=FS_SMALL, ha="right", va="top", italic=True, color=GREY)
save(fig, NAME)
