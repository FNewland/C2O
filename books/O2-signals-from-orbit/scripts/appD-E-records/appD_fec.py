"""appD_fec: five decoders, code alone, against the PPV normal approximation for the same (n, k).
Data: analysis/ws3/out/fec.json (fine-sweep points + logistic fit). AO-40 is drawn against its code's
(n, k) = (5135, 2048), as the book's earlier appD_fec.py did (fec.json uses n = 5200, counting the sync vector)."""
import sys, math
from _sr1 import *
import numpy as np
sys.path.insert(0, REPO)
from analysis.ws3 import theory as T
apply_style(); plt.rcParams["axes.axisbelow"] = True
d = J("analysis/ws3/out/fec.json")
names = {"conv": "convolutional K = 7", "rs+conv": "test frame RS + conv.", "ccsds": "CCSDS RS + conv.",
         "ar4ja": "AR4JA LDPC", "ao40": "AO-40 FEC"}
cols = [TEAL, MAG, GREEN, ORANGE, PURPLE]
mks = ["o", "s", "^", "D", "v"]
fig, ax = plt.subplots(figsize=(W, 3.4))
gaps = {}
for i, (name, r) in enumerate(d.items()):
    n, k = r["n"], r["k"]
    if name == "ao40":
        n = 5135
    ppv = T.ppv_esn0(n, k)
    mu, s = r["fit"]["thr50"], r["fit"]["slope_db"]
    gaps[name] = mu - ppv
    fr = r["fine"]
    x = np.array([q["esn0_db"] for q in fr]); p = 1 - np.array([q["k"] / q["n"] for q in fr])
    xx = np.linspace(x.min() - 0.4, x.max() + 0.4, 100)
    ax.plot(xx, 1 - 1 / (1 + np.exp(-(xx - mu) / s)), color=cols[i], lw=1.1, 
            label="%s (%d, %d): +%.2f dB" % (names[name], n, k, gaps[name]))
    o = np.argsort(x)
    ax.plot(x[o], p[o], mks[i], color=cols[i], ms=3.2, mec="white", mew=0.4)
    ee = np.linspace(ppv - 1.5, ppv + 1.5, 80)
    fer = [float(T.qfunc((n * T.biawgn_cv(e)[0] - k + 0.5 * math.log2(n)) / math.sqrt(n * T.biawgn_cv(e)[1]))) for e in ee]
    ax.plot(ee, fer, ":", color=cols[i], lw=1.0)
ax.plot([], [], ":", color=GREY, lw=1.0, label="dotted: PPV limit for the same (n, k)")
ax.axhline(0.5, color=GREY, lw=0.5, ls=":")
ax.set_xlim(-9.6, 0.2); ax.set_ylim(-0.03, 1.05)
ax.set_xlabel("$E_s/N_0$ (dB per coded BPSK symbol)"); ax.set_ylabel("frame error rate")
fig.tight_layout(rect=(0, 0.33, 1, 1))
from matplotlib.lines import Line2D
h, l = ax.get_legend_handles_labels()
h = [Line2D([], [], color=hh.get_color(), lw=1.1, marker=mks[i], ms=3.2, mec="white", mew=0.4) for i, hh in enumerate(h[:5])] + h[5:]
lg = fig.legend(h, l, loc="lower left", bbox_to_anchor=(0.1, 0.0), fontsize=7.2, handlelength=2.0, ncol=1,
                title="code alone (n, k): gap to the PPV limit at 50 % FER", title_fontsize=7.2)
lg._legend_box.align = "left"
save(fig, "appD_fec")
print({k: round(v, 3) for k, v in gaps.items()})
