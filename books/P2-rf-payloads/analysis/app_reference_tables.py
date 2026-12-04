#!/usr/bin/env python3
"""P2 Appendices A and B -- reference tables computed for the book.

A: constants in decibel form; noise figure <-> noise temperature; noise power in the
   bandwidths of the book's payloads; free-space path loss at EOSAT-1 nadir and horizon for
   the book's frequencies; dB conversions used in the chapters.
B: field-width sums of the signal formats summarised in Appendix B (internal consistency of
   the tables; the authoritative layouts are in ITU-M1371, ITU-M2413/SUN2021 and ISGPS200);
   derived GPS L1 C/A quantities.
Inputs: orbit.yaml (513 km, 6371 km) via NUMBERS H1/H2 geometry; constants CODATA 2018 exact
values (k, c).
Run: python3 analysis/app_reference_tables.py -> stdout + app_reference_tables.json
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
orb = yaml.safe_load((HERE.parents[2] / "sim" / "configs" / "eosat1" / "orbit.yaml").read_text(encoding="utf-8"))
KB = 1.380649e-23
C = 299_792_458.0
T0 = 290.0
RE = float(orb["earth_radius_km"]) * 1e3
H = float(orb["altitude_km"]) * 1e3
R: dict = {}
R["k_dBW_per_K_Hz"] = 10 * math.log10(KB)
R["kT0_dBm_per_Hz"] = 10 * math.log10(KB * T0) + 30
R["kT0_dBW_per_Hz"] = 10 * math.log10(KB * T0)
R["nf_table"] = {f"{nf:.2f}": round(T0 * (10 ** (nf / 10) - 1), 1) for nf in (0.5, 0.75, 1.0, 1.5, 2.0, 3.0, 4.0, 6.0, 10.0)}
R["te_table"] = {f"{te:.0f}": round(10 * math.log10(1 + te / T0), 2) for te in (35, 50, 75, 100, 150, 290, 500, 1000)}
bws = {"AIS channel 25 kHz": 25e3, "ADS-B 2.6 MHz": 2.6e6, "GPS L1 C/A 2.046 MHz": 2.046e6,
       "Radiometer 1 GHz": 1e9, "SAR 100 MHz": 100e6, "1 Hz": 1.0}
R["noise_290K_dBm"] = {k: round(10 * math.log10(KB * T0 * b) + 30, 1) for k, b in bws.items()}
R["noise_tsys_dBm"] = {f"{ts} K, 25 kHz": round(10 * math.log10(KB * ts * 25e3) + 30, 1) for ts in (300, 345, 400, 600, 1000)}
d_nad = H
d_hor = math.sqrt((RE + H) ** 2 - RE ** 2)
R["slant_nadir_km"] = d_nad / 1e3
R["slant_horizon_km"] = d_hor / 1e3
freqs = {"AIS 161.975 MHz": 161.975e6, "UHF beacon 437.5 MHz": 437.5e6, "ADS-B 1090 MHz": 1090e6,
         "GPS L1 1575.42 MHz": 1575.42e6, "S-band 2200 MHz": 2200e6, "X-band 9.65 GHz": 9.65e9,
         "183.31 GHz": 183.31e9}
R["fspl_dB"] = {k: [round(20 * math.log10(4 * math.pi * d_nad * f / C), 2),
                    round(20 * math.log10(4 * math.pi * d_hor * f / C), 2)] for k, f in freqs.items()}
R["check_fspl_AIS_nadir_horizon_diff_dB"] = R["fspl_dB"]["AIS 161.975 MHz"][1] - R["fspl_dB"]["AIS 161.975 MHz"][0]
R["check_range_ratio_dB"] = 20 * math.log10(d_hor / d_nad)
R["dbm_table"] = {f"{p}": round(10 * math.log10(p) + 30, 2) for p in (1e-15, 1e-12, 1e-3, 0.1, 1.0, 2.0, 5.0, 12.5, 4000.0)}
R["wavelength_m"] = {k: round(C / f, 4) for k, f in freqs.items()}

# ---------------------------------------------------------------- Appendix B field sums
fields = {
    "AIS msg 1/2/3": [("Message ID", 6), ("Repeat indicator", 2), ("User ID (MMSI)", 30), ("Navigational status", 4),
                      ("Rate of turn", 8), ("Speed over ground", 10), ("Position accuracy", 1), ("Longitude", 28),
                      ("Latitude", 27), ("Course over ground", 12), ("True heading", 9), ("Time stamp", 6),
                      ("Special manoeuvre indicator", 2), ("Spare", 3), ("RAIM flag", 1), ("Communication state", 19)],
    "AIS msg 5": [("Message ID", 6), ("Repeat indicator", 2), ("User ID (MMSI)", 30), ("AIS version", 2), ("IMO number", 30),
                  ("Call sign", 42), ("Name", 120), ("Type of ship and cargo", 8), ("Overall dimensions", 30),
                  ("Position-fixing device type", 4), ("ETA", 20), ("Maximum present static draught", 8),
                  ("Destination", 120), ("DTE", 1), ("Spare", 1)],
    "AIS msg 18": [("Message ID", 6), ("Repeat indicator", 2), ("User ID (MMSI)", 30), ("Spare", 8), ("Speed over ground", 10),
                   ("Position accuracy", 1), ("Longitude", 28), ("Latitude", 27), ("Course over ground", 12),
                   ("True heading", 9), ("Time stamp", 6), ("Spare", 2), ("Class B unit flag", 1), ("Display flag", 1),
                   ("DSC flag", 1), ("Band flag", 1), ("Message 22 flag", 1), ("Mode flag", 1), ("RAIM flag", 1),
                   ("Communication state selector", 1), ("Communication state", 19)],
    "AIS msg 27": [("Message ID", 6), ("Repeat indicator", 2), ("User ID (MMSI)", 30), ("Position accuracy", 1), ("RAIM flag", 1),
                   ("Navigational status", 4), ("Longitude", 18), ("Latitude", 17), ("Speed over ground", 6),
                   ("Course over ground", 9), ("Position latency", 1), ("Spare", 1)],
    "1090ES DF17": [("Downlink format", 5), ("Capability", 3), ("ICAO address", 24), ("Message (ME)", 56), ("Parity (PI)", 24)],
}
R["field_sums"] = {k: sum(w for _, w in v) for k, v in fields.items()}
R["fields"] = fields
R["ais_slot_bits"] = {"ramp-up": 8, "training": 24, "start flag": 8, "data (msg 1)": 168, "FCS": 16, "end flag": 8, "buffer": 24}
R["ais_slot_sum"] = sum(R["ais_slot_bits"].values())
R["ais_slot_ms"] = 256 / 9600 * 1e3
R["ais_msg27_lon_res_deg"] = 1 / 10.0 / 60.0
R["ais_msg1_lon_res_deg"] = 1 / 10000.0 / 60.0
# GPS L1 C/A (ISGPS200)
CHIP = 1.023e6
R["gps_chip_s"] = 1 / CHIP
R["gps_chip_m"] = C / CHIP
R["gps_code_period_ms"] = 1023 / CHIP * 1e3
R["gps_null_to_null_MHz"] = 2 * CHIP / 1e6
R["gps_L1_over_chip"] = 1575.42e6 / CHIP
R["gps_min_power_dBW"] = -158.5
R["gps_CN0_at_290K_0dBi_dBHz"] = -158.5 - R["kT0_dBW_per_Hz"]
(HERE / "app_reference_tables.json").write_text(json.dumps(R, indent=1), encoding="utf-8")
print(json.dumps({k: v for k, v in R.items() if k != "fields"}, indent=1))
