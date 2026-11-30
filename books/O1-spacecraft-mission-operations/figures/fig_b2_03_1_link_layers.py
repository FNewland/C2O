"""Figure 3.1 — The space-link layers for EOSAT-1 (Chapter 3 §3.1, §3.3).
Services: Table 3.1. Frames: §3.3 (1115-octet TM frames; VC 0 real time, VC 1
playback, VC 7 idle). Rates and bands: subsystems/ttc.yaml. CCSDS documents by
number and title only (no figure copied)."""
from b2_common import *

NAME = "fig_b2_03_1_link_layers"
H = 4.40
fig, ax = canvas(H)

x0, lw_ = 0.06, 3.95
layers = [
    ("Applications and PUS services",
     "Telecommands are requests, telemetry reports are answers.\n"
     "EOSAT-1 services 1, 2, 3, 5, 6, 8, 9, 11, 12, 13, 15, 17, 18, 19, 20", BLUE, True),
    ("Space packets (CCSDS 133.0-B-2)",
     "Primary header: APID, sequence count, length.\n"
     "PUS secondary header: service, subtype, on-board time (TM)", BLUE, True),
    ("Transfer frames",
     "TM frames (CCSDS 132.0-B-3), 1115 octets; virtual channels\n"
     "0 real time, 1 playback, 7 idle. TC frames (CCSDS 232.0-B-4)", TEAL, False),
    ("Synchronisation and channel coding",
     "TM: sync marker, Reed-Solomon and convolutional coding\n"
     "(CCSDS 131.0-B-5). TC: BCH code blocks (CCSDS 231.0-B-4)", GREY, False),
    ("RF and modulation",
     "S-band 2025 MHz up (4 kbit/s); 2200 MHz down at 1, 16 or\n"
     "128 kbit/s; BPSK or QPSK", GREY, False),
]
lh, gap = 0.74, 0.08
top = H - 0.10
for i, (head, body, col, focus) in enumerate(layers):
    y = top - (i + 1) * lh - i * gap
    box(ax, x0, y, lw_, lh, "", face=BAND if focus else "white", edge=col, lw=1.4 if focus else 1.0,
        style="rect")
    label(ax, x0 + 0.10, y + lh - 0.08, f"{i + 1}  {head}", fs=FS, weight="bold", ha="left", va="top",
          color=col if col != GREY else INK)
    label(ax, x0 + 0.10, y + lh - 0.29, body, fs=FS_SMALL, ha="left", va="top", ls=1.15)
    if i < len(layers) - 1:
        pass

# brackets on the right
bx = x0 + lw_ + 0.10


def bracket(i0, i1, text, italic=False):
    ya = top - i0 * (lh + gap)
    yb = top - (i1 + 1) * lh - i1 * gap
    line(ax, [bx, bx + 0.08, bx + 0.08, bx], [ya - 0.04, ya - 0.04, yb + 0.04, yb + 0.04], color=INK, lw=0.9)
    label(ax, bx + 0.14, (ya + yb) / 2, text, fs=FS_SMALL, ha="left", va="center", ls=1.1, italic=italic)


bracket(0, 1, "This chapter:\nwhere the\noperator\nworks")
bracket(2, 2, "This chapter,\nbriefly")
bracket(3, 4, "Signals\nfrom Space", italic=True)
label(ax, x0, 0.04, "Shaded: the operator's focus", fs=FS_SMALL, ha="left", va="bottom", italic=True,
      color=GREY)
save(fig, NAME)
