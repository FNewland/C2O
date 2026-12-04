#!/usr/bin/env python3
"""Ch. 13 -- RF compatibility test matrix for EOSAT-1 (spacecraft <-> ground station).

Builds the downlink and uplink test points (rate x level x Doppler condition), the
expected C/N0, Eb/N0, link margin and bit error rate at each, and the number of
bits (and seconds) needed to demonstrate a BER bound with zero errors.

Inputs (read, not copied): sim/configs/eosat1/subsystems/ttc.yaml (frequencies, rate
ladder, EIRP, losses, required Eb/N0, coding gains, G/T de-rates),
planning/ground_stations.yaml (G/T), ch13_doppler.json (Doppler maxima; run
ch13_doppler.py first).

Method: same link equation as sim/tools/link_budget_ladder.py, re-implemented here:
  C/N0 = EIRP + G_sc - FSPL - L_atm(el) - L_pol - L_impl + (G/T - derate(el)) + 228.6
  Eb/N0 = C/N0 - 10 log10(R_b);  margin = Eb/N0 - (9.6 - coding gain)
Coded BER is modelled as uncoded BPSK/QPSK at (Eb/N0 + coding gain), the convention
of the simulator (smo_rfsim.channel.model). Zero-error demonstration length from the
Poisson bound N = -ln(1 - CL) / BER.

Checks: (1) the margins are compared with the output of link_budget_ladder.py run as a
separate process (within 0.05 dB); (2) the zero-error bound is checked against the
exact binomial (1 - p)^N = 1 - CL; (3) threshold Eb/N0 gives BER close to 1e-5.
"""
from __future__ import annotations

import json
import math
import re
import subprocess
import sys
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
CFG = REPO / "sim" / "configs" / "eosat1"
RE_KM = 6378.137          # as link_budget_ladder.py


def slant_km(el_deg, alt_km):
    rr = (RE_KM + alt_km) / RE_KM
    e = math.radians(el_deg)
    return RE_KM * (math.sqrt(rr ** 2 - math.cos(e) ** 2) - math.sin(e))


def ber(ebn0_db):
    return 0.5 * math.erfc(math.sqrt(10 ** (ebn0_db / 10)))


def main():
    ttc = yaml.safe_load((CFG / "subsystems" / "ttc.yaml").read_text(encoding="utf-8"))
    orbit = yaml.safe_load((CFG / "orbit.yaml").read_text(encoding="utf-8"))
    gs = yaml.safe_load((CFG / "planning" / "ground_stations.yaml").read_text(encoding="utf-8"))["ground_stations"]
    dop = json.loads((HERE / "ch13_doppler.json").read_text(encoding="utf-8"))
    alt = float(orbit["altitude_km"])
    f = float(ttc["dl_freq_mhz"]) * 1e6
    eirp = float(ttc["eirp_dbw"]) + float(ttc["sc_gain_dbi"])
    l_pol, l_imp, l_atm0 = ttc["polarization_loss_db"], ttc["implementation_loss_db"], ttc["atmospheric_loss_db"]
    req = float(ttc["required_eb_n0_db"])

    def l_atm(el):
        return l_atm0 if el >= 30 else l_atm0 * math.sin(math.radians(30)) / math.sin(math.radians(max(el, 1)))

    def derate(el):
        return ttc["gt_derate_below_10deg_db"] if el < 10 else (ttc["gt_derate_below_30deg_db"] if el < 30 else 0.0)

    def budget(tier, el, gt):
        d = slant_km(el, alt)
        fspl = 20 * math.log10(d * 1e3) + 20 * math.log10(f) - 147.55
        cn0 = eirp - fspl - l_atm(el) - l_pol - l_imp + gt - derate(el) + 228.6
        ebn0 = cn0 - 10 * math.log10(tier["bps"])
        cg = float(tier.get("coding_gain_db", ttc["coding_gain_db"]))
        return {"range_km": d, "fspl_db": fspl, "cn0_dbhz": cn0, "ebn0_db": ebn0,
                "req_db": req - cg, "margin_db": ebn0 - (req - cg), "coding_gain_db": cg}

    gt_min = min(s["g_t_db"] for s in gs)
    gt_max = max(s["g_t_db"] for s in gs)
    st_min = [s["name"] for s in gs if s["g_t_db"] == gt_min][0]
    st_max = [s["name"] for s in gs if s["g_t_db"] == gt_max][0]
    fd = dop["overall"]["max_doppler_dl_hz"]
    fdr = dop["overall"]["max_rate_dl_hz_s"]
    fd_ul = dop["overall"]["max_doppler_ul_hz"]
    fdr_ul = dop["overall"]["max_rate_ul_hz_s"]
    # round test offsets up to the next kHz and next 50 Hz/s (test set-points)
    fd_test = math.ceil(fd / 1e3) * 1e3
    fdr_test = math.ceil(fdr / 50) * 50
    fd_ul_test = math.ceil(fd_ul / 1e3) * 1e3
    fdr_ul_test = math.ceil(fdr_ul / 50) * 50

    dopplers = [("0", 0.0, 0.0), ("+fd", fd_test, 0.0), ("-fd", -fd_test, 0.0),
                ("ramp", fd_test, fdr_test)]
    rows = []
    for tier in ttc["tm_rate_tiers"]:
        el_worst = float(tier.get("min_elevation_deg", 5.0))
        strong = budget(tier, 90.0, gt_max)
        worst = budget(tier, el_worst, gt_min)
        levels = [
            ("strong", strong["ebn0_db"], f"90 deg, {st_max}"),
            ("worst", worst["ebn0_db"], f"{el_worst:.0f} deg, {st_min}"),
            ("thr+3", worst["req_db"] + 3.0, "threshold + 3 dB"),
            ("thr", worst["req_db"], "threshold"),
        ]
        for lname, ebn0, basis in levels:
            for dname, off, rate in dopplers:
                rows.append({
                    "link": "DL", "tier": tier["name"], "bps": tier["bps"], "mod": tier["modulation"],
                    "level": lname, "basis": basis, "ebn0_db": ebn0,
                    "cn0_dbhz": ebn0 + 10 * math.log10(tier["bps"]),
                    "margin_db": ebn0 - worst["req_db"],
                    "ber_expected": ber(ebn0 + worst["coding_gain_db"]),
                    "doppler": dname, "offset_hz": off, "rate_hz_s": rate})
        tier["_strong"], tier["_worst"] = strong, worst

    # uplink: 4 kbit/s TC; levels expressed as Eb/N0 at the spacecraft receiver
    ul_rate = float(ttc["tc_uplink_rate_bps"])
    rf = yaml.safe_load((CFG / "rfsim.yaml").read_text(encoding="utf-8"))
    ul_nom = None
    for key in ("pipeline", "link_budget"):
        blk = rf.get(key, {})
        if isinstance(blk, dict) and "tc_uplink_eb_n0_db" in blk:
            ul_nom = float(blk["tc_uplink_eb_n0_db"])
    if ul_nom is None:
        txt = (CFG / "rfsim.yaml").read_text(encoding="utf-8")
        ul_nom = float(re.search(r"tc_uplink_eb_n0_db:\s*([0-9.]+)", txt).group(1))
    # three uplink baselines at 5 deg, Troll-class station (inputs from three sources)
    f_ul = float(ttc["ul_freq_mhz"]) * 1e6
    d5 = slant_km(5.0, alt)
    fspl_ul = 20 * math.log10(d5 * 1e3) + 20 * math.log10(f_ul) - 147.55
    def ul_ebn0(eirp_gs_dbw, tsys_k):
        c_n0 = (eirp_gs_dbw - fspl_ul - l_atm(5.0) - l_pol + float(ttc["sc_gain_dbi"]) - 10 * math.log10(tsys_k) + 228.6)
        return c_n0, c_n0 - 10 * math.log10(ul_rate) - l_imp
    man_cn0, man_ebn0 = ul_ebn0(53.0, 800.0)          # manual/05_ttc.md sec. 3.1
    lam = 299792458.0 / f_ul
    eta = 0.55                                         # [ASSUMPTION] dish aperture efficiency
    d_dish = min(st["antenna_diameter_m"] for st in gs)
    g_dish = 10 * math.log10(eta * (math.pi * d_dish / lam) ** 2)
    p_tx = min(st["tx_power_w"] for st in gs)
    eirp_plan = 10 * math.log10(p_tx) + g_dish
    plan_cn0, plan_ebn0 = ul_ebn0(eirp_plan, 800.0)
    s8_cn0, s8_ebn0 = ul_ebn0(53.0, 649.0)             # S8 T_sys 649 K (Chapter 11 note)
    ul_baselines = {"fspl_5deg_db": fspl_ul, "range_5deg_km": d5,
                    "manual_53dBW_800K": {"cn0": man_cn0, "ebn0": man_ebn0, "margin": man_ebn0 - req},
                    "planning_yaml_eirp_dbw": eirp_plan, "dish_gain_dbi": g_dish, "dish_m": d_dish, "p_tx_w": p_tx,
                    "planning_eirp_800K": {"cn0": plan_cn0, "ebn0": plan_ebn0, "margin": plan_ebn0 - req},
                    "manual_53dBW_649K": {"cn0": s8_cn0, "ebn0": s8_ebn0, "margin": s8_ebn0 - req},
                    "rfsim_model_ebn0": None}
    ul_dop = [("0", 0.0, 0.0), ("+fd", fd_ul_test, 0.0), ("-fd", -fd_ul_test, 0.0), ("ramp", fd_ul_test, fdr_ul_test)]
    ul_baselines["rfsim_model_ebn0"] = ul_nom
    ul_baselines["spread_db"] = max(man_ebn0, plan_ebn0, s8_ebn0, ul_nom) - min(man_ebn0, plan_ebn0, s8_ebn0, ul_nom)
    ul_levels = [("nominal", man_ebn0, "manual 53 dBW, 800 K, 5 deg"), ("thr+3", req + 3.0, "uncoded threshold + 3 dB"),
                 ("thr", req, "uncoded BPSK threshold")]
    for lname, ebn0, basis in ul_levels:
        for dname, off, rate in ul_dop:
            rows.append({"link": "UL", "tier": "TC", "bps": ul_rate, "mod": "BPSK", "level": lname,
                         "basis": basis, "ebn0_db": ebn0, "cn0_dbhz": ebn0 + 10 * math.log10(ul_rate),
                         "margin_db": ebn0 - req, "ber_expected": ber(ebn0), "doppler": dname,
                         "offset_hz": off, "rate_hz_s": rate})

    # zero-error demonstration lengths
    cl = 0.95
    demo = {}
    for target in (1e-5, 1e-6):
        n_bits = -math.log(1 - cl) / target
        n_exact = math.log(1 - cl) / math.log(1 - target)
        demo[f"{target:.0e}"] = {
            "bits_poisson": n_bits, "bits_binomial": n_exact,
            "seconds": {t["name"]: n_bits / t["bps"] for t in ttc["tm_rate_tiers"]} | {"TC": n_bits / ul_rate}}

    # time budget: [ASSUMPTION] 2 min set-up + demonstration time (1e-5) + 1 min record per point,
    # ramp points 2 min longer (one simulated pass segment).
    total_s = 0.0
    for r in rows:
        tname = r["tier"]
        demo_s = demo["1e-05"]["seconds"][tname]
        total_s += 120 + demo_s + 60 + (120 if r["doppler"] == "ramp" else 0)

    # independent check: run the simulator's ladder tool as a separate process
    ladder = {}
    try:
        out = subprocess.run([sys.executable, str(REPO / "sim" / "tools" / "link_budget_ladder.py")],
                             capture_output=True, text=True, timeout=120, cwd=str(REPO / "sim")).stdout
        block = None
        for line in out.splitlines():
            m = re.match(r"Link margin \(dB\) at (\d+) deg", line)
            if m:
                block = int(m.group(1)); continue
            m = re.match(r"\s+(\S+)\s+([\-0-9.]+)\s+([\-0-9.]+)\s+([\-0-9.]+)\s+([\-0-9.]+)$", line)
            if block is not None and m:
                ladder[(block, m.group(1))] = [float(m.group(i)) for i in (3, 4, 5)]
    except Exception as exc:          # pragma: no cover
        print("ladder run failed:", exc)
    diffs = []
    for tier_i, tier in enumerate(ttc["tm_rate_tiers"]):
        for el in (5, 10, 30, 90):
            for s in gs:
                key = (el, s["name"])
                if key in ladder:
                    mine = budget(tier, float(el), s["g_t_db"])["margin_db"]
                    diffs.append(abs(mine - ladder[key][tier_i]))
    res = {
        "inputs": {"eirp_plus_gsc_dbw": eirp, "f_dl_hz": f, "alt_km": alt, "gt_min": gt_min, "gt_max": gt_max,
                   "station_min": st_min, "station_max": st_max, "fd_dl_hz": fd, "fd_rate_dl_hz_s": fdr,
                   "fd_ul_hz": fd_ul, "fd_rate_ul_hz_s": fdr_ul, "ul_nominal_ebn0_db": ul_nom},
        "test_offsets": {"fd_dl_hz": fd_test, "rate_dl_hz_s": fdr_test, "fd_ul_hz": fd_ul_test, "rate_ul_hz_s": fdr_ul_test},
        "tiers": {t["name"]: {"strong": t["_strong"], "worst": t["_worst"]} for t in ttc["tm_rate_tiers"]},
        "n_points": {"DL": sum(r["link"] == "DL" for r in rows), "UL": sum(r["link"] == "UL" for r in rows),
                     "total": len(rows)},
        "demo": demo, "test_time_h": total_s / 3600.0,
        "ber_at_threshold_effective": ber(req),
        "ber_at_threshold_plus3_effective": ber(req + 3),
        "uplink_baselines": ul_baselines,
        "check_ladder_max_abs_diff_db": max(diffs) if diffs else None,
        "check_ladder_n_compared": len(diffs),
        "rows": rows,
    }
    (HERE / "ch13_rf_test_matrix.json").write_text(json.dumps(res, indent=1), encoding="utf-8")
    for name, t in res["tiers"].items():
        print(f"{name:5s} strong: Eb/N0 {t['strong']['ebn0_db']:.1f} dB margin {t['strong']['margin_db']:.1f}; "
              f"worst: C/N0 {t['worst']['cn0_dbhz']:.1f} dBHz Eb/N0 {t['worst']['ebn0_db']:.1f} dB, "
              f"req {t['worst']['req_db']:.1f}, margin {t['worst']['margin_db']:.1f} dB, range {t['worst']['range_km']:.1f} km")
    print("Test offsets:", res["test_offsets"])
    print("Points:", res["n_points"], f"time {res['test_time_h']:.1f} h")
    for k, v in demo.items():
        print(f"BER {k}: N {v['bits_poisson']:.4g} bits (binomial {v['bits_binomial']:.4g}); seconds",
              {a: round(b, 1) for a, b in v["seconds"].items()})
    print(f"BER at threshold (eff 9.6 dB) {res['ber_at_threshold_effective']:.2e}; at +3 dB {res['ber_at_threshold_plus3_effective']:.2e}")
    print(f"Ladder check: max |diff| {res['check_ladder_max_abs_diff_db']} dB over {res['check_ladder_n_compared']} cases")
    print(f"UL rfsim model Eb/N0 {ul_nom} dB")
    print("UL baselines:", {k: (round(v, 2) if isinstance(v, float) else ({kk: round(vv, 2) for kk, vv in v.items()} if isinstance(v, dict) else v)) for k, v in ul_baselines.items()})


if __name__ == "__main__":
    main()
