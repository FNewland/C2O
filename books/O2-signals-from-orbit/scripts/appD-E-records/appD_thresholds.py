"""appD_thresholds: WS1 threshold sweeps on identical degraded files (scorecard.json 'sweeps').
Re-plot of analysis/ws1_realdata/figures.py:fig_thresholds; split into a 2x2 grid with the
50 % points listed in the fourth cell, so every label prints at >= 7 pt."""
from _sr1 import *
from matplotlib.lines import Line2D
d = J("analysis/ws1_realdata/scorecard.json")["sweeps"]
fig, axs = plt.subplots(2, 2, figsize=(W, 3.4))
order = [("by701", "BY70-1", "esn0_db", axs[0, 0]), ("trisat", "TRISAT", "r_db", axs[0, 1]),
         ("koyo", "KOYO", "r_db", axs[1, 0])]
rowsT = []
for rec, nm, axk, ax in order:
    r = d[rec]
    for key, col, mk, ls in [("ours", TEAL, "o", "-"), ("grsat", MAG, "o", "-")]:
        pts = sorted(r[axk]["curve_" + key])
        ax.plot([p[0] for p in pts], [100 * p[1] for p in pts], ls=ls, marker=mk, color=col, lw=1.1, ms=3.2)
        t = r[axk]["thr50_" + key]
        ax.axvline(t, color=col, lw=0.7, ls=":")
    t = d.get(rec + "_grtuned")
    tt = None
    if t and axk in t:
        pts = sorted(t[axk]["curve_grsat"])
        ax.plot([p[0] for p in pts], [100 * p[1] for p in pts], ls="--", marker="s", color=ORANGE, lw=1.0, ms=3.0,
                mfc="white")
        tt = t[axk]["thr50_grsat"]; ax.axvline(tt, color=ORANGE, lw=0.7, ls="--")
    ax.axhline(50, color=GREY, lw=0.5)
    ax.set_ylim(-4, 105); ax.set_yticks([0, 50, 100])
    ax.set_title(f"{nm} ({r['n_truth']} frames, {r['n_files']} files)", fontsize=7.5, loc="left", fontweight="semibold")
    ax.set_xlabel("measured $E_s/N_0$ (dB)" if axk == "esn0_db" else "added-noise audio SNR (dB)", fontsize=7.5)
    rowsT.append((nm, r[axk]["thr50_ours"], r[axk]["thr50_grsat"], tt))
for ax in (axs[0, 0], axs[1, 0]):
    ax.set_ylabel("frames recovered (%)", fontsize=7.5)
axs[1, 0].set_xlim(-17, 31)
L = axs[1, 1]; L.axis("off")
h = [Line2D([], [], color=TEAL, marker="o", ms=3.2, lw=1.1, label="satlink-rx"),
     Line2D([], [], color=MAG, marker="o", ms=3.2, lw=1.1, label="gr-satellites, test.sh options"),
     Line2D([], [], color=ORANGE, marker="s", mfc="white", ms=3.0, lw=1.0, ls="--", label="gr-satellites tuned to the file")]
L.legend(handles=h, loc="upper left", bbox_to_anchor=(-0.08, 1.12), handlelength=2.2, fontsize=7.2)
txt = "50 % points (dB)        rx    gr    gr tuned\n"
y0 = 0.40
L.text(-0.02, y0, "labels at the 50 % point (dB)", fontsize=7.2, fontweight="semibold", transform=L.transAxes)
for j, hd in enumerate(["satlink", "gr", "tuned"]):
    L.text(0.42 + 0.21 * j, y0 - 0.115, hd, fontsize=7.2, ha="center", transform=L.transAxes, fontweight="semibold")
for i, (nm, a, b, c) in enumerate(rowsT):
    yy = y0 - 0.115 * (i + 2)
    L.text(-0.02, yy, nm, fontsize=7.2, transform=L.transAxes)
    for j, v in enumerate((a, b, c)):
        L.text(0.42 + 0.21 * j, yy, "—" if v is None else f"{v:+.2f}".replace("-", "\u2212"), fontsize=7.2, ha="center", transform=L.transAxes)
L.text(-0.02, y0 - 0.115 * 5 - 0.02, "BY70-1 tuned, by logistic fit: %+.2f" % d["by701_grtuned"]["esn0_db"]["fit50_grsat"],
       fontsize=7, color=GREY, transform=L.transAxes)
fig.tight_layout(h_pad=0.6, w_pad=0.8)
save(fig, "appD_thresholds")
