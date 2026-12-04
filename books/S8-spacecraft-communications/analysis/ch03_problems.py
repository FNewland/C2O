#!/usr/bin/env python3
"""S8 Chapter 3: numerical answers to the end-of-chapter problems.

Each problem's inputs are stated in the chapter; assumed values are marked there.
Run: python3 analysis/ch03_problems.py [--json f]
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import math
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve()


def _imp(n):
    s = importlib.util.spec_from_file_location(n, HERE.parent / f"{n}.py")
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


dl = _imp("ch03_downlink_budget")
ul = _imp("ch03_uplink_budget")
pm = _imp("ch03_pattern_margin")
ms = _imp("ch03_margin_statistics")
C = 299_792_458.0
K = -228.6
T0 = 290.0


def db(x):
    return 10 * math.log10(x)


def main():
    ttc, orbit, gs = dl.cfg()
    h, re = float(orbit["altitude_km"]), float(orbit["earth_radius_km"])
    tiers = {t["name"]: t for t in ttc["tm_rate_tiers"]}
    out = {}
    # 3.1 3U UHF beacon to a SatNOGS-class station: 1 W, 0 dBi, 437.0 MHz, 9600 bit/s,
    # uncoded GMSK needing 12.0 dB [ASSUMPTION non-coherent GMSK at 1e-5 incl. loss],
    # G/T -15 dB/K [ASSUMPTION small omni/Yagi station], 10 deg, atm 0.2 zenith cosec,
    # pol 3.0, impl 2.0
    e = 10.0
    d = dl.slant_range_km(e, h, re)
    cn0 = 0.0 - dl.fspl_db(d, 437.0e6) - dl.atm_loss(0.2, e) - 3.0 - 2.0 + (-15.0) - K
    out["p3_1"] = {"range_km": d, "cn0_dbhz": cn0, "ebn0_db": cn0 - db(9600), "margin_db": cn0 - db(9600) - 12.0}
    # 3.2 sensitivity NF 5 dB, T_ant 290 K, no feed loss, 4 kbit/s, 9.6 dB
    t = 290.0 + T0 * (10 ** 0.5 - 1)
    out["p3_2"] = {"tsys_k": t, "sens_dbm": K + db(t) + db(4000) + 9.6 + 30}
    # 3.3 extra 1 dB of cable loss ahead of the receiver (E5 chain) and on the downlink
    def tport(loss_db, ta=290.0):
        lf = 10 ** (loss_db / 10)
        trx = T0 * (10 ** 0.35 - 1)
        return ta + T0 * (lf - 1) + lf * trx
    out["p3_3"] = {"dl_margin_change_db": -1.0,
                   "tsys_port_0p5_k": tport(0.5), "tsys_port_1p5_k": tport(1.5),
                   "ul_gt_change_db": -(db(tport(1.5)) - db(tport(0.5))),
                   "ul_gt_change_cold_18k_db": -(db(tport(1.5, 18.3)) - db(tport(0.5, 18.3)))}
    # 3.4 pure cosec atmosphere (0.5/sin e), no derate: elevation of minimum margin
    g = np.arange(5.0, 90.01, 0.05)
    m = []
    for el in g:
        dd = dl.slant_range_km(el, h, re)
        c = 6.0 - dl.fspl_db(dd, 2200e6) - 0.5 / math.sin(math.radians(el)) - 2.3 + 18.5 - K
        m.append(c - db(128000) - 3.6)
    out["p3_4"] = {"elev_of_min_deg": float(g[int(np.argmin(m))]), "min_margin_db": float(min(m))}
    # 3.5 RSS and worst case of the Chapter 3 downlink tolerance table (adverse side)
    adv = [a for _, f, a, dist in ms.TOL_DL]
    out["p3_5"] = {"rss_adverse_db": math.sqrt(sum(a * a for a in adv)), "sum_adverse_db": sum(adv)}
    # 3.6 single patch (+Z alone): fraction of sphere below 0 dBi and below -10 dBi floor+0.1
    th = np.linspace(0, math.pi, 3601)
    w = np.sin(th) / np.sin(th).sum()
    gz = pm.g_patch_db(th)
    out["p3_6"] = {"frac_below_0dbi": float(w[gz < 0.0].sum()), "frac_below_3dbi": float(w[gz < 3.0].sum()),
                   "frac_at_floor": float(w[gz <= -9.999].sum())}
    # 3.7 HIGH at Troll, 10 deg: scalar and pattern
    out["p3_7"] = {"scalar_10_db": dl.downlink(ttc, h, re, 18.5, tiers["HIGH"], 10.0)["margin_db"],
                   "pattern_10_db": dl.downlink(ttc, h, re, 18.5, tiers["HIGH"], 10.0,
                                                sc_gain=float(pm.g_patch_db(math.radians(dl.nadir_angle_deg(10, h, re)))))["margin_db"],
                   "scalar_5_db": dl.downlink(ttc, h, re, 18.5, tiers["HIGH"], 5.0)["margin_db"]}
    # 3.8 uplink from a 2 m portable dish, eta 0.55, 20 W HPA, 1 dB feed loss, at 5 deg, T_sys 800 K
    g2 = db(0.55 * (math.pi * 2.0 * 2025e6 / C) ** 2)
    eirp = db(20.0) + g2 - 1.0
    out["p3_8"] = {"g2m_dbi": g2, "eirp_dbw": eirp, "margin_db": ul.uplink(ttc, h, re, 5.0, 800.0, eirp=eirp)["margin_db"]}
    # 3.9 correlated Monte Carlo (from ch03_margin_statistics)
    r = ms.main()
    out["p3_9"] = r["correlated_dl"]
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--json")
    a = ap.parse_args()
    r = main()
    print(json.dumps(r, indent=2))
    if a.json:
        Path(a.json).write_text(json.dumps(r, indent=2), encoding="utf-8")
