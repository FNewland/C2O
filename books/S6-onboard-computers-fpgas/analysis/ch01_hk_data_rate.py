#!/usr/bin/env python3
"""S6 Chapter 1: housekeeping data rates and volumes, and the WE1.1 requirement numbers.

Reads sim/configs/eosat1/telemetry/hk_structures.yaml and computes, for every
housekeeping structure (SID), the packet size on the wire and the bit rate it
loads onto the OBC. Compares the result with the mode table of manual 04 §5.

Run:  python3 books/S6-onboard-computers-fpgas/analysis/ch01_hk_data_rate.py
Stdlib + PyYAML only.
"""
from __future__ import annotations

import struct
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
CFG = HERE.parents[2] / "sim" / "configs" / "eosat1"

hk = yaml.safe_load(open(CFG / "telemetry/hk_structures.yaml", encoding="utf-8"))
sim = yaml.safe_load(open(CFG / "simulation.yaml", encoding="utf-8"))
pus = yaml.safe_load(open(CFG / "mcs/pus_services.yaml", encoding="utf-8"))
obdh = yaml.safe_load(open(CFG / "subsystems/obdh.yaml", encoding="utf-8"))

# Packet overhead (smo_common/protocol/ecss_packet.py): 6-octet primary header,
# 9-octet PUS TM secondary header (3 octets + 6-octet CUC), 2-octet SID, 2-octet CRC.
# The SID is packed as '>H' by smo_common/telemetry/tm_builder.py build_hk_packet; this
# script counted it as one octet until 2026-12-15 (Chapter 5 and S7 already used 19 octets).
PRIMARY, SECONDARY, SID_OCTETS, CRC = 6, 9, 2, 2
OVERHEAD = PRIMARY + SECONDARY + SID_OCTETS + CRC

DAY = 86400.0
rows = []
for s in hk["structures"]:
    data = sum(struct.calcsize("<" + p["pack_format"]) for p in s["parameters"])
    size = data + OVERHEAD
    bps = size * 8 / s["interval_s"]
    rows.append(dict(sid=s["sid"], name=s["name"], interval=s["interval_s"],
                     nparam=len(s["parameters"]), data=data, size=size, bps=bps))

print("Table 1.x  EOSAT-1 HK structures (hk_structures.yaml)")
print(f"{'SID':>3} {'name':<22}{'dt/s':>6}{'npar':>5}{'data/B':>7}{'pkt/B':>6}{'bit/s':>9}")
for r in rows:
    print(f"{r['sid']:>3} {r['name']:<22}{r['interval']:>6.0f}{r['nparam']:>5}"
          f"{r['data']:>7}{r['size']:>6}{r['bps']:>9.1f}")

tot_all = sum(r["bps"] for r in rows)
default = sim["housekeeping"]["default_enabled_sids"]
tot_def = sum(r["bps"] for r in rows if r["sid"] in default)
tot_app = sum(r["bps"] for r in rows if r["sid"] != 11)
print(f"\nAll 11 SIDs enabled            : {tot_all:8.1f} bit/s  = {tot_all*DAY/8/1e6:6.2f} MB/day")
print(f"Application SIDs (no beacon)   : {tot_app:8.1f} bit/s  = {tot_app*DAY/8/1e6:6.2f} MB/day")
print(f"Default enabled {default}       : {tot_def:8.1f} bit/s  = {tot_def*DAY/8/1e6:6.2f} MB/day")

# Independent check 1: SID 2 AOCS packet against the pus_services.yaml comment (152 octets)
sid2 = next(r for r in rows if r["sid"] == 2)
print(f"\nCheck: SID 2 packet = {sid2['size']} octets; Chapter 5 and the simulator's TMBuilder give 153 -> "
      f"{'pass' if sid2['size'] == 153 else 'FAIL'} (the pus_services.yaml comment still says 152, S6-DR-10)")
# Independent check 2: packets per day summed separately, times mean size
pk_day = sum(DAY / r["interval"] for r in rows)
bytes_day = sum(DAY / r["interval"] * r["size"] for r in rows)
print(f"Check: {pk_day:.0f} packets/day x mean {bytes_day/pk_day:.1f} B = {bytes_day/1e6:.2f} MB/day "
      f"(vs {tot_all*DAY/8/1e6:.2f})")

# Manual 04 §5 mode table
man = {"NOMINAL": (1.0, 256), "SAFE": (0.1, 128), "Bootloader": (0.01, 64)}
print("\nManual 04 §5 mode table")
for k, (f, b) in man.items():
    bps = f * b * 8
    print(f"  {k:<10} {f:5.2f} Hz x {b:3d} B = {bps:7.1f} bit/s = {bps*DAY/8/1e6:7.4f} MB/day")

beacon = next(r for r in rows if r["sid"] == 11)
print(f"\nBeacon: config {beacon['interval']:.0f} s x {beacon['size']} B = {beacon['bps']:.2f} bit/s;"
      f" manual 04 §3.2/§5 says 0.01 Hz (100 s) x 64 B = {0.01*64*8:.2f} bit/s"
      f" -> rate ratio {100/beacon['interval']:.2f}, size ratio {64/beacon['size']:.1f}")

# HK store residence time with all application SIDs logged (feeds requirement R-STO)
store = next(s for s in pus["services"]["s15"]["stores"] if s["id"] == 1)
pk_app_s = sum(1 / r["interval"] for r in rows if r["sid"] != 11)
t_store_h = store["capacity_packets"] / pk_app_s / 3600
bytes_store = sum(r["size"] / r["interval"] for r in rows if r["sid"] != 11) * t_store_h * 3600
print(f"\nHK store: {store['capacity_packets']} packets / {pk_app_s:.3f} packets/s = {t_store_h:.2f} h of history"
      f" ({bytes_store/2**20:.2f} MiB used of {store['capacity_bytes']/2**20:.0f} MiB)")
pk_def_s = sum(1 / r["interval"] for r in rows if r["sid"] in default)
print(f"HK store with default SIDs {default}: {store['capacity_packets']/pk_def_s/3600:.2f} h")

# Time requirement: drift and threshold (obdh.yaml)
ppm = obdh["clock_drift_ppm_nominal"]
thr = obdh["clock_jump_event_threshold_s"]
print(f"\nClock: {ppm} ppm -> {ppm*1e-6*DAY:.3f} s/day; {thr} s reached after {thr/(ppm*1e-6)/3600:.1f} h")

# Orbit period and passes for availability requirement
orbit = yaml.safe_load(open(CFG / "orbit.yaml", encoding="utf-8"))
n = float(orbit["tle_line2"][52:63])
print(f"Orbit period {DAY/n:.1f} s; orbits/day {n:.2f}")

# Storage requirement check against O1 NUMBER_LOG line 62: max gap between contacts 79.3 min
GAP_MAX_MIN = 79.3
print(f"HK history {t_store_h*60:.0f} min vs max contact gap {GAP_MAX_MIN} min -> ratio {t_store_h*60/GAP_MAX_MIN:.2f}")
# Data volume per max gap with all SIDs (bytes to dump at next pass)
# Reviewer 2026-12-04: worst case with all eleven SIDs (beacon included, as in the default set and Ch 5 WE5.3)
pk_all_s = sum(1 / r["interval"] for r in rows)
t_all_h = store["capacity_packets"] / pk_all_s / 3600
by_all = sum(r["size"] / r["interval"] for r in rows) * t_all_h * 3600
print(f"HK store, all 11 SIDs: {pk_all_s:.3f} packets/s -> {t_all_h:.2f} h = {t_all_h*60:.0f} min"
      f" ({by_all/2**20:.2f} MiB used); ratio to max gap {t_all_h*60/GAP_MAX_MIN:.2f}")
print(f"HK generated in one max gap (all app SIDs): {sum(r['size']/r['interval'] for r in rows if r['sid']!=11)*GAP_MAX_MIN*60/1e3:.0f} kB")

# ---------------- Problem answers ----------------
print("\nProblems")
print(f"P1.1 NOMINAL {1.0*256*DAY/1e6:.2f} MB/day; SAFE {0.1*128*DAY/1e6:.2f} MB/day; all config SIDs {tot_all*DAY/8/1e6:.2f} MB/day")
tcs = next(r for r in rows if r["sid"] == 3)
new = tot_all - tcs["bps"] + tcs["size"] * 8 / 8.0
print(f"P1.3 TCS at 8 s: {tcs['size']*8/8.0:.1f} bit/s instead of {tcs['bps']:.1f}; total {new:.1f} bit/s")
pk2 = pk_app_s + 1 / 4.0 + 1 / 4.0   # SIDs 2 and 7 from 4 s to 2 s
print(f"P1.4 AOCS SIDs 2 and 7 at 2 s: {pk2:.3f} packets/s -> HK store {store['capacity_packets']/pk2/3600:.2f} h")
PASS = 8 * 60
print(f"P1.7 beacons in an 8-min pass: config {PASS/beacon['interval']:.0f}, manual 0.01 Hz {PASS*0.01:.1f}")
print(f"P1.8 unit at +2 sigma ({ppm+2*obdh['clock_drift_sigma_ppm']:.0f} ppm) reaches 1 s in "
      f"{thr/((ppm+2*obdh['clock_drift_sigma_ppm'])*1e-6)/3600:.1f} h")

# Extra checks quoted in Chapter 1
print(f"\nWorst case store: 18000 x {sid2['size']} octets = {18000*sid2['size']/1e6:.2f} MB (partition {store['capacity_bytes']/1e6:.2f} MB)")
print(f"Manual NOMINAL / config total = {2048.0/tot_all:.3f}")
print(f"R-OBC-02 threshold 1.5 x {GAP_MAX_MIN} = {1.5*GAP_MAX_MIN:.0f} min")
