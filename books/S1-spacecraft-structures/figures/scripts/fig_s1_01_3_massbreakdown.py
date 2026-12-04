"""Fig 1.3 -- dry-mass breakdown with the E-08 split of the structure node and the 0.77 kg unallocated."""
from _style import C, analysis, plt, save

r = analysis("ch01_mass_breakdown")
g = r["dry_groups_kg"]; e = r["E08"]["items"]
fig, (a1, a2) = plt.subplots(1, 2, figsize=(7.6, 3.6), gridspec_kw={"width_ratios": [1.3, 1]})
names = list(g.keys())[::-1]; vals = [g[n] for n in names]
cols = [C[7] if n == "Unallocated" else (C[0] if n.startswith("Structure") else "#8faadc") for n in names]
a1.barh(names, vals, color=cols)
for i, v in enumerate(vals):
    a1.text(v + 0.04, i, f"{v:.2f}", va="center", fontsize=7.5)
a1.set_xlabel("Mass (kg)"); a1.set_title(f"Dry mass {sum(vals):.2f} kg by item", loc="left")
a1.set_xlim(0, 3.8)
lab = {"frame_and_rails": "Frame and rails", "decks_and_brackets": "Decks and brackets",
       "fasteners_inserts_standoffs": "Fasteners, inserts, standoffs", "harness_and_connectors": "Harness and connectors",
       "hinges_hdrm_snubbers": "Hinges, HDRMs, snubbers", "balance_and_misc": "Balance mass, misc."}
n2 = list(e.keys())[::-1]
a2.barh([lab[k] for k in n2], [e[k] for k in n2], color=C[0])
for i, k in enumerate(n2):
    a2.text(e[k] + 0.02, i, f"{e[k]:.2f}", va="center", fontsize=7.5)
a2.set_xlabel("Mass (kg)"); a2.set_title("Structure node split (E-08), 3.20 kg", loc="left"); a2.set_xlim(0, 1.45)
fig.tight_layout()
save(fig, "fig_s1_01_3_massbreakdown")
