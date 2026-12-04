"""Fig 4.2 -- yield and ultimate multipliers on limit load across ECSS, GEVS, NASA-STD-5001B and D1 (ch04 script)."""
import numpy as np
from _style import C, analysis, plt, save

r = analysis("ch04_factor_chain"); ch = r["chain"]
cases = [("ECSS\nPhase B\n(KM 1.2, test)", ch["phaseB_test"]["yield"], ch["phaseB_test"]["ult"]),
         ("ECSS\ncorrelated\n(KM 1.0, test)", ch["correlated_test"]["yield"], ch["correlated_test"]["ult"]),
         ("ECSS\nanalysis-only\n(KM 1.2)", ch["phaseB_analysis_only"]["yield"], ch["phaseB_analysis_only"]["ult"]),
         ("GEVS\nprotoflight", 1.25, 1.4), ("GEVS\nanalysis-only", 2.0, 2.6),
         ("NASA-STD-\n5001B\nprotoflight", 1.25, 1.4), ("D1 teaching\nvalues", 1.25, 1.5)]
x = np.arange(len(cases))
fig, ax = plt.subplots(figsize=(7.4, 3.8))
ax.bar(x - 0.18, [c[1] for c in cases], 0.36, color=C[0], label="Yield multiplier")
ax.bar(x + 0.18, [c[2] for c in cases], 0.36, color=C[1], label="Ultimate multiplier")
for i, c in enumerate(cases):
    ax.text(i - 0.18, c[1] + 0.04, f"{c[1]:.4g}", ha="center", fontsize=6.8)
    ax.text(i + 0.18, c[2] + 0.04, f"{c[2]:.4g}", ha="center", fontsize=6.8)
ax.set_xticks(x); ax.set_xticklabels([c[0] for c in cases], fontsize=7)
ax.set_ylabel("Multiplier on limit load"); ax.set_ylim(0, 3.3); ax.legend(fontsize=7.5, loc="upper left")
save(fig, "fig_s1_04_2_factor_compare")
