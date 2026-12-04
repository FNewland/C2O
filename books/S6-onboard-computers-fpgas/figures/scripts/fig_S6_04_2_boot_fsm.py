"""Figure 4.2: EOSAT-1 boot state machine as modelled in obdh_basic.py (boot_state 0x0A15,
sw_image 0x0311) with the manual 04 §3 transitions."""
from _s6style_ch01_04 import *
from matplotlib.patches import FancyArrowPatch

style()
fig, ax = canvas(7.4, 4.8, (0, 10), (0, 6.6))
W, H = 2.5, 1.1
st = {
    "POR": (0.3, 4.6, "Power-on reset\n(line 0 on,\nclock to J2000)", LIGHT2, ORANGE),
    "BL": (3.75, 4.6, "0  BOOTLOADER\nsw_image = 0\nbeacon SID 11 only", LIGHT, BLUE),
    "VER": (7.2, 4.6, "1  VERIFYING\nCRC window 10 s\n(boot_app_timer)", LIGHT, BLUE),
    "APP": (7.2, 1.6, "2  APPLICATION\nsw_image = 1\nNOMINAL, full HK", LIGHT3, GREEN),
    "FAIL": (3.75, 1.6, "3  FAILED\nlast boot failed CRC;\nstill in bootloader", "#fdecea", "#b71c1c"),
}
for k, (x, y, t, fc, ec) in st.items():
    box(ax, x, y, W, H, t, fc=fc, ec=ec, fs=7.0)


def arr(p0, p1, col=INK, ls="-"):
    ax.add_patch(FancyArrowPatch(p0, p1, arrowstyle="-|>", mutation_scale=9, color=col, lw=1.1,
                                 shrinkA=1, shrinkB=1, ls=ls))


arr((2.8, 5.15), (3.75, 5.15)); ax.text(3.27, 5.25, "always", ha="center", fontsize=6.6)
arr((6.25, 5.15), (7.2, 5.15))
ax.text(6.72, 5.95, "OBC_BOOT_APP (func 55), or\nauto-boot 10 s after a reboot\nunless OBC_BOOT_INHIBIT", ha="center", fontsize=6.6)
arr((8.45, 4.6), (8.45, 2.7)); ax.text(8.55, 3.65, "CRC good:\nBOOT_COMPLETE", fontsize=6.6, color=GREEN)
arr((7.6, 4.6), (6.25, 2.95), col="#b71c1c"); ax.text(6.2, 4.0, "CRC bad:\nBOOT_FAILURE", fontsize=6.6, color="#b71c1c", ha="right")
arr((5.6, 2.7), (7.2, 4.75), col=GREY); ax.text(6.6, 3.0, "retry after a good\nimage is loaded:\nOBC_BOOT_APP", fontsize=6.6, color=GREY, ha="left")
# reboot path from APP back to BL, routed below
ax.plot([8.45, 8.45, 3.2, 3.2], [1.6, 0.9, 0.9, 4.85], color=ORANGE, lw=1.1, ls="--")
arr((3.2, 4.85), (3.75, 4.85), col=ORANGE, ls="--")
ax.text(5.85, 0.4, "watchdog bite, OBC_REBOOT (func 52), unit switch, uncorrectable\nmemory error: reboot_count + 1, clock reset, back to state 0",
        ha="center", fontsize=6.6, color=ORANGE)
ax.text(0.2, 2.6, "FDIR: reboot_count > 4\n-> spacecraft EMERGENCY\n(fdir.yaml)\n\nManual 04 §2.2: three\nconsecutive resets hold\nthe OBC in the bootloader\n(not in the model; I3)",
        fontsize=6.6, color=INK, va="center")
save(fig, "fig_S6_04_2_boot_fsm")
