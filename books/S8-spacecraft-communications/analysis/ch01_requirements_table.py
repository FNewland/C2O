#!/usr/bin/env python3
"""S8 Chapter 1: reconstruct EOSAT-1's RF requirement set from the configuration.

Reads (read-only) sim/configs/eosat1/subsystems/ttc.yaml, subsystems/eps.yaml,
planning/ground_stations.yaml, rfsim.yaml and orbit.yaml, and prints:

  * the configured values every RF requirement in Worked Example 1.1 rests on,
  * the derived numbers quoted in Chapter 1 (EIRP, DC power by mode, beacon duty,
    housekeeping channel rate, dump time, receiver energy per orbit and per day),
  * independent checks for each derived number.

Run:  python3 analysis/ch01_requirements_table.py [--json out.json]
Stdlib + PyYAML only. No simulator code is imported.
"""
from __future__ import annotations

import argparse
import json
import math
import struct
from pathlib import Path

import yaml

HERE = Path(__file__).resolve()
REPO = HERE.parents[3]
CFG = REPO / "sim" / "configs" / "eosat1"
MU = 3.986004418e14


def load(rel: str) -> dict:
    with open(CFG / rel, encoding="utf-8") as fh:
        return yaml.safe_load(fh)


def db(x: float) -> float:
    return 10.0 * math.log10(x)


def hk_packet_bps(structures) -> float:
    """Sum of 8 L/T over the housekeeping structures (S7 NUMBERS H1a method)."""
    total = 0.0
    for st in structures:
        params = sum(struct.calcsize(">" + p["pack_format"]) for p in st["parameters"])
        total += 8.0 * (6 + 9 + 2 + params + 2) / st["interval_s"]
    return total


def main() -> dict:
    ttc = load("subsystems/ttc.yaml")
    eps = load("subsystems/eps.yaml")
    gs = load("planning/ground_stations.yaml")["ground_stations"]
    rfsim = load("rfsim.yaml")
    orbit = load("orbit.yaml")
    b = ttc["beacon"]
    tiers = {t["name"]: t for t in ttc["tm_rate_tiers"]}

    out: dict = {}

    # ── configured values (no arithmetic) ────────────────────────────────
    out["config"] = {
        "ul_freq_mhz": ttc["ul_freq_mhz"],
        "dl_freq_mhz": ttc["dl_freq_mhz"],
        "tc_uplink_rate_bps": ttc["tc_uplink_rate_bps"],
        "tiers": {k: {"bps": v["bps"], "modulation": v["modulation"], "coding": v["coding"],
                      "coding_gain_db": v["coding_gain_db"]} for k, v in tiers.items()},
        "eirp_dbw_at_port": ttc["eirp_dbw"],
        "pa_ref_power_w": ttc["pa_ref_power_w"],
        "sc_gain_dbi": ttc["sc_gain_dbi"],
        "pa_levels_w": [ttc["pa_low_power_w"], ttc["pa_nominal_power_w"], ttc["pa_max_power_w"]],
        "required_eb_n0_db": ttc["required_eb_n0_db"],
        "transponder_power_w": eps["transponder_power_w"],
        "transponder_hi_power_w": eps["transponder_hi_power_w"],
        "transponder_rx_power_w": eps["transponder_rx_power_w"],
        "power_lines_ttc": {"ttc_rx": eps["power_lines"]["ttc_rx"],
                            "ttc_tx": eps["power_lines"]["ttc_tx"]},
        "cmd_loss_switch_timeout_s": ttc["cmd_loss_switch_timeout_s"],
        "beacon": {k: b[k] for k in ("dl_freq_mhz", "band_mhz", "rf_power_w", "sc_gain_dbi",
                                     "bps", "dc_power_w", "standby_dc_power_w", "eps_line",
                                     "hk_sid", "polarization_loss_db")},
        "high_min_elevation_deg": tiers["HIGH"]["min_elevation_deg"],
        "rrc_rolloff": rfsim["pipeline"]["rrc_rolloff"],
        "tm_frame_length_bytes": rfsim["ccsds"]["tm_frame_length"],
        "stations": {s["name"]: s["g_t_db"] for s in gs},
    }

    # ── derived numbers ───────────────────────────────────────────────────
    eirp = ttc["eirp_dbw"] + ttc["sc_gain_dbi"]
    pa_dbw = db(ttc["pa_ref_power_w"])
    # housekeeping generation from telemetry/hk_structures.yaml (owner ruling of
    # 2026-12-15: the configuration data are the truth). Packet = 6 primary +
    # 9 PUS TM secondary + 2 SID + parameters + 2 CRC octets, the S7 H1a method.
    # The ttc.yaml comment still quotes 1378.5 bit/s of packets (1588 bit/s of
    # channel, 9.9 % of LOW), which predates growth of the structures.
    hk_bps = hk_packet_bps(load("telemetry/hk_structures.yaml")["structures"])
    hk_comment_bps = 1378.5
    hk_channel = hk_bps * 255 / 223 * 1115 / 1107
    sid11_bps = 28 * 8 / 30.0
    beacon_on_s = 28 * 8 / b["bps"]
    beacon_duty = beacon_on_s / 30.0
    beacon_avg_w = b["standby_dc_power_w"] + (b["dc_power_w"] - b["standby_dc_power_w"]) * beacon_duty
    image_bits = 4 * 1024 * 1024 * 8
    dump_s = image_bits / tiers["HIGH"]["bps"]
    n_rev = float(orbit["tle_line2"].split()[7])
    period_min = 1440.0 / n_rev
    rx_wh_orbit = eps["transponder_rx_power_w"] * period_min / 60.0
    rx_wh_day = eps["transponder_rx_power_w"] * 24.0
    out["derived"] = {
        "eirp_dbw": eirp,
        "pa_ref_dbw": pa_dbw,
        "pa_ref_dbm": pa_dbw + 30.0,
        "eirp_at_pa_levels_dbw": [eirp + db(p / ttc["pa_ref_power_w"]) for p in
                                  (ttc["pa_low_power_w"], ttc["pa_nominal_power_w"],
                                   ttc["pa_max_power_w"])],
        "hk_generation_bps": hk_bps,
        "hk_channel_bps": hk_channel,
        "low_duty_for_realtime_hk": hk_channel / tiers["LOW"]["bps"],
        "safe_below_hk": tiers["SAFE"]["bps"] < hk_channel,
        "sid11_bps": sid11_bps,
        "safe_headroom_over_sid11": tiers["SAFE"]["bps"] / sid11_bps,
        "beacon_burst_s": beacon_on_s,
        "beacon_duty_pct": 100 * beacon_duty,
        "beacon_orbit_avg_dc_w": beacon_avg_w,
        "beacon_eirp_dbw": db(b["rf_power_w"]) + b["sc_gain_dbi"],
        "image_dump_s_at_high": dump_s,
        "tle_period_min": period_min,
        "rx_energy_wh_per_orbit": rx_wh_orbit,
        "rx_energy_wh_per_day": rx_wh_day,
        "battery_capacity_wh": eps["battery"]["capacity_wh"],
        "rx_orbit_fraction_of_battery_pct": 100 * rx_wh_orbit / eps["battery"]["capacity_wh"],
        "pa_eff_at_levels_on_11w_pct": [100 * p / eps["transponder_hi_power_w"] for p in
                                        (ttc["pa_low_power_w"], ttc["pa_nominal_power_w"],
                                         ttc["pa_max_power_w"])],
        "tx_dc_low_tier_w": eps["transponder_power_w"],
        "tx_dc_high_w": eps["transponder_hi_power_w"],
        "pa_eff_nominal": ttc["pa_ref_power_w"] / eps["transponder_hi_power_w"],
        "cmd_loss_timeout_h": ttc["cmd_loss_switch_timeout_s"] / 3600.0,
        "rung_steps_db": [db(16000 / 1000), db(128000 / 16000)],
        "dl_ul_separation_mhz": ttc["dl_freq_mhz"] - ttc["ul_freq_mhz"],
    }

    # ── checks ───────────────────────────────────────────────────────────
    out["checks"] = {
        "eirp_config_minus_exact_10log2_plus_3_db": eirp - (db(2.0) + 3.0),
        "hk_generation_vs_S7_H1a_1759p4": round(hk_bps, 1),
        "ttc_comment_channel_bps_stale": round(hk_comment_bps * 255 / 223 * 1115 / 1107),
        "beacon_avg_vs_ttc_comment_0p013_tx": (b["dc_power_w"] - b["standby_dc_power_w"]
                                               + b["standby_dc_power_w"]) * beacon_duty,
        "dump_vs_ttc_comment_262p1": round(dump_s, 1),
        "period_sphere_513km_min": 2 * math.pi * math.sqrt(((6371.0 + 513.0) * 1e3) ** 3 / MU) / 60,
        "safe_tier_bootloader_only": tiers["SAFE"].get("bootloader_only", False),
        "high_requires_antenna": tiers["HIGH"].get("requires_antenna", False),
    }
    return out


def _fmt(d, ind=0):
    pad = "  " * ind
    for k, v in d.items():
        if isinstance(v, dict):
            print(f"{pad}{k}:")
            _fmt(v, ind + 1)
        elif isinstance(v, float):
            print(f"{pad}{k}: {v:.4f}")
        elif isinstance(v, list):
            print(f"{pad}{k}: " + ", ".join(f"{x:.3f}" if isinstance(x, float) else str(x) for x in v))
        else:
            print(f"{pad}{k}: {v}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--json")
    a = ap.parse_args()
    r = main()
    _fmt(r)
    if a.json:
        Path(a.json).write_text(json.dumps(r, indent=2, default=str), encoding="utf-8")
