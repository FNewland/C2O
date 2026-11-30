"""Figure 6.4 — Freshness bands for a parameter in a 60-second report (Chapter 6
§6.6, Table 6.7). Thresholds from mcs/staleness.yaml (fresh_factor 0.9,
stale_factor 1.5, floors 10/20 s) applied to the TCS report interval in
telemetry/hk_structures.yaml (60 s). The value cells show the display treatment
described in §6.6; the temperature shown is a placeholder."""
from b2_common import *

NAME = "fig_b2_06_4_freshness"
st = load_yaml("mcs/staleness.yaml")["staleness"]
hk = {s["name"]: s for s in load_yaml("telemetry/hk_structures.yaml")["structures"]}
T = float(hk["TCS"]["interval_s"])
t_f = max(st["floor_fresh_s"], st["fresh_factor"] * T)
t_s = max(st["floor_stale_s"], st["stale_factor"] * T)
assert (T, t_f, t_s) == (60.0, 54.0, 90.0)

H = 2.92
fig, ax = canvas(H)
x0, x1, tmax = 0.30, 5.00, 120.0
X = lambda t: x0 + (x1 - x0) * t / tmax
yb, hb = 1.60, 0.36
for a, b, face, txt in ((0, t_f, "#e6f2e6", "fresh"), (t_f, t_s, SEV_Y, "degraded"),
                        (t_s, tmax, "#e0e0e0", "stale")):
    box(ax, X(a), yb, X(b) - X(a), hb, txt, face=face, edge=GREY, style="rect", fs=FS, lw=0.8)
for t in range(0, 121, 30):
    line(ax, [X(t), X(t)], [yb - 0.05, yb], color=INK, lw=0.8)
    label(ax, X(t), yb - 0.08, f"{t}", fs=FS_SMALL, va="top")
for t in (t_f, t_s):
    line(ax, [X(t), X(t)], [yb - 0.05, yb + hb], color=INK, lw=1.0)
    label(ax, X(t), yb + hb + 0.05, f"{t:.0f} s", fs=FS_SMALL, va="bottom", weight="bold")
line(ax, [X(T), X(T)], [yb, yb + hb + 0.30], color=BLUE, lw=0.9, dashed=True)
label(ax, X(T) + 0.04, yb + hb + 0.30, "60 s: next sample due", fs=FS_SMALL, ha="left", va="center", color=BLUE)
label(ax, (x0 + x1) / 2, yb - 0.30, "Age of the last sample (s), report interval T = 60 s", fs=FS_SMALL,
      va="top")
# display treatment cells
cy, chh = 0.40, 0.36
cells = [((0 + t_f) / 2, "−3.2 °C", dict(color=INK), ""),
         ((t_f + t_s) / 2, "−3.2 °C  (72 s)", dict(color=GREY), "dimmed + age"),
         ((t_s + tmax) / 2, "−3.2 °C  (105 s) STALE", dict(color=GREY, italic=True), "italic + age + marker")]
for t, txt, kw, cap in cells:
    w = tw(txt, FS_SMALL) + 0.14
    box(ax, X(t) - w / 2, cy, w, chh, "", face="white", edge=GREY, style="rect", lw=0.8)
    label(ax, X(t), cy + chh / 2, txt, fs=FS_SMALL, **kw)
    label(ax, X(t), cy + chh + 0.05, cap or "normal", fs=FS_SMALL, va="bottom", color=GREY, italic=True)
box(ax, x0 - 0.10, H - 0.48, x1 - x0 + 0.20, 0.42, "", face="white", edge=SEV_R_EDGE, dashed=True, lw=0.8,
    style="rect")
label(ax, x0, H - 0.27, "NOT ENABLED (separate state): no enabled report carries this parameter;\n"
      "enable the report (TC[3,5]); do not investigate the link.", fs=FS_SMALL, ha="left", va="center",
      color=SEV_R_EDGE, ls=1.1)
label(ax, x0 - 0.04, cy + chh / 2, "", fs=FS_SMALL)
save(fig, NAME)
