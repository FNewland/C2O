"""Fig 10.3 -- bending angle versus tangent height for the exponential
reference atmosphere (forward model), and the Abel-inversion round trip."""
from figstyle_ch09_12 import apply_style, save, load_json, C, GREY
import matplotlib.pyplot as plt

apply_style()
d = load_json("ch10_abel_limb.json")
p = d["profile"]; rt = d["abel_round_trip"]
fig, (a1, a2) = plt.subplots(1, 2, figsize=(7.2, 3.2))
a1.semilogx(p["alpha_deg"], p["z_km"], color=C[0], lw=1.4)
a1.set_xlabel(r"Bending angle $\alpha$ (deg)"); a1.set_ylabel("Tangent height (km)")
a1.set_ylim(0, 60); a1.set_xlim(1e-3, 3)
a2.plot([r["N_true"] for r in rt], [r["z_km"] for r in rt], color=C[0], lw=1.2, label="true N")
a2.plot([r["N_rec"] for r in rt], [r["z_km"] for r in rt], "o", color=C[1], ms=4, label="Abel inversion")
a2.set_xscale("log"); a2.set_xlabel("Refractivity N"); a2.set_ylabel("Height (km)")
a2.legend(fontsize=7.5)
fig.tight_layout()
save(fig, "fig_P2_10_3_bending")
