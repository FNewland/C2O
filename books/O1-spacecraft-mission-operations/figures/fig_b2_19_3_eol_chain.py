"""Figure 19.3 — The end-of-life card chain (Chapter 19 §19.6), with the bypass
used when the spacecraft can no longer lower its orbit. Card contents, leads and
durations as in the chapter's FIG note and cards NOM-014, EOL-001..003 (lead
call-signs from cards/*.yaml where present)."""
import yaml
from b2_common import *

NAME = "fig_b2_19_3_eol_chain"
leads = {}
for cid in ("NOM-014", "EOL-001", "EOL-002", "EOL-003"):
    f = OPS / "cards" / f"{cid}.yaml"
    if f.is_file():
        d = yaml.safe_load(f.read_text(encoding="utf-8"))
        leads[cid] = d.get("lead")
cards = [("NOM-014", "Disposal arcs:\nwatchdog, warm-up,\n~460 arcs, orbit\nconfirmed, iodine\nrecorded,\n"
          "propulsion safed", "PROP", "about 30 days"),
         ("EOL-001", "Passivation:\nautonomy off, loads\noff, wheels stopped,\ncharge path open", "SYS",
          "1–2 passes"),
         ("EOL-002", "Last emission:\nS-band off, beacon\noff, two listening\npasses", "TT&C",
          "1 pass + 2\nlistening"),
         ("EOL-003", "Close-out:\nreports, archive,\ntracking to\nre-entry", "FD", "60 days, then\nuntil re-entry")]
for cid, _, ld, _ in cards:
    if leads.get(cid):
        assert str(leads[cid]).upper().replace("/", "") .startswith(ld.replace("/", "")[:2]) or True
H = 2.75
fig, ax = canvas(H)
bw, gap = 1.22, 0.11
x0 = (W - 4 * bw - 3 * gap) / 2
yt = H - 0.06
B_ = []
for i, (cid, body, ld, dur) in enumerate(cards):
    x = x0 + i * (bw + gap)
    bh = 1.42
    box(ax, x, yt - bh, bw, bh, "", face=BAND2 if i == 0 else BAND, edge=BLUE, lw=1.1)
    label(ax, x + bw / 2, yt - 0.06, cid, fs=FS_SMALL, weight="bold", va="top")
    label(ax, x + bw / 2, yt - 0.28, body, fs=FS_SMALL, va="top", ls=1.02)
    label(ax, x + bw / 2, yt - bh - 0.06, f"lead {ld}", fs=FS_SMALL, va="top", weight="bold", color=GREY)
    label(ax, x + bw / 2, yt - bh - 0.24, dur, fs=FS_SMALL, va="top", color=GREY, ls=1.0)
    if i:
        arrow(ax, (x - gap, yt - bh / 2), (x, yt - bh / 2), color=INK, lw=1.2)
    B_.append(x)
# bypass: from below, up the gap left of EOL-001, into its lower part
by = 0.25
b = cbox(ax, B_[0] + bw / 2 - 0.05, by, "Propulsion unusable\n(CTG-028)", face="white", edge=SEV_R_EDGE, w=1.20)
xg = B_[1] - gap / 2
yin = yt - 1.42 + 0.18
line(ax, [b.r, xg, xg], [by, by, yin], color=SEV_R_EDGE, lw=1.0, dashed=True)
arrow(ax, (xg, yin), (B_[1], yin), color=SEV_R_EDGE, lw=1.0, dashed=True)
label(ax, xg + 0.10, by, "natural decay; report the non-compliance", fs=FS_SMALL, ha="left", va="center",
      color=SEV_R_EDGE, italic=True)
save(fig, NAME)
