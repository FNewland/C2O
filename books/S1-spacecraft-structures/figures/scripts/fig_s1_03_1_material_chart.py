"""Fig 3.1 -- specific stiffness vs specific strength of candidate materials (typical values, ch03 script)."""
from _style import C, analysis, plt, save

r = analysis("ch03_materials")
idx = dict(r["indices"])
qi = r["CLT"]["Ex_qi_GPa"] * 1e3 / 1600   # MJ/kg for quasi-isotropic CFRP
idx["CFRP quasi-isotropic"] = {"E_rho_MJkg": qi, "s_rho_kNm_kg": 600e3 / 1600}   # [ASSUMPTION] 600 MPa laminate strength
fig, ax = plt.subplots(figsize=(6.4, 4.2))
for i, (k, v) in enumerate(idx.items()):
    col = C[0] if k.startswith("Al") else (C[1] if k in ("Ti-6Al-4V", "A286", "SS 304") else C[2])
    ax.scatter(v["s_rho_kNm_kg"], v["E_rho_MJkg"], s=40, color=col, zorder=3)
    dx, dy = {"Al 6082-T6": (-30, -14), "Al 6061-T6": (-40, 12), "Al 7075-T6": (0, -14), "Al 7075-T7351": (-5, 10),
              "A286": (8, -16), "Ti-6Al-4V": (6, 6), "Al 5052-H32": (-45, -16)}.get(k, (4, 3))
    ax.annotate(k, (v["s_rho_kNm_kg"], v["E_rho_MJkg"]), xytext=(dx, dy), textcoords="offset points", fontsize=7.5)
ax.set_xlabel(r"Specific strength $\sigma_y/\rho$ (kN m/kg)  [ultimate for FR-4 and CFRP]")
ax.set_ylabel(r"Specific stiffness $E/\rho$ (MJ/kg)")
ax.set_xlim(0, 420); ax.set_ylim(0, 40)
ax.grid(True, color="#eeeeee", lw=0.6)
save(fig, "fig_s1_03_1_material_chart")
