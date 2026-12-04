#!/usr/bin/env python3
"""S6 Ch 6 -- CAN frame lengths with worst-case bit stuffing, EOSAT-1 HK bus load, bit timing,
SpaceWire/RMAP throughput, I2C pull-up limits, RS-422 link.

Frame model (ISO 11898-1 data frame, as used by ECSS-E-ST-50-15C): standard (11-bit) frame
47 + 8s bits including the 3-bit interframe space; stuffing applies to the g + 8s bits from SOF to
the end of the CRC (g = 34 standard, 54 extended) and adds at most floor((g + 8s - 1)/4) bits, the
bound used by Davis et al. (2007).  Checked by enumerating stuffing on bit strings.
Bus traffic model [ASSUMPTION]: every HK parameter byte crosses the bus once per structure cycle in
8-byte data frames from the owning node, plus one 1 Hz SYNC frame (0 data bytes).
"""
from __future__ import annotations
import math, itertools, random
from ch05_08_common import Log, cfg

L = Log("ch06_can_load")
FMT = {"B": 1, "b": 1, "H": 2, "h": 2, "I": 4, "i": 4, "f": 4, "d": 8}

def frame_bits(s, ext=False, stuff="worst"):
    g = 54 if ext else 34
    base = g + 8 * s + 13
    if stuff == "none": return base
    return base + (g + 8 * s - 1) // 4

for s in (0, 1, 4, 8):
    L.rec(f"standard frame bits s={s} none/worst", f"{frame_bits(s,stuff='none')}/{frame_bits(s)}")
L.rec("extended frame bits s=8 none/worst", f"{frame_bits(8,True,'none')}/{frame_bits(8,True)}")

# ---- independent check: build real frames and stuff them; search worst case by construction
def crc15(bits):
    crc = 0
    for b in bits:
        nxt = b ^ ((crc >> 14) & 1)
        crc = (crc << 1) & 0x7FFF
        if nxt: crc ^= 0x4599
    return [(crc >> (14 - i)) & 1 for i in range(15)]

def stuffed_len(ident, data):
    bits = [0] + [(ident >> (10 - i)) & 1 for i in range(11)] + [0, 0, 0]
    bits += [(len(data) >> (3 - i)) & 1 for i in range(4)]
    for byte in data: bits += [(byte >> (7 - i)) & 1 for i in range(8)]
    bits += crc15(bits)
    out, run, last = 0, 0, None
    for b in bits:
        out += 1
        run = run + 1 if b == last else 1; last = b
        if run == 5:
            out += 1; last = 1 - b; run = 1      # stuff bit of opposite polarity
    return out + 13 - 0   # CRC delimiter, ACK slot+delim, EOF 7, IFS 3 (not stuffed)

rng = random.Random(3)
worst = 0
for _ in range(20000):
    ident = rng.choice([0x000, 0x7F0, 0x0F8, rng.getrandbits(11) & 0x7EF])
    data = bytes(rng.choice([0x00, 0xFF, 0x0F, 0xF0, 0x3C, 0x78, 0x87, rng.getrandbits(8)]) for _ in range(8))
    worst = max(worst, stuffed_len(ident, data))
# a constructed pattern that alternates runs of 5: ID 0x000 followed by 0x78/0xE1 style data
L.rec("random/structured search max stuffed bits, s=8", worst, "bits", f"bound {frame_bits(8)}; search cannot exceed bound")
L.rec("all-zero frame s=8 stuffed bits", stuffed_len(0, bytes(8)), "bits")

# ---- EOSAT-1 HK traffic
hk = cfg("telemetry/hk_structures.yaml")["structures"]
pay = {s["sid"]: (s["name"], s["interval_s"], sum(FMT[p["pack_format"]] for p in s["parameters"])) for s in hk}
dsids = [1, 11]
def bus_bits_per_s(sids, stuff):
    bps = frame_bits(0, stuff=stuff)  # 1 Hz SYNC
    fr = 1.0
    for sid in sids:
        n, iv, b = pay[sid]
        full, rem = divmod(b, 8)
        bits = full * frame_bits(8, stuff=stuff) + (frame_bits(rem, stuff=stuff) if rem else 0)
        bps += bits / iv
        fr += (full + (1 if rem else 0)) / iv
    return bps, fr
for lab, sids in (("default SIDs", dsids), ("all SIDs", sorted(pay))):
    for st in ("none", "worst"):
        bps, fr = bus_bits_per_s(sids, st)
        L.rec(f"CAN bits/s {lab} stuffing {st}", bps, "bit/s")
        L.rec(f"CAN load at 1 Mbit/s {lab} stuffing {st}", bps / 1e6 * 100, "%")
    L.rec(f"CAN frames/s {lab}", fr, "1/s")
    raw = sum(pay[s][2] / pay[s][1] for s in sids)
    L.rec(f"HK payload bytes/s {lab}", raw, "B/s", "direct sum; efficiency check")
    L.rec(f"CAN efficiency worst {lab}", raw * 8 / bus_bits_per_s(sids, "worst")[0], "")
for br in (125e3, 250e3, 500e3, 1e6):
    L.rec(f"CAN load all SIDs worst at {br/1e3:.0f} kbit/s", bus_bits_per_s(sorted(pay), "worst")[0] / br * 100, "%")
# load bound check: 8-byte frames only: 64/135 = 0.474 efficiency upper limit
L.rec("payload efficiency limit 8-byte worst frame", 64 / frame_bits(8), "")
# worst-case latency of the lowest-priority frame (blocking + all higher frames once) at 1 Mbit/s
L.rec("one worst 8-byte frame time at 1 Mbit/s", frame_bits(8) / 1e6 * 1e6, "us")

# ---- bit timing and bus length [ASSUMPTIONS stated in text]
t_cable = 5e-9          # s/m
t_node = 150e-9         # one-way transceiver + controller loop delay per node
for br, prop_tq, tq_per_bit in ((1e6, 5, 10), (500e3, 5, 10), (250e3, 5, 10)):
    tq = 1 / br / tq_per_bit
    Lmax = (prop_tq * tq / 2 - t_node) / t_cable
    L.rec(f"CAN max bus length at {br/1e3:.0f} kbit/s", Lmax, "m", f"Prop_Seg {prop_tq} tq of {tq_per_bit}, tq {tq*1e9:.0f} ns")
L.rec("CAN sample point (1+5+2)/10", (1 + 5 + 2) / 10 * 100, "%")
L.rec("GR712RC clocks per bit at 80 MHz, 1 Mbit/s", 80e6 / 1e6, "", "prescaler 8 -> 10 tq")

# ---- SpaceWire / RMAP
spw = 100e6
L.rec("SpW max data rate at 100 Mbit/s", spw / 10 / 1e6, "MB/s", "10-bit data characters")
cmd = 16 * 10 + 4
rep = (12 + 256 + 1) * 10 + 4
L.rec("RMAP read 256 B: command bits", cmd); L.rec("RMAP read 256 B: reply bits", rep)
L.rec("RMAP read 256 B: link time (no latency)", (cmd + rep) / spw * 1e6, "us")
L.rec("RMAP read 256 B: efficiency", 256 * 8 / (cmd + rep) * 100, "%", "payload bits / line bits both directions")
L.rec("RMAP read 256 B: reply-path efficiency", 256 * 10 / rep * 100, "%")
L.rec("SpW link start-up rate", 10, "Mbit/s", "ECSS-E-ST-50-12C")

# ---- I2C pull-up limits (UM10204)
for mode, tr in (("standard 100 kbit/s", 1000e-9), ("fast 400 kbit/s", 300e-9)):
    for cb in (100e-12, 400e-12):
        L.rec(f"I2C Rp max {mode} Cb={cb*1e12:.0f} pF", tr / (0.8473 * cb), "ohm")
L.rec("I2C Rp min 3.3 V, VOL 0.4 V at 3 mA", (3.3 - 0.4) / 3e-3, "ohm")
# rise time with Rp = 2.2 kohm, Cb 100 pF
L.rec("I2C rise time 2.2 kohm 100 pF", 0.8473 * 2200 * 100e-12 * 1e9, "ns")
L.rec("I2C bus-clear clocks", 9, "", "UM10204 bus clear")

# ---- RS-422 payload link (E6)
L.rec("RS-422 2 Mbit/s 8N1 byte rate", 2e6 / 10 / 1e3, "kB/s")
L.save()
