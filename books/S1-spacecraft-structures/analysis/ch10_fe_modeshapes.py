#!/usr/bin/env python3
"""S1 Ch. 10 -- mode shapes for Fig 10.3: reruns the nx = 10 EOSAT-1 model (BC A, rail ends) with
*NODE FILE, OUTPUT=2D so that displacements are written on the shell mid-surface nodes, and
caches them in analysis/out/ch10_eosat1_mesh.npz (key modesA2d). Needs gmsh and ccx."""
from __future__ import annotations

import numpy as np

import json

from ch09_psd import OUT, save
import ch10_eosat1_fe as fe
from ch10_fe_common import fmt_nodes, fmt_set, parse_frd_modes, parse_frequencies, parse_mode_node_disp, run_ccx


def main():
    nodes, groups, rails = fe.build_mesh(10, 2)
    body, book = fe.deck_text(nodes, groups, rails, 2)
    gnodes, gtxt, gset, _ = fe.support_springs(nodes, "A")
    deck = (body + fmt_nodes(gnodes) + gtxt + fmt_set("NSET", "NGROUND", gset) + "*BOUNDARY\nNGROUND,1,3\n"
            + fmt_set("NSET", "NMASS", list(book["mnodes"].values()))
            + "*STEP\n*FREQUENCY\n14\n*NODE PRINT,NSET=NMASS\nU\n*NODE FILE,OUTPUT=2D\nU\n*END STEP\n")
    r = run_ccx("eosat1_modeshapes_nx10_A", deck)
    f = parse_frequencies(r["dat"])[0]["f"]
    modes = parse_frd_modes(r["frd"], None, 14)
    old = dict(np.load(OUT / "ch10_eosat1_mesh.npz"))
    ids = old["ids"]
    arr = np.array([[m.get(int(i), (0.0, 0.0, 0.0)) for i in ids] for m in modes])
    old["modesA2d"] = arr
    old["fA2d"] = np.array(f[:14])
    np.savez_compressed(OUT / "ch10_eosat1_mesh.npz", **old)
    # kinetic-energy share of each unit in each mode (mass-normalised: sum over all mass = 1)
    md = parse_mode_node_disp(r["dat"], list(book["mnodes"].values()))
    shares = []
    for k, m in enumerate(md):
        row = {name: fe.UNITS[name][0] * float(np.sum(np.array(m[nid])**2)) for name, nid in book["mnodes"].items()}
        row["structure"] = 1.0 - sum(row.values())
        shares.append({"f_Hz": float(f[k]), **row})
    save("ch10_fe_modeshapes", {"f": list(map(float, f)), "energy_shares": shares})
    return f[:12], shares


if __name__ == "__main__":
    f, sh = main()
    for row in sh:
        top = sorted(((v, k) for k, v in row.items() if k != "f_Hz"), reverse=True)[:3]
        print(round(row["f_Hz"], 1), [(k, round(v, 2)) for v, k in top])
