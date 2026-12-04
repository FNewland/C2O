#!/usr/bin/env python3
"""S6 Ch 8 -- answers to the end-of-chapter problems."""
import math
from ch05_08_common import Log, YEAR
L = Log("ch08_problems")
W = 2**26
for lab, lam in (("sim", 1.5e-4), ("worst week", 302.715 / 86400)):
    L.rec(f"P8.1 T max for 1e-3/yr, {lab}", 2 * W * (1e-3 / YEAR) / lam**2 / 60, "min")
L.rec("P8.2 UE/yr 1% MBU no interleave", 0.01 * 1.5e-4 * YEAR, "/yr")
for fit in (2000, 20000):
    L.rec(f"P8.3 crossover {fit} FIT", math.log(2) / (fit * 1e-9) / 8766, "yr")
L.rec("P8.5 ramp time to keep in-rush+max load below 90% of 200 mA", 47e-6 * 3.3 / (0.18 - 0.13) * 1e3, "ms")
L.save()
