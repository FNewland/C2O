"""Fig 3.3 -- separation in the galvanic ranking of NASA RP-1228 for EOSAT-1 material pairs.
Rank numbers are positions in the RP-1228 list (1 = most active). A286 is not listed there; it is
placed with passive stainless steel [ASSUMPTION]. Hard-anodised aluminium is insulated where the layer
is intact, so the pair is shown for bare metal at holes and scratches."""
import numpy as np
from _style import plt, save

mats = [("Al 7075", 9), ("Al 2024", 8), ("Cadmium plate", 7), ("Stainless (passive)", 32), ("A286 (as passive SS)", 32),
        ("Titanium", 30), ("Graphite / CFRP", 35), ("Gold plate", 36)]
n = len(mats)
M = np.array([[abs(a[1] - b[1]) for b in mats] for a in mats])
fig, ax = plt.subplots(figsize=(6.4, 5.2))
im = ax.imshow(M, cmap="Oranges", vmin=0, vmax=30)
for i in range(n):
    for j in range(n):
        ax.text(j, i, f"{M[i, j]:.0f}" if M[i, j] % 1 == 0 else f"{M[i, j]:.1f}", ha="center", va="center", fontsize=7,
                color="white" if M[i, j] > 18 else "#222222")
ax.set_xticks(range(n)); ax.set_yticks(range(n))
ax.set_xticklabels([m[0] for m in mats], rotation=40, ha="right", fontsize=7.5)
ax.set_yticklabels([f"{m[0]} ({m[1]:g})" for m in mats], fontsize=7.5)
cb = fig.colorbar(im, ax=ax, shrink=0.75); cb.set_label("Separation in ranking (positions)")
for s in ax.spines.values():
    s.set_visible(False)
save(fig, "fig_s1_03_3_galvanic")
