#!/usr/bin/env python3
"""Figure 3.2 -- fill factor versus BOL efficiency for the cells of NASA SoA2026 Table 3-1
(computed from the tabulated Voc, Vmp, Jsc, Jmp; analysis/ch03_cell.py). TASC omitted (its row
mixes per-cell and per-area figures)."""
import matplotlib.pyplot as plt
import s3a_style as st

st.apply()
t = [r for r in st.data("ch03_cell.json")["_soa"] if r["cell"] != "TASC"]
fig, ax = plt.subplots(figsize=(7.2, 3.6))
cols = {"AZUR": st.C[0], "Rocket Lab": st.C[1], "Spectrolab": st.C[2]}
for mk, col in cols.items():
    rr = [r for r in t if r["maker"] == mk]
    ax.scatter([r["eta"] for r in rr], [r["FF"] for r in rr], color=col, s=26, label=mk, zorder=3)
for r in t:
    off = (4, 3) if r["cell"] != "3G30-Adv" else (5, -10)
    ax.annotate(r["cell"], (r["eta"], r["FF"]), textcoords="offset points", xytext=off, fontsize=6.8,
                color=st.INK if r["cell"] != "3G30-Adv" else st.C[3], weight="bold" if r["cell"] == "3G30-Adv" else None)
ax.set_xlabel("BOL efficiency, AM0, 28 °C (%)"); ax.set_ylabel("fill factor"); ax.set_xlim(15, 34); ax.set_ylim(0.78, 0.88)
ax.legend(loc="lower right")
st.save(fig, "fig_s3_03_2_cells")
