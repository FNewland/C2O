"""Fig 9.1 -- passive-sensing bands of ITU-R RS.2017 Table 2 against the
absorption-line positions that set what each band senses. Schematic: no
opacity model is drawn (see CHANGES_ch09.md)."""
from figstyle_ch09_12 import apply_style, save, C, GREY, INK, BAND
import matplotlib.pyplot as plt

apply_style()
bands = [  # GHz lower, upper, label (ITU-RS2017 Table 2)
    (1.370, 1.427, "1.4: soil moisture, salinity"),
    (23.6, 24.0, "23.8: total\nwater vapour"),
    (31.3, 31.8, "31.5: window,\ncloud liquid"),
    (50.2, 50.4, "50.3"),
    (52.6, 59.3, "52.6-59.3: O$_2$ temperature\nsounding"),
    (86.0, 92.0, "89: window,\nprecipitation"),
    (164.0, 167.0, "166: window"),
    (174.8, 191.8, "174.8-191.8: H$_2$O\nhumidity sounding"),
]
lines = [(22.235, "H$_2$O 22.235"), (60.0, "O$_2$ complex\n50-70"), (118.75, "O$_2$ 118.75"),
         (183.31, "H$_2$O 183.31")]
fig, ax = plt.subplots(figsize=(7.2, 3.6))
ax.set_xscale("log")
ax.set_xlim(1, 400)
n = len(bands)
ax.set_ylim(-0.8, n - 0.2)
for f, lab in lines:
    ax.axvline(f, color=C[1], lw=1.0, ls="--", zorder=1)
    ax.text(f * 0.97, n - 0.25, lab.replace("\n", " "), fontsize=6.5, color=C[1], ha="right", va="top", rotation=90)
for i, (lo, hi, lab) in enumerate(bands):
    y = n - 1 - i - 0.5
    w = max(hi - lo, 0.012 * hi)          # make very narrow bands visible
    ax.barh(y, w, left=(lo + hi) / 2 - w / 2, height=0.55, color=C[0], zorder=2)
    ax.text(hi * 1.12, y, lab.replace("\n", " "), va="center", fontsize=7, color=INK)
ax.set_yticks([])
ax.spines["left"].set_visible(False)
ax.set_xlabel("Frequency (GHz)")
ax.set_xticks([1, 2, 5, 10, 20, 50, 100, 200])
ax.set_xticklabels(["1", "2", "5", "10", "20", "50", "100", "200"])
save(fig, "fig_P2_9_2_passive_bands")
