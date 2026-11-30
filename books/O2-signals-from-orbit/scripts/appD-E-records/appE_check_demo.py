"""appE_check_demo: the dataset checker's reports on the two demo sets (Walkthrough E.3).
The checker JSON (scripts/appD-E/checker_*.json) and the generator are not in the working tree, so the values are
DIGITISED from the rev 4 master PNG (appE_check_demo_digitised.json, resolution ~7 Hz and ~0.09 dB) and redrawn in the
series style. Re-plot from the JSON when it is available."""
from _sr1 import *
import numpy as np
D = json.load(open(os.path.join(OUT, "appE_check_demo_digitised.json")))
fig, (a, b, c) = plt.subplots(1, 3, figsize=(W, 2.45), gridspec_kw=dict(width_ratios=[1.15, 0.9, 1.1]))
for i, tr in enumerate(D["A"]):
    t, f = zip(*tr); a.plot(t, f, color=TEAL, lw=1.1, label="set A" if i == 0 else None)
t, f = zip(*D["B"])
for k in range(3):
    a.plot(t, f, color=ORANGE, lw=1.1, ls="--", label="set B (3 files)" if k == 0 else None)
a.set_xlabel("time in file (s)", fontsize=7.5); a.set_ylabel("carrier track (Hz)", fontsize=7.5)
a.set_ylim(-2500, 450); a.set_xticks([2, 4, 6, 8]); a.legend(loc="lower left", fontsize=7, handlelength=1.6, borderaxespad=0.1)
a.set_title("Doppler per file", fontsize=7.5, loc="left")
x = np.arange(3); w = 0.38
b.bar(x - w / 2, D["noise_corr"]["A"], w, color=TEAL, label="A")
b.bar(x + w / 2, D["noise_corr"]["B"], w, color=ORANGE, hatch="////", edgecolor="white", lw=0, label="B")
b.set_xticks(x); b.set_xticklabels(["1–2", "1–3", "2–3"], fontsize=7.2); b.set_xlabel("file pair", fontsize=7.5)
b.set_ylabel("noise correlation", fontsize=7.5); b.set_ylim(0, 1.12); b.grid(axis="x", visible=False)
b.set_title("shared noise?", fontsize=7.5, loc="left")
b.legend(loc="upper center", ncol=2, fontsize=7, handlelength=1.0, columnspacing=0.8, borderaxespad=0.0)
c.plot([5, 20], [5, 20], "--", color=GREY, lw=0.8)
pa = np.array(D["esn0"]["A"]); pb = np.array(D["esn0"]["B"]); pf = np.array(D["esn0"]["first_run"])
c.plot(pa[:, 0], pa[:, 1], "o", color=TEAL, ms=4, label="set A")
c.plot(pb[:, 0], pb[:, 1], "s", color=ORANGE, ms=2.6, label="set B")
c.plot(pf[:, 0], pf[:, 1], "x", color=MAG, ms=4.5, mew=1.1, label="first run")
c.set_xlabel("label as $E_s/N_0$ (dB)", fontsize=7.5); c.set_ylabel("measured $E_s/N_0$ (dB)", fontsize=7.5)
c.set_xlim(4, 21); c.set_ylim(3, 39); c.set_title("label vs measured", fontsize=7.5, loc="left")
c.legend(loc="center right", bbox_to_anchor=(1.02, 0.6), fontsize=7, handletextpad=0.2, borderaxespad=0.1)
for ax in (a, b, c): ax.tick_params(labelsize=7)
fig.tight_layout(w_pad=0.4)
save(fig, "appE_check_demo")
