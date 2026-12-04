#!/usr/bin/env python3
"""Figure 4.3: the exchange map SpaceCDF <-> Capella <-> SysML v2 <-> ReqIF <-> ECSS-E-TM-10-25
<-> simulator configuration, with the number of the 12 requirement fields each route keeps
(analysis/ch04_exchange_audit.py)."""
import pathlib, sys, io, contextlib
VOL = pathlib.Path(__file__).resolve().parents[2]
ROOT = VOL.parents[1]
sys.path.insert(0, str(ROOT / "tools/c2o_core/src")); sys.path.insert(0, str(VOL / "analysis"))
from c2o_core.plotting import apply_style, COLORS
with contextlib.redirect_stdout(io.StringIO()):
    import ch04_exchange_audit as ea
import matplotlib.pyplot as plt
apply_style()
S = ea.summary
k = {f.split(" (")[0]: v for f, v in S.items()}
fig, ax = plt.subplots(figsize=(10, 5.6)); ax.axis("off"); ax.set_xlim(0, 10); ax.set_ylim(0, 6)
def node(x, y, t, c):
    ax.text(x, y, t, ha="center", va="center", fontsize=8.5, color="white", weight="bold",
            bbox=dict(boxstyle="round,pad=0.5", fc=c, ec=c))
node(5, 3.2, "SpaceCDF study\n(D1, Phase 0-B)", COLORS["accent"])
node(1.3, 5.2, "Eclipse Capella\n(Arcadia model)", COLORS["accent_6"])
node(8.7, 5.2, "SysML v2 pilot\n(textual model)", COLORS["accent_3"])
node(1.3, 1.2, "ReqIF 1.2\n(requirements tools)", COLORS["accent_2"])
node(8.7, 1.2, "ECSS-E-TM-10-25\n(CDF data model)", COLORS["accent_4"])
node(5, 0.45, "D2 requirement YAML  ->  sim/configs/eosat1 traces\n(Chapter 2, worked example 2C)", COLORS["grey"])
def link(a, b, txt, both=True):
    ax.annotate("", b, a, arrowprops=dict(arrowstyle="<|-|>" if both else "-|>", color=COLORS["ink"], lw=1.1))
    ax.text((a[0] + b[0]) / 2, (a[1] + b[1]) / 2 + 0.18, txt, ha="center", fontsize=7.6,
            bbox=dict(boxstyle="round,pad=0.2", fc="white", ec="none"))
link((4.1, 3.6), (2.2, 4.8), f"{k['Capella'][0]}/12 fields\nexport + import")
link((5.9, 3.6), (7.8, 4.8), f"{k['SysML v2 text'][0]}/12 fields\nexport only", both=False)
link((4.1, 2.8), (2.2, 1.6), f"{k['ReqIF 1.2'][0]}/12 fields\n({k['ReqIF 1.2'][1]} typed)")
link((5.9, 2.8), (7.8, 1.6), f"{k['ECSS-E-TM-10-25'][0]}/12 fields\nexport only", both=False)
link((5, 2.75), (5, 0.85), "requirement export,\nconfig-key traces")
fig.savefig(VOL / "figures/out/fig_d2_04_3_exchange.png", dpi=200, bbox_inches="tight")
print("wrote fig_d2_04_3_exchange.png")
