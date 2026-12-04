"""Figure 3.2: vendor-claimed board power against TID rating for small-spacecraft OBCs,
redrawn from the values in NASA SST-SOA 'Small Spacecraft Avionics' Table 8-4
[NASA-SOA-AVIONICS], web edition dated 19 May 2026, read 2026-12-01. Vendor claims,
not verified by NASA; the TID basis differs between rows (device, board or system level,
tested, estimated or target), which the marker style shows."""
from _s6style_ch01_04 import *
import matplotlib.pyplot as plt

style()
# product, processor family, P_low W, P_high W, TID krad, basis
rows = [
    ("Kryten-M3", "ARM MCU/SoC FPGA", 0.4, 0.4, 20, "system"),
    ("Sirius OBC", "LEON3FT", 1.3, 1.3, 20, "system"),
    ("Andes OBC", "ARM MCU/SoC FPGA", 0.1, 0.1, 30, "estimated"),
    ("SP1-S", "ARM application", 25, 25, 100, "target"),
    ("SP0-S", "PowerPC", 12, 12, 100, "stated"),
    ("CDH-110", "ARM MCU/SoC FPGA", 2.0, 2.0, 30, "board"),
    ("UMCD", "FPGA", 7, 7, 100, "stated"),
    ("MA61C", "LEON3FT", 1.0, 1.2, 300, "processor"),
    ("CFC-400XS", "FPGA SoC", 6, 25, 30, "stated"),
    ("SDL-25", "LEON3FT", 2, 6, 10, "stated"),
    ("Centaur SBC", "LEON3FT", 4, 4, 60, "stated"),
]
fam_col = {"LEON3FT": BLUE, "ARM MCU/SoC FPGA": GREEN, "ARM application": TEAL,
           "PowerPC": PURPLE, "FPGA": ORANGE, "FPGA SoC": GOLD}
mk = {"system": "s", "board": "s", "processor": "D", "estimated": "o", "target": "o", "stated": "^"}
fig, ax = plt.subplots(figsize=(6.6, 4.0))
for nm, fam, p0, p1, tid, basis in rows:
    p = (p0 * p1) ** 0.5
    hollow = basis in ("estimated", "target")
    ax.plot(tid, p, mk[basis], ms=7, color=fam_col[fam], mfc="white" if hollow else fam_col[fam], mew=1.4)
    if p1 > p0:
        ax.plot([tid, tid], [p0, p1], color=fam_col[fam], lw=1.2)
    ax.annotate(nm, (tid, p), xytext=(5, 3), textcoords="offset points", fontsize=6.8, color=INK)
ax.axvline(12, color=GREY, ls=":", lw=1)
ax.text(12.5, 0.16, "EOSAT-1 part requirement\n12 krad(Si) (E4)", fontsize=6.8, color=GREY, va="bottom")
ax.set_xscale("log"); ax.set_yscale("log")
ax.set_xlim(7, 600); ax.set_ylim(0.06, 40)
ax.set_xlabel("TID rating claimed by vendor, krad(Si)"); ax.set_ylabel("Board power, W")
h = [plt.Line2D([], [], color=c, marker="o", ls="", ms=6, label=f) for f, c in fam_col.items()]
h += [plt.Line2D([], [], color=INK, marker="s", ls="", ms=6, label="system/board-level TID"),
      plt.Line2D([], [], color=INK, marker="D", ls="", ms=6, label="processor-level TID"),
      plt.Line2D([], [], color=INK, marker="^", ls="", ms=6, label="level not stated"),
      plt.Line2D([], [], color=INK, marker="o", mfc="white", ls="", ms=6, label="estimated or target")]
ax.legend(handles=h, fontsize=6.3, loc="lower right", ncol=2)
save(fig, "fig_S6_03_2_obc_power_tid")
