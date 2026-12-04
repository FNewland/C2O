#!/usr/bin/env python3
"""S1 Ch. 10 -- idealisation check for Section 10.2.1: free-free modes of the nx = 5 EOSAT-1 model
with the windowed walls as a uniform 1.0 mm shell at 40 % modulus (membrane- and bending-
equivalent to S1-X5-01's wording taken literally) against the adopted 3.0 mm bending-equivalent
wall. Also the numbers quoted in Problem 10.6. Writes analysis/out/ch10_wall_variant.json."""
from __future__ import annotations

import json

from ch09_psd import OUT, save
import ch10_eosat1_fe as fe
from ch10_fe_common import parse_frequencies, run_ccx


def ff(tag):
    nodes, groups, rails = fe.build_mesh(5, 2)
    body, book = fe.deck_text(nodes, groups, rails, 2)
    r = run_ccx(f"eosat1_wallvar_{tag}", body + "*STEP\n*FREQUENCY\n12,-1.\n*END STEP\n")
    st = parse_frequencies(r["dat"])[0]
    return {"f": st["f"].tolist(), "meff": st["meff"][:, :3].tolist()}


def main():
    res = {}
    t0 = fe.T_WALL_EQ
    fe.T_WALL_EQ = 1.0e-3
    res["wall_1mm_40pct"] = ff("1mm")
    fe.T_WALL_EQ = t0
    res["wall_3mm_equiv"] = ff("3mm")
    s = json.load(open(OUT / "ch10_eosat1_fe.json"))["stress"]["stress_dm"]
    dy = 1.65 * s["vm_limit_axial_MPa"] * s["recovery_factor"]
    res["p6_axial_mz"] = {"limit_shell_MPa": s["vm_limit_axial_MPa"], "design_yield_rib_MPa": dy, "MoS": 241.0 / dy - 1}
    save("ch10_wall_variant", res)
    return res


if __name__ == "__main__":
    r = main()
    print("1mm", [round(x, 1) for x in r["wall_1mm_40pct"]["f"][6:10]])
    print("3mm", [round(x, 1) for x in r["wall_3mm_equiv"]["f"][6:10]])
    print(r["p6_axial_mz"])
