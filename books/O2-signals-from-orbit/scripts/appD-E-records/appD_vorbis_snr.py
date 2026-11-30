"""appD_vorbis_snr: Vorbis signal-to-coding-noise of 9600 Bd discriminator audio by frequency (WS4).
Data: analysis/satnogs_audio/results/vorbis_snr.json; re-plot of make_figures.py:fig_vorbis."""
from _sr1 import *
import numpy as np
d = J("analysis/satnogs_audio/results/vorbis_snr.json")
lab = {"sn_ogg_q10": "Vorbis q1.0 (gr-satnogs encoder, client 1.x)",
       "sn_ogg_q4": "Vorbis q0.4 (libsndfile default, client 2.x)",
       "sn_ogg_q4_2x": "Vorbis q0.4 at the 2.x audio level (gain 1/π)"}
sty = {"sn_ogg_q10": (TEAL, "-"), "sn_ogg_q4": (MAG, "-"), "sn_ogg_q4_2x": (ORANGE, "--")}
fig, ax = plt.subplots(figsize=(W, 3.1))
ax.axvspan(0, 9.6, color=COLORS["band"], lw=0)
for k, v in d.items():
    f = np.array(v["freq"]); y = np.array(v["snr_curve_db"]); m = f <= 16000
    c, ls = sty[k]
    ax.plot(f[m] / 1000, y[m], color=c, ls=ls, lw=1.2, label="%s: %.1f dB overall" % (lab[k], v["snr_db"]))
ax.text(0.25, 1.2, "band carrying the 9600 Bd data", color=GREY, fontsize=7.2)
ax.set_xlabel("audio frequency (kHz)"); ax.set_ylabel("signal / coding noise (dB)")
ax.set_ylim(0, 40); ax.set_xlim(-0.3, 16.3)
fig.tight_layout(rect=(0, 0.2, 1, 1))
fig.legend(*ax.get_legend_handles_labels(), loc="lower left", bbox_to_anchor=(0.1, 0.0), fontsize=7.2, handlelength=2.0)
save(fig, "appD_vorbis_snr")
for k, v in d.items(): print(k, v["snr_db"], v["bands"])
