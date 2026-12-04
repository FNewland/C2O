#!/usr/bin/env python3
"""Figure 2.1 -- AM0 spectrum (Willson 1985 composite, tabulated in Anspaugh 1996 Table 3-1),
scaled to 1361 W/m2, with the absorption edges of the InGaP / GaAs / Ge junctions.
Data: analysis/ch03_cell.py output (_am0)."""
import matplotlib.pyplot as plt
import s3a_style as st

st.apply()
d = st.data("ch03_cell.json")["_am0"]
fig, ax = plt.subplots(figsize=(7.6, 3.6))
lam = [l * 1000 for l in d["lambda_um"]]
ax.plot(lam, d["E_W_m2_um"], color=st.C[0], lw=1.6, drawstyle="steps-mid")
e = d["edges_nm"]
spans = [(250, e["InGaP"], "InGaP top\n(1.86 eV)", st.C[1]), (e["InGaP"], e["GaAs"], "GaAs middle\n(1.42 eV)", st.C[2]),
         (e["GaAs"], e["Ge"], "Ge bottom\n(0.67 eV)", st.C[4])]
for lo, hi, lab, col in spans:
    ax.axvspan(lo, hi, color=col, alpha=0.10, lw=0)
    ax.axvline(hi, color=col, lw=1.0, ls="--")
    ax.text((lo + hi) / 2, 2420, lab, ha="center", va="top", fontsize=8, color=col)
ax.set_xlim(200, 2500); ax.set_ylim(0, 2450)
ax.set_xlabel("wavelength (nm)"); ax.set_ylabel("spectral irradiance (W m$^{-2}$ µm$^{-1}$)")
ax.text(2480, 1250, "AM0, scaled to 1361 W/m²\n(Willson 1985 composite via\nAnspaugh 1996, Table 3-1)", ha="right", fontsize=7.8, color=st.C[6])
st.save(fig, "fig_s3_02_1_am0")
