#!/usr/bin/env python3
"""S1 Appendix A -- material data table, assembled from the values the chapters use.

Reads (without executing) the MAT dictionaries of ch03_materials.py and ch05_common.py and the CFRP
ply constants of ch03_materials.py with the ast module, so that Appendix A and the chapters cannot
disagree.  Writes analysis/out/chApp_A_table.md and chApp_A.json.  All values are TYPICAL room-
temperature values used for teaching [ASSUMPTION, as in Ch. 3]; they are not design allowables.
"""
from __future__ import annotations
import ast, json
from pathlib import Path

HERE = Path(__file__).resolve().parent; OUT = HERE / "out"


def find_assign(path, name):
    tree = ast.parse(path.read_text())
    for node in ast.walk(tree):
        if isinstance(node, ast.Assign) and any(isinstance(t, ast.Name) and t.id == name for t in node.targets):
            return node.value
    raise KeyError(name)


def lit(node):
    """literal_eval that also accepts dict(...) calls with literal keyword values."""
    if isinstance(node, ast.Call) and getattr(node.func, "id", "") == "dict":
        return {kw.arg: lit(kw.value) for kw in node.keywords}
    if isinstance(node, ast.Dict):
        return {lit(k): lit(v) for k, v in zip(node.keys, node.values)}
    return ast.literal_eval(node)


m3 = lit(find_assign(HERE / "ch03_materials.py", "MAT"))
m5 = lit(find_assign(HERE / "ch05_common.py", "MAT"))
cfrp = lit(find_assign(HERE / "ch03_materials.py", "CFRP"))
rho_cfrp = lit(find_assign(HERE / "ch03_materials.py", "rho_cfrp"))
nu = {"Al 7075-T7351": 0.33, "Al 7075-T6": 0.33, "Al 6061-T6": 0.33, "Al 6082-T6": 0.33, "Al 5052-H32": 0.33,
      "Ti-6Al-4V": 0.34, "A286": 0.30, "SS 304": 0.29, "FR-4": 0.13}      # ASSUMPTION: typical; Al and A286, FR-4 as Ch. 5 / E-06
rows = []
for k, (rho, E, sy, su, a, kk) in m3.items():
    rows.append({"material": k, "rho": rho, "E_GPa": E, "nu": nu.get(k), "sy": sy, "su": su, "alpha": a, "k": kk,
                 "E_rho": E * 1e3 / rho, "used_in": ""})
used = {"Al 7075-T7351": "frame and rails (E-09)", "Al 6061-T6": "decks, brackets, imager mount (E-09, E-13)",
        "A286": "fasteners M2.5/M3 (E-09)", "Ti-6Al-4V": "tank shell (Ch. 12)", "FR-4": "wing and body-panel substrates (E-06)",
        "Al 7075-T6": "rejected for rails (SCC, Ch. 3)", "Al 6082-T6": "CDS-listed alternative", "Al 5052-H32": "honeycomb foil alloy",
        "SS 304": "inserts (helical coil, E-09)"}
for r in rows:
    r["used_in"] = used.get(r["material"], "")
hc = m5["HC-5052-3.2-50"]
md = ["| Material | ρ (kg/m³) | E (GPa) | ν | σ_y (MPa) | σ_u (MPa) | α (10⁻⁶/K) | k (W/m/K) | E/ρ (MJ/kg) | EOSAT-1 use |",
      "|---|---|---|---|---|---|---|---|---|---|"]
for r in rows:
    sy = "—" if r["sy"] is None else f"{r['sy']:.0f}"
    md.append(f"| {r['material']} | {r['rho']:.0f} | {r['E_GPa']:.1f} | {r['nu']:.2f} | {sy} | {r['su']:.0f} | {r['alpha']:.1f} | "
              f"{r['k']:.1f} | {r['E_rho']:.1f} | {r['used_in']} |")
md.append("")
md.append("| Material | Property | Value | Used in |")
md.append("|---|---|---|---|")
E1, E2, G12, n12 = cfrp
md.append(f"| CFRP unidirectional ply (T300-class/epoxy, V_f ≈ 0.6) | E₁ / E₂ / G₁₂ / ν₁₂ / ρ | {E1/1e9:.0f} GPa / {E2/1e9:.0f} GPa / {G12/1e9:.0f} GPa / {n12:.2f} / {rho_cfrp:.0f} kg/m³ | Ch. 3 WE 3.2 |")
md.append(f"| Al 5052 hexagonal honeycomb, 3.2 mm cell | ρ / G_c (weak direction) / τ_allow / E_c (through thickness) | {hc['rho']:.0f} kg/m³ / {hc['Gc']/1e6:.0f} MPa / {hc['tau_allow']/1e6:.2f} MPa / {hc['Ec']/1e6:.0f} MPa | Ch. 6 WE 6.4 |")
a286_5 = m5["A286-1100"]
md.append(f"| A286, 1100 MPa fastener class | σ_y / σ_u | {a286_5['sy']/1e6:.0f} / {a286_5['su']/1e6:.0f} MPa | Ch. 7 joint analysis |")
(OUT / "chApp_A_table.md").write_text("\n".join(md) + "\n")
(OUT / "chApp_A.json").write_text(json.dumps({"rows": rows, "cfrp": cfrp, "honeycomb": hc, "a286_fastener": a286_5}, indent=2))
print("\n".join(md))
