"""appD_public_overlap: public gr-satellites corpus, satlink-rx best mode vs gr-satellites 3-run union
(WS1 scorecard.json 'public'; re-plot of analysis/ws1_realdata/figures.py:fig_public).
Also prints the LaTeX table proposed in patches.json to replace the figure."""
from _sr1 import *
import numpy as np
from matplotlib.patches import Patch
d = J("analysis/ws1_realdata/scorecard.json")["public"]
NAMES = {"by701": "BY70-1", "trisat": "TRISAT", "ks_1q": "KS-1Q", "us01": "US01", "quetzal1": "Quetzal-1",
         "koyo": "KOYO", "ao73": "AO-73", "suomi_100": "Suomi 100", "innosat_2": "InnoSat-2", "tw_1b": "TW-1B",
         "il01": "IL01", "fmn1": "FMN-1", "cape3": "CAPE-3", "au03": "AU03"}
rows = []
for f, e in d.items():
    if f.startswith("_"):
        continue
    desc = e["desc"].split(" (")[0]
    if not e["ours"]:
        rows.append((NAMES[f], desc, 0, 0, e["grsat"]["union"])); continue
    k = max(e["ours"], key=lambda m: (e["ours"][m]["overlap"]["a"], -len(m)))
    o = e["ours"][k]["overlap"]
    rows.append((NAMES[f], desc, o["a_only"], o["both"], o["b_only"]))
cols = [(TEAL, "satlink-rx only"), (GREEN, "both"), (MAG, "gr-satellites only")]
fig, ax = plt.subplots(figsize=(W, 3.4))
y = np.arange(len(rows))[::-1]
for yi, (n, desc, a, b, c) in zip(y, rows):
    left = 0
    for v, (col, _) in zip((a, b, c), cols):
        if v:
            ax.barh(yi, v, left=left, color=col, height=0.66, edgecolor="white", linewidth=0.6)
            if v > 1:
                ax.text(left + v / 2, yi, str(v), ha="center", va="center", color="white", fontsize=7, fontweight="semibold")
        left += v
    ax.text(left + 0.4, yi, str(a + b + c), va="center", fontsize=7)
ax.set_yticks(y); ax.set_yticklabels([f"{r[0]}: {r[1]}" for r in rows], fontsize=7)
ax.tick_params(axis="y", length=0); ax.grid(axis="y", visible=False)
ax.set_xlim(0, 29); ax.set_xlabel("distinct verified frames")
ax.legend(handles=[Patch(color=c, label=n) for c, n in cols], loc="lower right", handlelength=1.2)
fig.tight_layout()
save(fig, "appD_public_overlap")
# LaTeX table
def esc(s): return s.replace("_", r"\_").replace("&", r"\&")
print(r"\begin{tabularx}{\linewidth}{@{}l>{\raggedright\arraybackslash}Xrrr@{}}")
print(r"\toprule")
print(r"\textbf{recording} & \textbf{modulation, framing} & \textbf{satlink-rx only} & \textbf{both} & \textbf{gr-sat.\ only} \\")
print(r"\midrule")
for n, desc, a, b, c in rows:
    print(f"{esc(n)} & {esc(desc)} & {a} & {b} & {c} \\\\")
print(r"\bottomrule")
print(r"\end{tabularx}")
