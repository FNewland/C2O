"""Fig 10.1 -- the open FE route used in Chapter 10 (schematic)."""
import matplotlib.patches as mp
from _style import C, plt, save

steps = [("Model definition\n(Python: geometry,\nmasses E-10, BCs)", C[0]),
         ("Gmsh 4.15\ngeometry + structured\nquad mesh (S8R, B32)", C[0]),
         ("Deck writer\nCalculiX .inp:\nshells, beams, masses,\nspiders, springs", C[0]),
         ("ccx\n*FREQUENCY\n*STATIC (unit g)\nenforced rigid motion", C[1]),
         (".dat / .frd\nfrequencies, Γ, m_eff,\nreactions, stresses,\nmode shapes", C[1]),
         ("Python post-processing\nchecks, random response,\nmargins, figures\n(cached JSON/NPZ)", C[2])]
fig, ax = plt.subplots(figsize=(7.4, 2.4))
w, h, gap = 1.9, 1.35, 0.35
for i, (txt, c) in enumerate(steps):
    x = i * (w + gap)
    ax.add_patch(mp.FancyBboxPatch((x, 0), w, h, boxstyle="round,pad=0.05", fc="white", ec=c, lw=1.4))
    ax.text(x + w / 2, h / 2, txt, ha="center", va="center", fontsize=6.6)
    if i < len(steps) - 1:
        ax.annotate("", xy=(x + w + gap - 0.03, h / 2), xytext=(x + w + 0.05, h / 2),
                    arrowprops=dict(arrowstyle="-|>", color="#444444", lw=1.0))
ax.text(0, -0.35, "analysis/ch10_fe_common.py, ch10_fe_benchmarks.py, ch10_eosat1_fe.py", fontsize=6.5, color="#555555")
ax.set_xlim(-0.1, len(steps) * (w + gap))
ax.set_ylim(-0.5, h + 0.15)
ax.axis("off")
save(fig, "fig_s1_10_1_toolchain")
