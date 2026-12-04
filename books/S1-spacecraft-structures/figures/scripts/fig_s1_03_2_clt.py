"""Fig 3.2 -- effective axial modulus of a [+theta/-theta]s CFRP laminate (CLT, ch03 script)."""
from _style import C, analysis, plt, save

r = analysis("ch03_materials")
t = r["Ex_vs_theta"]["theta"]; e = r["Ex_vs_theta"]["Ex_GPa"]
fig, ax = plt.subplots(figsize=(6.0, 3.6))
ax.plot(t, e, "-o", color=C[0], ms=3, label=r"[$+\theta/-\theta$]$_s$, typical T300-class ply")
ax.axhline(r["CLT"]["Ex_qi_GPa"], color=C[1], ls="--", lw=1, label=f"quasi-isotropic [0/45/-45/90]s: {r['CLT']['Ex_qi_GPa']:.1f} GPa")
ax.axhline(72, color=C[6], ls=":", lw=1, label="Al 7075 (72 GPa)")
ax.axhline(20, color=C[2], ls="-.", lw=1, label="FR-4 assumed (20 GPa, E-06)")
ax.set_xlabel(r"Ply angle $\theta$ (deg)"); ax.set_ylabel(r"$E_x$ (GPa)")
ax.set_xlim(0, 90); ax.set_ylim(0, 145); ax.legend(fontsize=7.5)
ax.grid(True, color="#eeeeee", lw=0.6)
save(fig, "fig_s1_03_2_clt")
