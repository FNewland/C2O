#!/usr/bin/env python3
"""S6 Ch 5 -- answers to the end-of-chapter problems (each computed, none typed by hand)."""
import binascii, math
from ch05_08_common import Log, cfg
L = Log("ch05_problems")
# 5.1
c = [int(x) for x in "1011011"]
s = 0
for p in range(1, 8):
    if c[p-1]: s ^= p
cc = c.copy()
if s: cc[s-1] ^= 1
L.rec("P5.1 syndrome", s); L.rec("P5.1 corrected", "".join(map(str, cc)))
L.rec("P5.1 data d1d2d3d4", f"{cc[2]}{cc[4]}{cc[5]}{cc[6]}")
# 5.4
L.rec("P5.4 CRC 2F 11", f"0x{binascii.crc_hqx(bytes([0x2F,0x11]),0xFFFF):04X}")
# 5.5
r = 1 + 1/30 + 1/2
L.rec("P5.5 rate", r, "1/s"); L.rec("P5.5 retention", 18000/r/3600, "h")
# 5.6
L.rec("P5.6 rate", 0.5e4*18000/(3*365.25*86400), "1/s")
# 5.7
regs = cfg("subsystems/memory_map.yaml")["memory_regions"]
a, b = 0x200000, 0x200000 + 0x40000
for g in regs:
    lo, hi = max(a, g["start"]), min(b, g["start"] + g["size"])
    if hi > lo: L.rec("P5.7 overlap", f"{g['name']} {hi-lo} B")
# 5.8
L.rec("P5.8 dumps", 2*math.ceil(0x80000/233) + math.ceil(0x20000/233))
# alignment check claimed in text
al = all(g["start"] % min(g["size"], 0x10000) == 0 for g in regs)
L.rec("region starts aligned to min(size,64 KiB)", al)
L.save()
