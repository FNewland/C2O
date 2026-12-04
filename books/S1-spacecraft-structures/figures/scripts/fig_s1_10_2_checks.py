"""Fig 10.2 -- model-check dashboard for the EOSAT-1 FE model (ch10_eosat1_fe)."""
from _style import analysis, plt, save

r = analysis("ch10_eosat1_fe")
rows = r["check_table"]
fig, ax = plt.subplots(figsize=(9.6, 0.42 * len(rows) + 0.6))
ax.axis("off")
cols = ["Check (ECSS-E-ST-32-03 cl. 5)", "Criterion", "Result", "Status"]
def status(x):
    return "PASS" if x["pass"] else ("EXPLAINED" if x.get("explained") else "FAIL")


tab = ax.table(cellText=[[x["check"], x["criterion"], x["result"], status(x)] for x in rows],
               colLabels=cols, loc="center", cellLoc="left", colWidths=[0.31, 0.24, 0.33, 0.12])
tab.auto_set_font_size(False)
tab.set_fontsize(7)
tab.scale(1, 1.35)
for (i, j), c in tab.get_celld().items():
    c.set_edgecolor("#cccccc")
    if i == 0:
        c.set_facecolor("#e8eef5"); c.set_text_props(weight="bold")
    elif j == 3:
        st = status(rows[i - 1])
        c.set_facecolor({"PASS": "#e3f1e3", "EXPLAINED": "#fbeed5", "FAIL": "#f6dddd"}[st])
save(fig, "fig_s1_10_2_checks")
