"""Figure 11.1 — From archive to trend (Chapter 11 §11.2-§11.3). Generic
pipeline; EOSAT-1 packet store names from mcs/pus_services.yaml (HK, Event,
Science, Alarm stores); report types from configs/eosat1/reports (pass report,
daily operations review, anomaly investigation). Drawn from the text."""
from b2_common import *

NAME = "fig_b2_11_1_archive_to_trend"
stores = [s["name"] for s in load_yaml("mcs/pus_services.yaml")["pus_services"]["service_15"]["stores"]] \
    if "pus_services" in load_yaml("mcs/pus_services.yaml") else None
H = 4.30
fig, ax = canvas(H)
cw = 1.38
label(ax, 0.06 + cw / 2, H - 0.06, "Inputs", fs=FS_SMALL, weight="bold", color=GREY, va="top")
label(ax, 2.40, H - 0.06, "Ingest and archive", fs=FS_SMALL, weight="bold", color=GREY, va="top")
label(ax, 4.26, H - 0.06, "Products", fs=FS_SMALL, weight="bold", color=GREY, va="top")
ins = [("Real-time TM\n(stations, during passes)", BLUE), ("Stored TM (S15 dumps:\nHK, event, science,\nalarm stores)", TEAL),
       ("Command history", PURPLE), ("Event logs", GOLD)]
ys = [3.55, 2.70, 1.95, 1.40]
for (t, c), y in zip(ins, ys):
    b_ = cbox(ax, 0.06 + cw / 2, y, t, w=cw, face="white", edge=c)
    arrow(ax, b_.R, (1.56, y), color=c, lw=1.0)
I = cbox(ax, 2.40, 3.10, "Ingest: de-duplicate\nacross stations and\npaths; correlate\non-board time to UTC",
         w=1.46, h=1.10, face=BAND, edge=BLUE, lw=1.2)
A = cbox(ax, 2.40, 1.55, "Archive: packets,\nparameters, commands,\nevents, configuration\nversions in force",
         w=1.46, h=1.10, face=BAND2, edge=GOLD, lw=1.4)
line(ax, [1.56, 1.56], [ys[-1], ys[0]], color=GREY, lw=1.0)
arrow(ax, (1.56, I.cy), I.L, color=GREY, lw=1.0)
arrow(ax, I.Bm, A.T, color=INK, lw=1.2)
prods = ["Short-term trend plots with\neclipse, contact and limit overlays",
         "Per-orbit statistics (min, mean,\nmax; eclipse-phased)",
         "Long-term trends against the\ncommissioning baseline",
         "Pass, daily and anomaly reports",
         "Archive minus live:\ndata-loss measure"]
py = [3.60, 2.95, 2.30, 1.75, 1.18]
px = 4.26
B_ = []
for t, y in zip(prods, py):
    B_.append(cbox(ax, px, y, t, w=1.96, face="white", edge=GREEN))
xs = 3.20
line(ax, [A.r, xs], [A.cy, A.cy], color=GREEN, lw=1.0)
line(ax, [xs, xs], [py[-1], py[0]], color=GREEN, lw=1.0)
for b_ in B_:
    arrow(ax, (xs, b_.cy), b_.L, color=GREEN, lw=1.0)
arrow(ax, B_[1].Bm, B_[2].T, color=GREEN, lw=0.9, dashed=True)
label(ax, 0.06, 0.50, "Every product is drawn from the same archive, on the same on-board time base; stored\n"
      "telemetry fills the gaps between passes.", fs=FS_SMALL, ha="left", va="center", italic=True, color=GREY,
      ls=1.1)
save(fig, NAME)
