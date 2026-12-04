#!/usr/bin/env python3
"""Figure 1.2 -- small-satellite failures 2000-2016 (Jacklin 2019, NASA/TM-2018-220034).

Left: Jacklin's summary shares (total failure 24.2 %, partial 11 %, launch 6.1 %).
Right: keyword screen of the 199 entries of Jacklin's Appendix A (analysis/ch01_requirements.py).
"""
import matplotlib.pyplot as plt
import s3a_style as st

st.apply()
d = st.data("ch01_requirements.json")
fig, (a1, a2) = plt.subplots(1, 2, figsize=(8.4, 3.2), gridspec_kw={"width_ratios": [1, 1.25]})
lab = ["fully successful", "total mission\nfailure", "partial\nfailure", "launch vehicle\nfailure"]
val = [100 - 24.2 - 11.0 - 6.1, 24.2, 11.0, 6.1]
a1.barh(lab[::-1], val[::-1], color=[st.C[4], st.C[1], st.C[0], st.C[2]][::-1])
for i, v in enumerate(val[::-1]):
    a1.text(v + 1, i, f"{v:.1f} %", va="center", fontsize=8)
a1.set_xlim(0, 75); a1.set_xlabel("share of small satellites launched 2000–2016 (%)")
a1.set_title("Mission outcomes (Jacklin 2019)", loc="left")
a1.grid(axis="y", visible=False)
n = d["jacklin_entries"]["value"]
cats = [("power system mentioned", d["jacklin_power_keyword"]["value"], st.C[1]),
        ("other stated cause", d["jacklin_other"]["value"], st.C[0]),
        ("no contact / unknown", d["jacklin_no_contact_unknown"]["value"], st.C[6])]
left = 0
for name, v, col in cats:
    a2.barh([0], [v], left=left, color=col)
    a2.text(left + v / 2, 0, f"{v}", ha="center", va="center", color="white", fontsize=9, weight="semibold")
    a2.text(left + v / 2, 0.55, name, ha="center", va="bottom", fontsize=7.6, color=col)
    left += v
a2.set_ylim(-0.6, 1.2); a2.set_yticks([]); a2.set_xlim(0, n)
a2.set_xlabel(f"entries in Jacklin's failure catalogue (n = {n})")
a2.set_title("Keyword screen of the failure catalogue", loc="left")
a2.grid(axis="y", visible=False)
st.save(fig, "fig_s3_01_2_failures")
