#!/usr/bin/env python3
"""Fig 14.3 -- EOSAT-1 structural verification matrix status by method (data: Ch. 14 Table 14.5, encoded below)."""
from _s1_ch1214_style import plt, C, save
from matplotlib.patches import Patch
# status codes: c closed, o open, f open on a finding, n non-compliant; '' method not used
M = {"STR-01": dict(A="c", T="o"), "STR-02": dict(R="o"), "STR-03": dict(A="c", T="o"), "STR-04": dict(I="f"),
     "STR-05": dict(I="o", R="c"), "STR-06": dict(A="c", T="o"), "STR-07": dict(A="c", T="o"), "STR-08": dict(T="o"),
     "STR-09": dict(R="o", I="o"), "STR-10": dict(A="c", T="o"), "STR-11": dict(R="o", T="o"), "STR-12": dict(T="o"),
     "STR-13": dict(R="f"), "STR-14": dict(A="n"), "STR-15": dict(I="o")}
col = {"c": C["a3"], "o": C["light"], "f": C["a2"], "n": "#b71c1c"}
meth = ["A", "T", "I", "R"]
fig, ax = plt.subplots(figsize=(5.4, 5.6))
for i, (req, d) in enumerate(M.items()):
    for j, m in enumerate(meth):
        st = d.get(m, "")
        if st:
            ax.add_patch(plt.Rectangle((j + 0.08, -i - 0.92), 0.84, 0.84, fc=col[st], ec="white"))
ax.set_xlim(0, 4); ax.set_ylim(-len(M), 0)
ax.set_xticks([j + 0.5 for j in range(4)]); ax.set_xticklabels(["Analysis", "Test", "Inspection", "Review"])
ax.xaxis.tick_top(); ax.set_yticks([-i - 0.5 for i in range(len(M))]); ax.set_yticklabels(list(M))
for s in ax.spines.values(): s.set_visible(False)
ax.tick_params(length=0)
ax.legend(handles=[Patch(color=col["c"], label="closed"), Patch(color=col["o"], label="open (planned evidence)"),
                   Patch(color=col["f"], label="open on a design-review finding"), Patch(color=col["n"], label="non-compliant")],
          loc="upper center", bbox_to_anchor=(0.5, -0.01), ncol=2, frameon=False, fontsize=7)
fig.tight_layout(); save(fig, "fig_s1_14_3_vmatrix.png")
