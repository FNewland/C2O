#!/usr/bin/env python3
"""S2 Chapter 11, WE11.1: EOSAT-1 design cases.

Five design cases built from environment, season (beta), attitude, dissipation,
BOL/EOL properties and the electrical-extraction convention (the conservative
one for each direction), run on the 16-node network (ch09_harness), plus the
effect of the provisional EOL white-paint absorptance shift of X3 on the hot case.

  HOT-OP    hot environment, beta -31.2 (largest body input, NUMBERS H3), nadir,
            imaging all orbit with the cooler and transmitter on, EOL alpha,
            energy-conserving extraction (warmer)
  HOT-OP-B  the same with BOL alpha (to isolate the EOL effect)
  COLD-OP   cold environment, beta -20.8 (longest eclipse), nadir, nominal loads
            with the cooler off (23.1 W), BOL, simulator extraction (colder)
  SAFE-C    cold environment, beta -20.8, COARSE_SUN (+X at the Sun), safe loads
  SURV-ON   cold environment, beta -20.8, tumbling, OBC + receiver only, heater
            lines ON
  SURV-OFF  as SURV-ON with the heater lines OFF (the worst credible load shed)

Run: python3 ch11_cases.py   (writes ch11_cases.json)
"""
from __future__ import annotations

import json

import ch09_harness as h
import ch10_cooler as cool

D_ALPHA_Z93 = 0.05     # X3 provisional [ASSUMPTION: placeholder pending NASA/TP-2005-212792]
WHITE_FRACTION = {"panel_px": 0.27, "panel_mx": 0.27, "panel_py": 0.18, "panel_my": 0.18,
                  "panel_pz": 0.20, "panel_mz": 0.85}
EOL_SHIFT = {k: f * D_ALPHA_Z93 for k, f in WHITE_FRACTION.items()}

DEF = {
    "HOT-OP": dict(name="hot", beta=-31.2, extraction="physical", alpha_shift=EOL_SHIFT),
    "HOT-OP-B": dict(name="hot", beta=-31.2, extraction="physical"),
    "COLD-OP": dict(name="nominal_nocooler", beta=-20.8, extraction="sim", env_override=h.ENV["cold"]),
    "SAFE-C": dict(name="safe", beta=-20.8, extraction="sim", env_override=h.ENV["cold"]),
    "SURV-ON": dict(name="cold_htr", beta=-20.8, extraction="sim"),
    "SURV-OFF": dict(name="cold", beta=-20.8, extraction="sim"),
}
UNITS = ("battery", "obc", "payload", "ttc", "aocs", "structure", "prop", "panel_py", "panel_my",
         "panel_mz", "panel_px", "wing_py")


def main() -> None:
    out = {"eol_alpha_shift": EOL_SHIFT}
    for cname, kw in DEF.items():
        kw = dict(kw)
        name = kw.pop("name")
        r = h.run_case(name, orbits=18, **kw)
        row = {"p_int_w": r["p_int_w"], "duty": r["duty"], "ecl": r["inputs"]["ecl_fraction"]}
        for u in UNITS:
            row[u] = {"min": r["min"][u], "mean": r["mean"][u], "max": r["max"][u]}
        if cname.startswith("HOT"):
            s = r["mean"]["payload"]
            row["fpa_floor_imaging"] = s - cool.lift_fraction_carnot(s, cool.Q_IMG)
        out[cname] = row
        print(f"{cname:9s} P {r['p_int_w']:5.1f} W duty bat {r['duty']['battery']:.2f} obc {r['duty']['obc']:.2f} | " +
              " ".join(f"{u} {r['min'][u]:+.1f}/{r['max'][u]:+.1f}" for u in ("battery", "obc", "payload", "structure")))
    out["eol_effect_payload_K"] = out["HOT-OP"]["payload"]["mean"] - out["HOT-OP-B"]["payload"]["mean"]
    out["eol_effect_obc_K"] = out["HOT-OP"]["obc"]["max"] - out["HOT-OP-B"]["obc"]["max"]
    out["eol_alpha_mz"] = 0.85 * (0.17 + D_ALPHA_Z93) + 0.15 * 0.90
    out["bol_alpha_mz"] = 0.85 * 0.17 + 0.15 * 0.90
    (h.HERE / "ch11_cases.json").write_text(json.dumps(out, indent=1, default=float))
    print("EOL effect payload", out["eol_effect_payload_K"], "obc", out["eol_effect_obc_K"])


if __name__ == "__main__":
    main()
