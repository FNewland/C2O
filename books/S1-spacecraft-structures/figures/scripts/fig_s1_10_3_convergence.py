"""Fig 10.3 -- mesh convergence of the SSSS plate benchmark (S4 and S8R) against the closed form,
and of the EOSAT-1 first global modes against element count (ch10_fe_benchmarks, ch10_eosat1_fe)."""
from _style import C, analysis, plt, save

b = analysis("ch10_fe_benchmarks")
e = analysis("ch10_eosat1_fe")
fig, (a1, a2) = plt.subplots(1, 2, figsize=(7.2, 3.3))
f0 = b["plate_closed"]["f11"]
for el, c, mk in (("S4", C[0], "o"), ("S8R", C[1], "s")):
    rows = [x for x in b["plate"] if x["element"] == el]
    a1.semilogx([x["n_elem"] for x in rows], [x["f1_Hz"] for x in rows], color=c, marker=mk, lw=1.4, label=el)
a1.axhline(f0, color="#444444", ls="--", lw=0.8, label=f"closed form {f0:.2f} Hz")
a1.set_xlabel("Elements")
a1.set_ylabel("First frequency (Hz)")
a1.set_title("SSSS wing panel benchmark", fontsize=9)
a1.set_ylim(40, 70)
a1.legend(fontsize=7)
a1.grid(True, color="#e5e5e5", lw=0.6)
m = e["mesh"]
ks = sorted(m, key=int)
n = [m[k]["n_shell"] for k in ks]
for key, lab, c in (("f_x1", "first X mode", C[0]), ("f_y1", "first Y mode", C[2]), ("f_z1", "first Z mode", C[3])):
    a2.semilogx(n, [m[k][key] for k in ks], marker="o", color=c, lw=1.4, label=lab)
a2.set_xlabel("Shell elements (S8R)")
a2.set_ylabel("Frequency (Hz)")
a2.set_title("EOSAT-1 model, BC A", fontsize=9)
a2.legend(fontsize=7, loc="center right")
from matplotlib.ticker import FixedLocator, NullLocator
a2.xaxis.set_major_locator(FixedLocator(n))
a2.xaxis.set_minor_locator(NullLocator())
a2.set_xticklabels([str(v) for v in n])
a2.grid(True, color="#e5e5e5", lw=0.6)
fig.tight_layout()
save(fig, "fig_s1_10_3_convergence")
