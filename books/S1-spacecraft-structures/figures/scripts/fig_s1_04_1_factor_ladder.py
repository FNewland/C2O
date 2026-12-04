"""Fig 4.1 -- ECSS-E-ST-32-10 factor ladder for the imager axial limit load (ch01/ch04 scripts)."""
from _style import C, analysis, plt, save

LL = analysis("ch01_mass_breakdown")["WE1_1"]["F_axial_limit_N"]
ch = analysis("ch04_factor_chain")["chain"]
steps = [("Limit load\nLL", LL, "#8faadc"),
         ("Test level\nKQ x LL", 1.25 * LL, C[2]),
         ("DLL =\nKQ KP KM LL", ch["phaseB_test"]["DLL_factor"] * LL, C[0]),
         ("DYL =\nFOSY KLD DLL", ch["phaseB_test"]["yield"] * LL, C[1]),
         ("DUL =\nFOSU KLD DLL", ch["phaseB_test"]["ult"] * LL, C[7]),
         ("DUL,\nanalysis-only", ch["phaseB_analysis_only"]["ult"] * LL, C[6])]
fig, ax = plt.subplots(figsize=(7.4, 3.8))
for i, (n, v, col) in enumerate(steps):
    ax.bar(i, v, color=col, width=0.62)
    ax.text(i, v + 4, f"{v:.1f} N\n(x{v / LL:.3f})", ha="center", fontsize=7.5)
ax.set_xticks(range(len(steps))); ax.set_xticklabels([s[0] for s in steps], fontsize=7.5, rotation=0)
ax.set_ylabel("Force on the imager interface (N)"); ax.set_ylim(0, 380)
ax.set_title("Imager, 10 g axial: KQ 1.25, KP 1.0, KM 1.2, FOSY 1.1, FOSU 1.25, KLD 1.0", loc="left", fontsize=8.5)
save(fig, "fig_s1_04_1_factor_ladder")
