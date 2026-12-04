#!/usr/bin/env python3
"""S6 Ch 7 -- answers to the end-of-chapter problems."""
import json
from ch05_08_common import Log, D3
L = Log("ch07_problems")
k = 0.0103652   # pC/um per MeV cm2/mg (ch07_radiation.py)
L.rec("P7.1 5 krad in Gy", 5e3 / 100, "Gy")
L.rec("P7.1 LET 37 in pC/um", 37 * k, "pC/um")
L.rec("P7.1 0.1 pC/um in LET", 0.1 / k, "MeV cm2/mg")
dd = json.loads((D3 / "ch06_dose_depth.out.json").read_text())
for t in (3.0, 5.0):
    L.rec(f"P7.2 dose {t} mm 3 yr", dd["3yr_0.95"]["total"][dd["mm"].index(t)] / 1e3, "krad")
L.rec("P7.3 crude bound 0.5*sigma*F(>1)", 0.5 * 1.6e-8 * 0.00474844 * 86400, "/bit/day")
L.rec("P7.4 SAA rate factor vs mean", 0.345 / 0.065 + 0.655)
L.rec("P7.4 share of daily upsets in SAA", (0.345 + 0.655 * 0.065) * 100, "%")
L.rec("P7.5 RDM 20 krad at 2.5 mm", 20 / 6.82102)
L.rec("P7.5 RDM 20 krad at 1 mm", 20 / 24.4853)
L.rec("P7.6 threshold window", "65-200", "mA")
L.rec("P7.8 device cross section from bit", 1.6e-8 * 432128, "cm2", "paper: 6.6e-3 cm2/device")
L.save()
