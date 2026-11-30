"""appD_satnogs_ladder: the IQ-to-audio ladder (WS4), legal AX.25 frames per arm on the same inputs.
Data: analysis/satnogs_audio/results/iqva_tmicrosat2.json and iqva_canvas.json ('arms'[*]['legal']);
re-plot of analysis/satnogs_audio/make_figures.py:fig_ladder as one horizontal-bar panel with the CANVAS
counts in a second column (all 0), so the arm names can be read horizontally."""
from _sr1 import *
import numpy as np
from matplotlib.patches import Patch
arms = ["iq_rx", "iq_disc8k", "sn_chan", "sn_audio", "sn_ogg_q10", "sn_ogg_q4", "sn_ogg_q4_2x", "sn_station"]
lab = ["satlink-rx IQ receiver", "IQ discriminator, 8 kHz low-pass", "SatNOGS channel filter", "48 kHz audio",
       "+ Vorbis q1.0", "+ Vorbis q0.4", "+ Vorbis q0.4, 2.x level", "SatNOGS decoder"]
T = J("analysis/satnogs_audio/results/iqva_tmicrosat2.json")["arms"]
C = J("analysis/satnogs_audio/results/iqva_canvas.json")["arms"]
vt = [T.get(a, {}).get("legal", 0) for a in arms]; vc = [C.get(a, {}).get("legal", 0) for a in arms]
cols = [TEAL] * 2 + [MAG] * 5 + [GREEN]
fig, ax = plt.subplots(figsize=(W, 2.7))
y = np.arange(len(arms))
ax.barh(y, vt, color=cols, height=0.62)
for yi, v, c in zip(y, vt, vc):
    ax.text(v + 0.3, yi, str(v), va="center", fontsize=7.5)
    ax.text(27.5, yi, str(c), va="center", ha="center", fontsize=7.5, color=GREY)
ax.text(10.5, -0.95, "T-MicroSat-2, 4 Aug 2026 (301 s)", ha="center", fontsize=7.5, fontweight="semibold")
ax.text(27.5, -0.95, "CANVAS\n(226 s)", ha="center", fontsize=7.5, fontweight="semibold", linespacing=1.1)
ax.axvline(25, color=LIGHT, lw=0.6)
ax.set_yticks(y); ax.set_yticklabels(lab, fontsize=7.5); ax.tick_params(axis="y", length=0)
ax.set_ylim(len(arms) - 0.5, -1.6); ax.set_xlim(0, 30); ax.set_xticks([0, 5, 10, 15, 20])
ax.set_xlabel("unique FCS-valid frames, legal AX.25"); ax.grid(axis="y", visible=False)
ax.spines["left"].set_visible(False)
ax.legend(handles=[Patch(color=TEAL, label="IQ"), Patch(color=MAG, label="SatNOGS audio chain"),
                   Patch(color=GREEN, label="station decoder")], loc="lower right", bbox_to_anchor=(0.82, 0.02),
          fontsize=7.2, handlelength=1.1)
fig.tight_layout()
save(fig, "appD_satnogs_ladder")
print(dict(zip(arms, vt)), dict(zip(arms, vc)))
