#!/usr/bin/env python3
"""Figure 4.4 -- remaining factors of Pmax, Voc and Isc of GaAs/Ge cells versus 1 MeV electron
fluence, redrawn from the least-square fits of Anspaugh (1996) Tables 6-1 (ASEC) and 6-2
(Spectrolab); EOSAT-1 3-year trapped fluence and the fluence implied by the config's 2.75 %/yr."""
import matplotlib.pyplot as plt
import s3a_style as st

st.apply()
d = st.data("ch04_array_fluence.json")
c = d["_rf_curves"]
fig, ax = plt.subplots(figsize=(7.4, 3.8))
for k, col in (("Pmax", st.C[0]), ("Voc", st.C[1]), ("Isc", st.C[2])):
    ax.semilogx(c["phi"], c[f"ASEC_{k}"], color=col, label=f"{k}, ASEC (Table 6-1)")
    ax.semilogx(c["phi"], c[f"Spectrolab_{k}"], color=col, ls="--", lw=1.2, label=f"{k}, Spectrolab (Table 6-2)")
phi = d["phi3yr_WING_e_max_pmax"]["value"]; phii = d["phi_implied_by_config_ASEC"]["value"]
ax.axvline(1e13, color=st.C[6], lw=0.8, ls=":")
ax.annotate(f"EOSAT-1 wing, 3 yr trapped:\n{phi:.1e} e/cm² (below the fit range;\nfloor at 1e13 used)", (1e13, 0.985),
            xytext=(1.6e13, 0.70), fontsize=7.6, arrowprops=dict(arrowstyle="->", color=st.C[6]), color=st.C[6])
ax.axhline(0.9175, color=st.C[3], lw=1.0); ax.text(1.1e13, 0.9235, "config 3-yr factor 0.9175", fontsize=7.6, color=st.C[3])
ax.plot([phii], [0.9175], "o", color=st.C[3]); ax.text(phii * 1.2, 0.935, f"{phii:.1e}", fontsize=7.6, color=st.C[3])
ax.set_xlim(1e13, 1e16); ax.set_ylim(0.38, 1.02)
ax.set_xlabel("1 MeV electron fluence (e/cm²)"); ax.set_ylabel("remaining factor")
ax.legend(loc="lower left", fontsize=7.2, ncol=2)
st.save(fig, "fig_s3_04_4_remaining")
