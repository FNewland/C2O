"""Figure 5.4 — Shift handover on a pass timeline (Chapter 5 §5.8).
Passes: a real three-hour stretch of the five-station EOSAT-1 contact pattern,
computed with the repository's propagator (orbit.yaml TLE, 5 deg masks, 10 s
step) from t0. The handover is placed in the first gap of at least 45 min after
t0 + 2 h; NOM-012 steps 1-5 from §5.8.1; one-hour overlap as quoted in §5.8.4
(NASA mission control). Shift times are illustrative."""
from b2_common import *

NAME = "fig_b2_05_4_handover"
p, t0, orbit = propagator()
wins = p.contact_windows(duration_s=24 * 3600, step_s=10)
m = lambda s: (iso(s) - t0).total_seconds() / 60
iv = sorted((m(w["aos"]), m(w["los"]), w["gs_name"], w["max_elevation_deg"]) for w in wins)
merged = []
for a, b, *_ in iv:
    if merged and a <= merged[-1][1]:
        merged[-1][1] = max(merged[-1][1], b)
    else:
        merged.append([a, b])
gap = next((merged[i][1], merged[i + 1][0]) for i in range(len(merged) - 1)
           if merged[i][1] > 120 and merged[i + 1][0] - merged[i][1] >= 45)
ws, we = gap[0] - 50, gap[0] - 50 + 180            # three-hour window
H = 2.85
CODE = {"Svalbard": "SVA", "Inuvik": "INU", "Iqaluit": "IQA", "Troll": "TRO", "O'Higgins": "OHI"}
fig = plt.figure(figsize=(W, H))
ax = fig.add_axes([0.03, 0.37, 0.94, 0.61])
ax.set_xlim(ws, we)
ax.set_ylim(-1.4, 4.9)
ax.axis("off")
hs, he = gap[0] + 5, gap[1] - 5
# shifts
ax.add_patch(Rectangle((ws, 4.25), he - ws, 0.6, facecolor=BAND, edgecolor=BLUE, lw=0.8))
ax.text(ws + 2, 4.55, "Outgoing shift (has the console)", fontsize=FS_SMALL, va="center")
ax.add_patch(Rectangle((he, 4.25), we - he, 0.6, facecolor=BAND2, edgecolor=ORANGE, lw=0.8))
ax.text(we - 2, 4.55, "Incoming shift", fontsize=FS_SMALL, va="center", ha="right")
# overlap band: outgoing team available for one hour after the handover
ov = Rectangle((he, 3.0), 60, 1.15, facecolor="white", edgecolor=BLUE, lw=0.8, hatch="////")
ax.add_patch(ov)
ax.text(he + 30, 3.575, "outgoing team\navailable (1 h)", fontsize=FS_SMALL, ha="center", va="center",
        bbox=dict(boxstyle="square,pad=0.05", facecolor="white", edgecolor="none"), linespacing=1.05)
# handover block
ax.add_patch(Rectangle((hs, 1.75), he - hs, 1.15, facecolor=SEV_Y, edgecolor=GOLD, lw=0.9))
ax.text((hs + he) / 2, 2.325, "Handover\nNOM-012 1–5", fontsize=FS_SMALL, ha="center", va="center",
        linespacing=1.05)
# passes
placed = []
for a, b, gs, el in iv:
    if b < ws or a > we:
        continue
    a_, b_ = max(a, ws), min(b, we)
    ax.add_patch(Rectangle((a_, 0.35), b_ - a_, 0.75, facecolor=BLUE, edgecolor="none"))
    lvl = sum(1 for (pa, pb) in placed if pa < b_ + 6 and pb > a_ - 6)
    placed.append((a_, b_))
    ax.text((a_ + b_) / 2, 1.20 + 0.55 * lvl, CODE[gs], fontsize=FS_SMALL, ha="center", va="bottom")
ax.plot([ws, we], [0.35, 0.35], color=INK, lw=0.8)
# label the last outgoing and first incoming pass
ax.annotate("last pass of the\noutgoing team", xy=(gap[0] - 3, 0.35), xytext=(gap[0] - 3, -0.75),
            fontsize=FS_SMALL, ha="right", va="center", arrowprops=dict(arrowstyle="-", color=GREY, lw=0.6),
            annotation_clip=False)
ax.annotate("first pass of the\nincoming team", xy=(gap[1] + 3, 0.35), xytext=(gap[1] + 3, -0.75),
            fontsize=FS_SMALL, ha="left", va="center", arrowprops=dict(arrowstyle="-", color=GREY, lw=0.6),
            annotation_clip=False)
ax.text((gap[0] + gap[1]) / 2, 0.70, f"gap {gap[1] - gap[0]:.0f} min", fontsize=FS_SMALL, ha="center",
        va="center", color=GREY)
# time axis
axt = fig.add_axes([0.03, 0.215, 0.94, 0.01])
axt.set_xlim(0, 180)

axt.set_xticks(range(0, 181, 30))
axt.set_xticklabels([f"{x // 60}:{x % 60:02d}" for x in range(0, 181, 30)])
axt.tick_params(labelsize=FS_SMALL)
axt.set_yticks([])
for s_ in ("left", "right", "top"):
    axt.spines[s_].set_visible(False)
axt.grid(False)
fig.text(0.01, 0.005, "Hours. Passes: a computed three-hour stretch (SVA Svalbard, INU Inuvik, IQA Iqaluit,\n"
         "TRO Troll, OHI O'Higgins)", fontsize=FS_SMALL, ha="left", va="bottom", color=GREY, style="italic",
         linespacing=1.05)
save(fig, NAME)
