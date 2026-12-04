"""Fig 1.3 -- N-squared interface diagram of the hosted AIS payload on EOSAT-1.
Outputs of the element on the diagonal run along its row; inputs come down its column.
Codes: E electrical power, D data/commands, R RF, M mechanical, T thermal."""
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

import p2style as S

S.apply()
els = ["VHF\nantennas\n(E2)", "AIS SDR\npayload\n(E1)", "EPS", "OBC /\nOBDH", "TT&C\n(S-band,\nUHF)",
       "AOCS", "Structure,\nmech-\nanisms", "Thermal"]
n = len(els)
cells = {
    (0, 1): ("R", "VHF signal,\n2 ports"),
    (1, 0): ("E", "deploy\nstatus"),
    (2, 0): ("E", "burn-wire\nrelease"),
    (2, 1): ("E", "rf_payload\nline 3.5 W"),
    (1, 3): ("D", "decoded\nrecords,\nHK"),
    (3, 1): ("D", "modes,\ntime,\nephemeris"),
    (3, 2): ("D", "line\nswitching"),
    (4, 0): ("R", "UHF and\nS-band\ncoupling"),
    (3, 4): ("D", "playback\nVC1"),
    (5, 1): ("D", "attitude\n(tags)"),
    (6, 0): ("M", "stowage,\ndeploy\nloads"),
    (6, 1): ("M", "mounting"),
    (1, 7): ("T", "3.5 W\ndissipated"),
    (7, 1): ("T", "board\ntemperature"),
    (1, 4): ("R", "EMC:\nclock\nemissions"),
}
cc = {"E": S.COL["blue"], "D": S.COL["green"], "R": S.COL["purple"], "M": "#8d6e63", "T": S.COL["orange"]}
fig, ax = plt.subplots(figsize=(9.6, 9.0))
for k in range(n):
    ax.add_patch(Rectangle((k, n - 1 - k), 1, 1, fc=S.COL["ink"] if k > 1 else S.COL["blue"], ec="white", lw=2))
    ax.text(k + 0.5, n - 0.5 - k, els[k], ha="center", va="center", color="white", fontsize=7.4, weight="semibold")
for (i, j), (code, txt) in cells.items():
    ax.add_patch(Rectangle((j, n - 1 - i), 1, 1, fc=cc[code], ec="white", lw=2, alpha=0.18))
    ax.text(j + 0.08, n - 1 - i + 0.86, code, color=cc[code], fontsize=8.5, weight="bold", va="top")
    ax.text(j + 0.5, n - 1 - i + 0.42, txt, ha="center", va="center", fontsize=7.2, color=S.COL["ink"])
for i in range(n):
    for j in range(n):
        if i != j and (i, j) not in cells:
            ax.add_patch(Rectangle((j, n - 1 - i), 1, 1, fc="#f6f6f6", ec="white", lw=2))
ax.set_xlim(0, n); ax.set_ylim(-0.6, n); ax.set_aspect("equal"); ax.axis("off")
lab = [("E", "electrical"), ("D", "data / command"), ("R", "RF / EMC"), ("M", "mechanical"), ("T", "thermal")]
for k, (c, t) in enumerate(lab):
    ax.add_patch(Rectangle((k * 1.78, -0.5), 0.3, 0.3, fc=cc[c], alpha=0.5, ec="none"))
    ax.text(k * 1.78 + 0.4, -0.35, f"{c}  {t}", va="center", fontsize=7.8)
S.save(fig, "fig_P2_1_3_n2")
