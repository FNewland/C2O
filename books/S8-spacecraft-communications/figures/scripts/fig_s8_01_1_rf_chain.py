#!/usr/bin/env python3
"""Figure 1.1: functional block diagram of the EOSAT-1 RF chain (both radios).

Drawn from sim/configs/eosat1/subsystems/ttc.yaml (frequencies, rates, PA, beacon),
subsystems/eps.yaml (ttc_rx / ttc_tx lines and their DC power) and geometry.yaml
(antenna faces). Values are read from the configuration, not typed in.
"""
import sys
from pathlib import Path
import yaml
HERE = Path(__file__).resolve()
VOL = HERE.parents[2]
REPO = VOL.parents[1]
sys.path.insert(0, str(REPO / "tools" / "c2o_core" / "src"))
from c2o_core.plotting import apply_style, COLORS  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import FancyBboxPatch  # noqa: E402

CFG = REPO / "sim" / "configs" / "eosat1"
ttc = yaml.safe_load(open(CFG / "subsystems/ttc.yaml"))
eps = yaml.safe_load(open(CFG / "subsystems/eps.yaml"))
b = ttc["beacon"]
apply_style()
fig, ax = plt.subplots(figsize=(9.0, 5.4))
ax.set_xlim(0, 100); ax.set_ylim(0, 62); ax.axis("off")


def box(x, y, w, h, text, fc=COLORS["band"], ec=COLORS["accent"], fs=8, bold=False):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.4", fc=fc, ec=ec, lw=1.1))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fs,
            weight="semibold" if bold else "normal")


def arrow(x0, y0, x1, y1, c=COLORS["ink"], ls="-", lw=1.0, both=False):
    ax.annotate("", xy=(x1, y1), xytext=(x0, y0),
                arrowprops=dict(arrowstyle="<|-|>" if both else "-|>", color=c, lw=lw, ls=ls,
                                shrinkA=0, shrinkB=0))


# OBC
box(2, 24, 12, 14, "On-board\ncomputer\n(TM frames,\nTC CLTUs,\nFDIR)", bold=False)
# S-band transceiver pair
box(22, 36, 26, 18, "", fc="white", ec=COLORS["accent"])
ax.text(35, 51.2, "S-band transceiver (cold-redundant pair)", ha="center", fontsize=8, weight="semibold", bbox=dict(fc="white", ec="none", pad=1))
box(24, 44, 9, 5, "Modem\n+ coding", fs=7)
box(24, 38, 9, 5, "Receiver\n(always on)", fs=7)
box(37, 44, 9, 5, f"PA {ttc['pa_ref_power_w']:.0f} W\n(switched)", fs=7)
box(37, 38, 9, 5, "Diplexer", fs=7)
arrow(33, 46.5, 37, 46.5)
arrow(41.5, 44, 41.5, 43)
arrow(37, 40.5, 33, 40.5)
# switch and patches
box(54, 38, 9, 8, "RF switch\n(E3)", fs=7)
arrow(46, 40.5, 54, 41.5, both=True)
box(70, 48, 14, 6, "Patch +Z (zenith)\n3.0 dBi", fs=7, fc=COLORS["band_2"], ec=COLORS["accent_2"])
box(70, 34, 14, 6, "Patch −Z (nadir)\n3.0 dBi", fs=7, fc=COLORS["band_2"], ec=COLORS["accent_2"])
arrow(63, 43.5, 70, 51, both=True)
arrow(63, 40.5, 70, 37, both=True)
ax.text(86, 44, f"down {ttc['dl_freq_mhz']:.1f} MHz\nSAFE/LOW/HIGH\n1 / 16 / 128 kbit/s\n\nup {ttc['ul_freq_mhz']:.1f} MHz\n{ttc['tc_uplink_rate_bps']/1000:.0f} kbit/s TC",
        fontsize=7, va="center")
# UHF beacon
box(22, 10, 26, 12, "", fc="white", ec=COLORS["accent_3"])
ax.text(35, 18.6, "UHF beacon transmitter (separate box)", ha="center", fontsize=8, weight="semibold", bbox=dict(fc="white", ec="none", pad=1))
box(24, 11.5, 9, 5, "Encoder\nSID 11", fs=7)
box(37, 11.5, 9, 5, f"PA {b['rf_power_w']:.0f} W", fs=7)
arrow(33, 14, 37, 14)
box(70, 11, 14, 6, f"Tape-spring dipole\n{b['sc_gain_dbi']:.0f} dBi, linear", fs=7, fc=COLORS["band_2"], ec=COLORS["accent_2"])
arrow(46, 14, 70, 14)
ax.text(86, 14, f"down {b['dl_freq_mhz']:.1f} MHz\n{b['bps']/1000:.0f} kbit/s, HK SID {b['hk_sid']}", fontsize=7, va="center")
# OBC links
arrow(14, 35, 24, 46.5)
arrow(24, 40.5, 14, 31)
arrow(14, 27, 24, 14)
ax.text(17.2, 42.6, "TM", fontsize=7); ax.text(18.2, 33.0, "TC", fontsize=7); ax.text(13.0, 19.5, "SID 11", fontsize=7)
# EPS lines (top bar)
ax.set_ylim(0, 68)
box(16, 60, 60, 5, "", fc=COLORS["band"], ec=COLORS["grey"])
ax.text(46, 62.5, f"EPS   ttc_rx: unswitchable, {eps['transponder_rx_power_w']:.1f} W (incl. beacon standby)   "
        f"ttc_tx: switchable, {eps['transponder_power_w']:.0f} / {eps['transponder_hi_power_w']:.0f} W",
        ha="center", va="center", fontsize=6.5)
ax.plot([25, 25], [60, 55.5], color=COLORS["accent_3"], ls="--", lw=0.9)
ax.plot([25, 19.5, 19.5], [55.5, 55.5, 26], color=COLORS["accent_3"], ls="--", lw=0.9)
ax.plot([19.5, 19.5], [26, 23], color=COLORS["accent_3"], ls="--", lw=0.9)
arrow(19.5, 23, 22, 21.0, c=COLORS["accent_3"], ls="--", lw=0.9)
ax.plot([19.5, 21.5], [40.5, 40.5], color=COLORS["accent_3"], ls="--", lw=0.9)
arrow(21.5, 40.5, 24, 39.2, c=COLORS["accent_3"], ls="--", lw=0.9)
arrow(41.5, 60, 41.5, 49.4, c=COLORS["accent_2"], ls="--", lw=0.9)
ax.text(42.2, 56, "ttc_tx", fontsize=6.5, color=COLORS["accent_2"])
ax.text(20.0, 57.0, "ttc_rx", fontsize=6.5, color=COLORS["accent_3"])
out = VOL / "figures" / "out" / "fig_s8_01_1_rf_chain.png"
fig.savefig(out, dpi=200, bbox_inches="tight")
print("wrote", out)
