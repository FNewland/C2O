#!/usr/bin/env python3
"""S6 Ch 6 -- answers to the end-of-chapter problems."""
from ch05_08_common import Log
L = Log("ch06_problems")
L.rec("P6.1 worst bits s=0..8", [55 + 10 * s for s in range(9)])
L.rec("P6.1 check vs formula s=3", 34 + 24 + 13 + (34 + 24 - 1) // 4)
for br in (1e6, 500e3):
    tq = 1 / br / 10
    L.rec(f"P6.2 Lmax {br/1e3:.0f}k", (5 * tq / 2 - 150e-9) / 5e-9, "m")
cb = 200e-12
L.rec("P6.3 Rp max fast 200 pF", 300e-9 / (0.8473 * cb), "ohm")
L.rec("P6.3 Rp min", (3.3 - 0.4) / 3e-3, "ohm")
L.rec("P6.3 rise time with 1.5 kohm", 0.8473 * 1500 * cb * 1e9, "ns")
L.rec("P6.5 SpW data rate, 4-byte header + 64 B + EOP", 64 * 10 / (68 * 10 + 4) * 10, "MB/s")
prev, byte = 0x00, 0x5A
bits = [1 ^ ((bin(prev).count("1") + 0) & 1), 0] + [(byte >> i) & 1 for i in range(8)]
D, S, dp, sp = [], [], 0, 0
for b in bits:
    if b == dp: sp ^= 1
    D.append(b); S.append(sp); dp = b
L.rec("P6.6 bits P F d0..d7", "".join(map(str, bits)))
L.rec("P6.6 D", "".join(map(str, D))); L.rec("P6.6 S", "".join(map(str, S)))
L.rec("P6.7 babbling frames/s range", f"{1e6/135:.0f}-{1e6/111:.0f}")
L.rec("P6.8 RS-422 byte time 8N1 2 Mbit/s", 10 / 2e6 * 1e6, "us")
L.rec("P6.8 4 KiB transfer time", 4096 * 10 / 2e6 * 1e3, "ms")
L.save()
