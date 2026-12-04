"""Fig 4.3 -- margin-of-safety report template filled with EOSAT-1 rows (ch02/ch04 scripts and NUMBERS H4-H5)."""
from _style import C, analysis, plt, save

w3 = analysis("ch04_factor_chain")["WE4_3"]
cols = ["ID", "Item / failure mode", "Load case", "Applied (limit)", "Factor", "Allowable", "MoS", "Method", "Status"]
rows = [
    ["S-001", "Rail end, bearing yield", "QS 10 g axial", f"{w3['sigma_MPa']:.2f} MPa", "1.65", "435 MPa (typ.)", f"{w3['MoS']['phaseB_test']['MoS_y']:.1f}", "A", "Positive"],
    ["S-002", "Rail end, bearing ultimate", "QS 10 g axial", f"{w3['sigma_MPa']:.2f} MPa", "1.875", "505 MPa (typ.)", f"{w3['MoS']['phaseB_test']['MoS_u']:.1f}", "A", "Positive"],
    ["S-010", "Imager interface, 3-sigma random", "Random 8.19 g rms", "444 N", "see Ch. 7", "bolt capacity", "TBD", "A, T", "Open (Ch. 7)"],
    ["F-001", "Stowed wing panel f1 (SSSS)", "Fixed-base modal", "47.6 Hz", "-", "100 Hz goal", "-0.52", "A, T", "Design action (Ch. 6)"],
]
fig, ax = plt.subplots(figsize=(8.6, 2.0)); ax.axis("off")
tb = ax.table(cellText=rows, colLabels=cols, loc="center", cellLoc="left", colLoc="left")
tb.auto_set_font_size(False); tb.set_fontsize(7); tb.scale(1, 1.5)
for (r_, c_), cell in tb.get_celld().items():
    cell.set_edgecolor("#bbbbbb"); cell.set_linewidth(0.5)
    if r_ == 0:
        cell.set_facecolor("#dfe7f0"); cell.set_text_props(weight="bold")
    if r_ == 4 and c_ == 6:
        cell.set_text_props(color=C[7], weight="bold")
tb.auto_set_column_width(list(range(len(cols))))
save(fig, "fig_s1_04_3_mos_template")
