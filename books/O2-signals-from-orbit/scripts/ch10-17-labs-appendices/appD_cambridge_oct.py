"""appD_cambridge_oct at the rev 4 page size (4.43 in wide, 8 pt text, 300 dpi). Numbers as in figs_rev3/rev3_figs.py."""
import sys; sys.path.insert(0, "tools/figs_rev3")
from style import *
setup()
plt.rcParams.update({"font.size": 8, "axes.titlesize": 8.5, "xtick.labelsize": 7.5, "ytick.labelsize": 7.5,
                     "legend.fontsize": 7.5, "savefig.dpi": 300})
sats = ["T-MicroSat-2\nGMSK 9600", "CANVAS\nGMSK 9600", "FUNcube-1\nBPSK, AO-40", "QMR-KWT-2\nGMSK, USP",
        "SVYATOBOR-1\nGMSK 2400", "ROBUSTA-3A\nGMSK 9600"]
fr = [49, 40, 9, 6, 6, 3]; el = [84, 48, 35, 14, 28, 85]
sats = ["T-MicroSat-2 · GMSK 9600", "CANVAS · GMSK 9600", "FUNcube-1 · BPSK, AO-40", "QMR-KWT-2 · GMSK, USP",
        "SVYATOBOR-1 · GMSK 2400", "ROBUSTA-3A · GMSK 9600"]
fig, a = plt.subplots(figsize=(4.43, 2.45))
y = list(range(6))[::-1]
a.barh(y, fr, color=TEAL, height=0.6)
a.barh([y[2]], [26], color="none", edgecolor=ORANGE, lw=1.2, ls="--", height=0.6)
for i, (yi, f, e) in enumerate(zip(y, fr, el)):
    if i == 2:
        a.text(26.8, yi, f"9 at {e}°; 26 with the v3.5 AO-40 decoder", va="center", fontsize=7.2, color=INK)
    else:
        a.text(f + 0.8, yi, f"{f}  ({e}°)", va="center", fontsize=7.5, color=INK)
a.set_yticks(y); a.set_yticklabels(sats, fontsize=7.5)
a.set_xlabel("verified frames (maximum elevation in brackets)"); a.set_xlim(0, 62)
a.grid(axis="y", visible=False)
fig.tight_layout(); fig.savefig("fig_src/appD_cambridge_oct.png"); plt.close(fig)
