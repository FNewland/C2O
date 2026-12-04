#!/usr/bin/env python3
"""S8 Chapter 4: worked-example extras and numerical answers to the problems.

  * E9 operating point: output power that meets ACPR <= -30 dB if the 33 dBm rating
    is 1 dB below saturation [ASSUMPTION], and the margin it costs.
  * Problem answers (GMSK bandwidth, image rejection, PCM/PM split, 8PSK sizing).

Run: python3 analysis/ch04_problems.py [--json f]
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import math
from pathlib import Path

from scipy import optimize, special

HERE = Path(__file__).resolve()


def _imp(n):
    s = importlib.util.spec_from_file_location(n, HERE.parent / f"{n}.py")
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


ob = _imp("ch04_occupied_bw")
pa = _imp("ch04_pa_regrowth")
iq = _imp("ch04_iq_imbalance")


def q(x):
    return 0.5 * special.erfc(x / math.sqrt(2))


def main():
    o = ob.main()
    p = pa.main()
    out = {}
    psat_dbm = 33.0 + 1.0
    obo30 = p["operating_point_obo1"]["qpsk"]["obo_for_acpr_m30_db"]
    pout = psat_dbm - obo30
    out["e9"] = {"psat_dbm_assumed": psat_dbm, "obo_for_acpr30_db": obo30,
                 "pout_dbm": pout, "pout_w": 10 ** ((pout - 30) / 10),
                 "margin_cost_db": 33.0103 - pout,
                 "acpr_at_rated_db": p["operating_point_obo1"]["qpsk"]["acpr_db"],
                 "high_troll_5_margin_after_db": 25.974128489891534 - (33.0103 - pout)}
    out["peak_power_for_2w_qpsk_w"] = 2.0 * 10 ** (o["qpsk"]["papr_9999_db"] / 10)
    out["p4_1_gmsk_9k6_bw99_khz"] = 9.6 * o["gmsk"]["bw99_per_symbol_rate"]
    out["p4_2_qpsk"] = {"papr_db": o["qpsk"]["papr_9999_db"], "env_min": o["qpsk"]["env_min"],
                        "oqpsk_env_min": o["oqpsk"]["env_min"]}
    out["p4_4_irr_1db_2deg_db"] = iq.case(1.0, 2.0)["irr_db"]
    out["p4_6_pcm_pm_1p1"] = o["pcm_pm"]["1.1"]
    # 8PSK: 100 Mbit/s, rate 3/4 code, SRRC 0.35, vs QPSK same code
    rb, r = 100e6, 0.75
    out["p4_7"] = {"8psk_rs_msps": rb / (r * 3) / 1e6, "8psk_bw_mhz": rb / (r * 3) * 1.35 / 1e6,
                   "qpsk_rs_msps": rb / (r * 2) / 1e6, "qpsk_bw_mhz": rb / (r * 2) * 1.35 / 1e6}

    def ber8(e_db):
        e = 10 ** (e_db / 10)
        return (2 / 3) * q(math.sqrt(2 * 3 * e) * math.sin(math.pi / 8))
    e8 = optimize.brentq(lambda x: math.log10(ber8(x)) + 5, 5, 20)
    out["p4_7"]["8psk_uncoded_ebn0_1e5_db"] = e8
    out["p4_7"]["qpsk_uncoded_ebn0_1e5_db"] = o["ebn0_1e5_bpsk_db"]
    out["p4_7"]["penalty_db"] = e8 - o["ebn0_1e5_bpsk_db"]
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--json")
    a = ap.parse_args()
    r = main()
    print(json.dumps(r, indent=2))
    if a.json:
        Path(a.json).write_text(json.dumps(r, indent=2), encoding="utf-8")
