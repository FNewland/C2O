"""Figure 12.1 — The LEOP and commissioning card chains for EOSAT-1, in flight
order (Chapter 12 §12.5). Order: the next_card fields of
books/O1-spacecraft-mission-operations/cards/*.yaml, followed from LEOP-001 to NOM-001 (asserted
below). Hand-over states: shortened from each card's end_state. Diamonds: the
phase-5 and phase-6 declaration polls (end of LEOP-003 and COM-013 per the
cards). Cards flown out of numerical order have a heavier border."""
import yaml
from b2_common import *

NAME = "fig_b2_12_1_card_chains"
CARDS = OPS / "cards"
nxt = {}
for f in CARDS.glob("*.yaml"):
    d = yaml.safe_load(f.read_text(encoding="utf-8"))
    if d.get("next_card"):
        nxt[d["id"]] = d["next_card"]["id"]
chain = ["LEOP-001"]
while chain[-1] != "NOM-001":
    chain.append(nxt[chain[-1]])
EXPECT = ["LEOP-001", "LEOP-002", "LEOP-004", "LEOP-007", "LEOP-005", "LEOP-006", "LEOP-003", "COM-001", "COM-002",
          "COM-004", "COM-003", "COM-005", "COM-006", "COM-007", "COM-008", "COM-009", "COM-010", "COM-012",
          "COM-011", "COM-013", "NOM-001"]
assert chain == EXPECT, chain
short = {"LEOP-001": "First acquisition", "LEOP-002": "Initial health check", "LEOP-004": "Solar arrays",
         "LEOP-007": "Sequential power-on", "LEOP-005": "Sun acquisition", "LEOP-006": "Time sync",
         "LEOP-003": "Orbit determination", "COM-001": "EPS", "COM-002": "TCS", "COM-004": "AOCS actuators",
         "COM-003": "Sensor calibration", "COM-005": "Mode transitions", "COM-006": "TT&C link", "COM-007": "OBDH",
         "COM-008": "FDIR configuration", "COM-009": "Payload power on", "COM-010": "FPA cooler",
         "COM-012": "First light", "COM-011": "Payload calibration", "COM-013": "Closure",
         "NOM-001": "Pass start-up"}
handover = {"LEOP-001": "application image", "LEOP-002": "baseline archived", "LEOP-004": "wings deployed",
            "LEOP-007": "units powered", "LEOP-005": "COARSE_SUN hold", "LEOP-006": "clock set",
            "LEOP-003": "", "COM-001": "EPS baseline", "COM-002": "heaters on",
            "COM-004": "NOMINAL on wheels", "COM-003": "trackers aiding", "COM-005": "NOMINAL",
            "COM-006": "LOW; PA on", "COM-007": "watchdog armed", "COM-008": "monitoring on",
            "COM-009": "payload STANDBY", "COM-010": "cooler ready", "COM-012": "first image",
            "COM-011": "calibrated", "COM-013": "", "NOM-001": ""}
poll = {"LEOP-003": "poll: declare phase 5", "COM-013": "poll: declare phase 6"}

per_row = 4
bw, bh = 1.20, 0.43
gx = (W - 0.10 - per_row * bw) / (per_row - 1)
rows = [chain[0:4], chain[4:7], chain[7:11], chain[11:15], chain[15:19], chain[19:21]]
heads = {}
row_h = 0.74
H = 0.10 + len(rows) * row_h + 0.30
fig, ax = canvas(H)
y = H - 0.10
pos = {}
for r, ids in enumerate(rows):
    if r in heads:
        if r:
            y -= 0.20
        label(ax, 0.05, y + (0.26 if r else 0.10), heads[r], fs=FS, weight="bold", ha="left", va="center", color=BLUE)
    yb = y - bh - 0.05
    for k, cid in enumerate(ids):
        x = 0.05 + k * (bw + gx)
        i = chain.index(cid)
        prev = chain[i - 1] if i else None
        out = prev is not None and prev[:3] == cid[:3] and int(cid[-3:]) != int(prev[-3:]) + 1
        fam = cid.split("-")[0]
        face = {"LEOP": BAND2, "COM": BAND, "NOM": "#e6f2e6"}[fam]
        box(ax, x, yb, bw, bh, "", face=face, edge=INK if out else BLUE, lw=2.0 if out else 0.9)
        label(ax, x + bw / 2, yb + bh - 0.035, cid, fs=FS_SMALL, weight="bold", va="top")
        label(ax, x + bw / 2, yb + 0.035, short[cid], fs=FS_SMALL, va="bottom", ls=1.0)
        pos[cid] = (x, yb)
        if handover.get(cid):
            label(ax, x + bw / 2, yb - 0.03, "→ " + handover[cid], fs=FS_SMALL, va="top", italic=True, color=GREY,
                  ls=1.0)
    y -= row_h
# arrows: within a row, and from row end to next row start
for i in range(len(chain) - 1):
    a, b = chain[i], chain[i + 1]
    (xa, ya), (xb, yb_) = pos[a], pos[b]
    if abs(ya - yb_) < 1e-6:
        arrow(ax, (xa + bw, ya + bh / 2), (xb, yb_ + bh / 2), color=INK, lw=1.0)
        if a in poll:
            diamond(ax, (xa + bw + xb) / 2, ya + bh / 2, 0.16, 0.16, face=ORANGE, edge=ORANGE)
    else:
        ym = yb_ + bh + 0.10
        line(ax, [xa + bw, xa + bw + 0.04, xa + bw + 0.04, xb - 0.03, xb - 0.03],
             [ya + bh / 2, ya + bh / 2, ym, ym, yb_ + bh / 2], color=INK, lw=0.9)
        arrow(ax, (xb - 0.03, yb_ + bh / 2), (xb, yb_ + bh / 2), color=INK, lw=0.9, ms=6)
        if a in poll:
            diamond(ax, xa + bw + 0.04, (ya + bh / 2 + ym) / 2, 0.16, 0.16, face=ORANGE, edge=ORANGE)
xa, ya = pos["LEOP-003"]
label(ax, xa + bw + 0.20, ya + bh / 2 - 0.30, poll["LEOP-003"], fs=FS_SMALL, ha="left", va="center", color=ORANGE,
      weight="bold")
xa, ya = pos["COM-013"]
label(ax, xa + bw + 0.20 + bw, ya + bh / 2, poll["COM-013"], fs=FS_SMALL, ha="left", va="center", color=ORANGE,
      weight="bold")
label(ax, W - 0.05, 0.08, "Heavy border: flown out of numerical order", fs=FS_SMALL, ha="right", va="bottom",
      italic=True, color=GREY)
label(ax, 0.05, 0.08, "Peach LEOP, blue COM, green NOM", fs=FS_SMALL, ha="left", va="bottom", italic=True,
      color=GREY)
save(fig, NAME)
