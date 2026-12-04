"""Fig 8.3 Ground coverage of the 13 commissioning procedures (steps on the bench, with stimulus, orbit only).
Data: analysis/out_v1b/ch08_cpt.json (parsed from sim/configs/eosat1/procedures/commissioning/*.md)."""
import json, numpy as np
import matplotlib.pyplot as plt
from _v1b_style import apply, save, ANALYSIS, INK, BLUE, ORANGE, GREEN, GREY
apply()
d = json.loads((ANALYSIS / "out_v1b" / "ch08_cpt.json").read_text())
ids = [r["id"] for r in d]; G = np.array([r["G"] for r in d]); S = np.array([r["S"] for r in d]); O = np.array([r["O"] for r in d])
fig, ax = plt.subplots(figsize=(7.2, 3.9))
y = np.arange(len(ids))[::-1]
ax.barh(y, G, color=BLUE, label="bench, EGSE as is")
ax.barh(y, S, left=G, color=GREEN, label="needs stimulus (SAS, star/GPS/optical stimulus, TVAC)")
ax.barh(y, O, left=G + S, color=ORANGE, label="orbit only")
ax.set_yticks(y); ax.set_yticklabels(ids, fontsize=7.5); ax.set_xlabel("Procedure steps")
for yi, t in zip(y, G + S + O):
    ax.text(t + 0.15, yi, str(t), va="center", fontsize=7)
ax.legend(frameon=False, fontsize=7.5, loc="lower center", bbox_to_anchor=(0.5, 1.0), ncol=3)
save(fig, "fig_v1_08_3_cpt")
